"""
Cloud Function: ecommerce-gcs-etl-trigger
=======================================
Triggered by GCS object finalize events on the raw bucket.

Flow:
  1. Parse the GCS event to determine which file landed
  2. Launch a Dataflow ETL job to transform the data
  3. On failure → publish Pub/Sub alert

Environment variables (set by Terraform):
  GCP_PROJECT, GCP_REGION, RAW_BUCKET, CURATED_BUCKET,
  TEMP_BUCKET, BQ_DATASET_RAW, BQ_DATASET_DW, PUBSUB_TOPIC
"""

from __future__ import annotations

import json
import logging
import os

import functions_framework
from google.cloud import pubsub_v1

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

# ── Env vars ──────────────────────────────────────────────────────────────────────

GCP_PROJECT = os.environ["GCP_PROJECT"]
GCP_REGION = os.environ["GCP_REGION"]
RAW_BUCKET = os.environ["RAW_BUCKET"]
CURATED_BUCKET = os.environ["CURATED_BUCKET"]
TEMP_BUCKET = os.environ["TEMP_BUCKET"]
BQ_DATASET_DW = os.environ["BQ_DATASET_DW"]
PUBSUB_TOPIC = os.environ["PUBSUB_TOPIC"]
DATAFLOW_SA = os.environ["DATAFLOW_SA"]

publisher = pubsub_v1.PublisherClient()


# ── Pub/Sub helpers ──────────────────────────────────────────────────────────────


def publish_alert(subject: str, message: str) -> None:
    try:
        publisher.publish(
            PUBSUB_TOPIC,
            data=json.dumps({"subject": subject, "message": message}).encode("utf-8"),
        )
    except Exception as e:
        logger.error("Failed to publish Pub/Sub alert: %s", e)


# ── Dataflow job launcher ────────────────────────────────────────────────────────


def launch_dataflow_job(file_name: str, bucket_name: str) -> str:
    """Launch a Dataflow job for the uploaded file."""
    from googleapiclient.discovery import build

    dataflow = build("dataflow", "v1b3")

    job_name = f"ecommerce-etl-orders-{file_name.replace('/', '-').replace('.', '-')}"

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
    logger.info("Launched Dataflow job %s → id=%s", job_name, job_id)
    return job_id


# ── Main handler ──────────────────────────────────────────────────────────────────


@functions_framework.cloud_event
def gcs_trigger(cloud_event):
    """Handle GCS object finalize event."""
    data = cloud_event.data

    bucket_name = data["bucket"]
    file_name = data["name"]
    logger.info("GCS event: gs://%s/%s", bucket_name, file_name)

    # Only process JSONL files in the orders/ prefix
    if not file_name.startswith("orders/") or not file_name.endswith(".json"):
        logger.info("Skipping non-orders file: %s", file_name)
        return "Skipped", 200

    try:
        job_id = launch_dataflow_job(file_name, bucket_name)
        return json.dumps({"message": "Pipeline triggered", "job_id": job_id}), 200
    except Exception as e:
        logger.error("Failed to launch Dataflow job: %s", e)
        publish_alert(
            subject="[ECOMMERCE] Dataflow job launch FAILED",
            message=f"File: gs://{bucket_name}/{file_name}\nError: {str(e)}",
        )
        return json.dumps({"error": str(e)}), 500
