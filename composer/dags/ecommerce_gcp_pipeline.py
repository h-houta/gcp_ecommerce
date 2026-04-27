"""
Airflow DAG: ecommerce_gcp_pipeline
=================================
End-to-end orchestration for the Ecommerce GCP data engineering pipeline.

Task flow:
  check_gcs_raw
      |
  run_dataflow_etl
      |
  populate_dimensions (BigQuery SQL)
      |
  run_dq_checks
      |
  notify_success

Schedule: daily at 02:00 UTC
Environment: Cloud Composer 3 (managed Airflow)
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.python import PythonOperator
from google.cloud import bigquery, pubsub_v1, storage

# ── Default args ──────────────────────────────────────────────────────────────────

DEFAULT_ARGS = {
    "owner": "ecommerce-data-eng",
    "depends_on_past": False,
    "email_on_failure": False,
    "email_on_retry": False,
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
    "execution_timeout": timedelta(hours=3),
}

# ── Config ────────────────────────────────────────────────────────────────────────

GCP_PROJECT = os.getenv("PIPELINE_PROJECT", "ecommerce-pipeline-XXXXXX")
GCP_REGION = os.getenv("PIPELINE_REGION", "us-east4")
RAW_BUCKET = os.getenv("RAW_BUCKET", "ecommerce-data-lake-raw-XXXXXXXXXXXX")
CURATED_BUCKET = os.getenv("CURATED_BUCKET", "ecommerce-data-lake-curated-XXXXXXXXXXXX")
TEMP_BUCKET = os.getenv("TEMP_BUCKET", "ecommerce-dataflow-temp-XXXXXXXXXXXX")
BQ_DATASET_RAW = os.getenv("BQ_DATASET_RAW", "ecommerce_raw")
BQ_DATASET_DW = os.getenv("BQ_DATASET_DW", "ecommerce_dw")
PUBSUB_TOPIC = os.getenv("PUBSUB_TOPIC", "")
DATAFLOW_SA = (
    f"ecommerce-dataflow-worker@{GCP_PROJECT}.iam.gserviceaccount.com"
)


# ── Task functions ────────────────────────────────────────────────────────────────


def check_gcs_raw(**context):
    """Verify raw source files exist in GCS before triggering pipeline."""
    client = storage.Client(project=GCP_PROJECT)
    bucket = client.bucket(RAW_BUCKET)

    blobs = list(bucket.list_blobs(prefix="orders/", max_results=1))
    if not blobs:
        raise ValueError(f"No files found in gs://{RAW_BUCKET}/orders/")

    print(f"Raw data present in gs://{RAW_BUCKET}/orders/")
    return {"bucket": RAW_BUCKET, "prefix": "orders/"}


def run_dataflow_etl(**context):
    """Launch Dataflow ETL job using the classic template."""
    from googleapiclient.discovery import build

    dataflow = build("dataflow", "v1b3")

    job_name = f"ecommerce-etl-orders-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}"

    body = {
        "jobName": job_name,
        "environment": {
            "tempLocation": f"gs://{TEMP_BUCKET}/dataflow-temp/",
            "serviceAccountEmail": DATAFLOW_SA,
            "machineType": "e2-medium",
        },
    }

    request = (
        dataflow.projects()
        .locations()
        .templates()
        .launch(
            projectId=GCP_PROJECT,
            location=GCP_REGION,
            body=body,
            gcsPath=f"gs://{TEMP_BUCKET}/templates/ecommerce_etl_orders",
        )
    )
    response = request.execute()
    job_id = response.get("job", {}).get("id", "unknown")
    print(f"Launched Dataflow orders ETL -> job_id={job_id}")
    return job_id


def populate_dimensions(**context):
    """Populate dimension tables from fact_orders using BigQuery SQL."""
    client = bigquery.Client(project=GCP_PROJECT)

    dim_queries = {
        "dim_customers": f"""
            MERGE `{BQ_DATASET_DW}.dim_customers` T
            USING (
                SELECT CustID, ANY_VALUE(CasID) AS CasID,
                       ANY_VALUE(email_hash) AS email_hash,
                       ANY_VALUE(phone_hash) AS phone_hash,
                       ANY_VALUE(Region) AS Region
                FROM `{BQ_DATASET_DW}.fact_orders`
                WHERE CustID IS NOT NULL
                GROUP BY CustID
            ) S ON T.CustID = S.CustID
            WHEN NOT MATCHED THEN INSERT (CustID, CasID, email_hash, phone_hash, Region)
            VALUES (S.CustID, S.CasID, S.email_hash, S.phone_hash, S.Region)
        """,
        "dim_regions": f"""
            MERGE `{BQ_DATASET_DW}.dim_regions` T
            USING (
                SELECT DISTINCT Region, 'EG' AS country
                FROM `{BQ_DATASET_DW}.fact_orders`
                WHERE Region IS NOT NULL
            ) S ON T.Region = S.Region
            WHEN NOT MATCHED THEN INSERT (Region, country)
            VALUES (S.Region, S.country)
        """,
        "dim_categories": f"""
            MERGE `{BQ_DATASET_DW}.dim_categories` T
            USING (
                SELECT DISTINCT Cat1, Cat2
                FROM `{BQ_DATASET_DW}.fact_orders`
                WHERE Cat1 IS NOT NULL
            ) S ON T.Cat1 = S.Cat1 AND T.Cat2 = S.Cat2
            WHEN NOT MATCHED THEN INSERT (Cat1, Cat2)
            VALUES (S.Cat1, S.Cat2)
        """,
        "dim_vouchers": f"""
            MERGE `{BQ_DATASET_DW}.dim_vouchers` T
            USING (
                SELECT V_Code, ANY_VALUE(V_Name) AS V_Name,
                       ANY_VALUE(V_Use) AS V_Use, ANY_VALUE(V_Prefix) AS V_Prefix
                FROM `{BQ_DATASET_DW}.fact_orders`
                WHERE V_Code IS NOT NULL AND V_Code != ''
                GROUP BY V_Code
            ) S ON T.V_Code = S.V_Code
            WHEN NOT MATCHED THEN INSERT (V_Code, V_Name, V_Use, V_Prefix)
            VALUES (S.V_Code, S.V_Name, S.V_Use, S.V_Prefix)
        """,
    }

    for table, query in dim_queries.items():
        job = client.query(query)
        job.result()
        print(f"Populated {table}: {job.num_dml_affected_rows} rows affected")


def run_dq_checks(**context):
    """Execute data quality checks against BigQuery star schema."""
    client = bigquery.Client(project=GCP_PROJECT)

    dq_queries = {
        "null_order_ids": f"""
            SELECT COUNT(*) AS bad_count
            FROM `{BQ_DATASET_DW}.fact_orders`
            WHERE OrderID IS NULL
        """,
        "null_customer_ids": f"""
            SELECT COUNT(*) AS bad_count
            FROM `{BQ_DATASET_DW}.fact_orders`
            WHERE CustID IS NULL
        """,
        "negative_gmv": f"""
            SELECT COUNT(*) AS bad_count
            FROM `{BQ_DATASET_DW}.fact_orders`
            WHERE GMV < 0
        """,
        "invalid_dates": f"""
            SELECT COUNT(*) AS bad_count
            FROM `{BQ_DATASET_DW}.fact_orders`
            WHERE OrderDate < '2023-01-01' OR OrderDate > '2023-05-31'
        """,
    }

    failures = []
    results = {}

    for check_name, query in dq_queries.items():
        result = client.query(query).result()
        count = list(result)[0].bad_count

        results[check_name] = count
        if count > 0:
            failures.append(f"{check_name}: {count} violations")

    if failures:
        raise ValueError("DQ checks FAILED:\n" + "\n".join(failures))

    print(f"All DQ checks passed: {results}")
    return results


def notify_success(**context):
    """Publish success notification to Pub/Sub."""
    if not PUBSUB_TOPIC:
        print("No PUBSUB_TOPIC configured, skipping notification")
        return

    publisher = pubsub_v1.PublisherClient()
    run_id = context.get("run_id", "unknown")

    publisher.publish(
        PUBSUB_TOPIC,
        data=json.dumps(
            {
                "pipeline": "ecommerce_gcp_pipeline",
                "run_id": run_id,
                "status": "SUCCESS",
                "completed_at": datetime.utcnow().isoformat() + "Z",
            }
        ).encode("utf-8"),
    )
    print("Success notification sent")


# ── DAG definition ────────────────────────────────────────────────────────────────

with DAG(
    dag_id="ecommerce_gcp_pipeline",
    description="End-to-end Ecommerce e-commerce pipeline: GCS -> Dataflow -> BigQuery",
    default_args=DEFAULT_ARGS,
    schedule_interval="0 2 * * *",
    start_date=datetime(2024, 1, 1),
    catchup=False,
    max_active_runs=1,
    tags=["ecommerce", "gcp", "ecommerce", "etl"],
) as dag:

    t_check_gcs = PythonOperator(
        task_id="check_gcs_raw",
        python_callable=check_gcs_raw,
    )

    t_etl = PythonOperator(
        task_id="run_dataflow_etl",
        python_callable=run_dataflow_etl,
    )

    t_dimensions = PythonOperator(
        task_id="populate_dimensions",
        python_callable=populate_dimensions,
    )

    t_dq = PythonOperator(
        task_id="run_dq_checks",
        python_callable=run_dq_checks,
    )

    t_notify = PythonOperator(
        task_id="notify_success",
        python_callable=notify_success,
    )

    # ── Task dependencies ─────────────────────────────────────────────────────────
    t_check_gcs >> t_etl >> t_dimensions >> t_dq >> t_notify
