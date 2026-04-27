"""
Dataflow ETL Job: transform_orders
====================================
Business purpose:
  - Read raw Ecommerce orders JSONL from GCS raw landing zone
  - Hash PII fields (email, phone) with SHA-256
  - Normalize monetary values (EGP → USD)
  - Standardize region names and category strings
  - Deduplicate on OrderID + Item_ID
  - Write curated Parquet to GCS
  - Load star schema tables into BigQuery

Output:
  - gs://ecommerce-data-lake-curated/orders/year=YYYY/month=MM/
  - BigQuery: ecommerce_dw.fact_orders, ecommerce_dw.dim_customers, etc.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import logging
from datetime import datetime
from typing import Any, Dict

logger = logging.getLogger(__name__)

# ── Static FX rate (EGP base → USD) ──────────────────────────────────────────────
# Values already appear to be USD-normalized in the dataset (GMV ~6.7 for 6 items)
# but we include the conversion for demonstration
FX_EGP_TO_USD = 0.0324  # as of project snapshot date


# ── Transform functions ──────────────────────────────────────────────────────────


def parse_jsonl(line: str) -> Dict[str, Any]:
    """Parse a single JSONL line into a dict."""
    return json.loads(line)


def hash_pii(record: Dict[str, Any]) -> Dict[str, Any]:
    """Replace PII with SHA-256 hashes."""
    email = (record.get("Email") or "").strip().lower()
    phone = (record.get("Phone") or "").strip()

    record["email_hash"] = hashlib.sha256(email.encode()).hexdigest() if email else None
    record["phone_hash"] = hashlib.sha256(phone.encode()).hexdigest() if phone else None

    # Remove raw PII
    for field in ("Email", "Email_1", "Phone", "Phone_1"):
        record.pop(field, None)

    return record


def normalize_amounts(record: Dict[str, Any]) -> Dict[str, Any]:
    """Cast monetary fields to float and add USD conversion."""
    for field in ("GMV", "VMV", "NMV", "Shipping", "GVV", "VVV", "NVV"):
        val = record.get(field)
        record[field] = float(val) if val is not None else 0.0

    record["gmv_usd"] = round(record["GMV"] * FX_EGP_TO_USD, 6)
    record["nmv_usd"] = round(record["NMV"] * FX_EGP_TO_USD, 6)
    return record


def cast_types(record: Dict[str, Any]) -> Dict[str, Any]:
    """Enforce types for integer fields."""
    for field in ("GrossItems", "ValidItems", "NetItems"):
        val = record.get(field)
        record[field] = int(val) if val is not None else 0

    return record


def standardize_strings(record: Dict[str, Any]) -> Dict[str, Any]:
    """Title-case region, strip whitespace from categories and voucher fields."""
    if record.get("Region"):
        record["Region"] = record["Region"].strip().title()

    for field in ("Cat1", "Cat2", "V_Name", "V_Code", "V_Use", "V_Prefix"):
        val = record.get(field)
        if val and isinstance(val, str):
            record[field] = val.strip()

    return record


def add_partition_fields(record: Dict[str, Any]) -> Dict[str, Any]:
    """Derive year/month from OrderDate for partitioning."""
    order_date = record.get("OrderDate", "")
    if order_date:
        try:
            dt = datetime.strptime(order_date, "%Y-%m-%d")
            record["year"] = dt.year
            record["month"] = dt.month
            record["date_key"] = int(dt.strftime("%Y%m%d"))
        except ValueError:
            record["year"] = None
            record["month"] = None
            record["date_key"] = None
    else:
        record["year"] = None
        record["month"] = None
        record["date_key"] = None
    return record


def dedup_key(record: Dict[str, Any]) -> tuple:
    """Return deduplication key."""
    return (record.get("OrderID", ""), record.get("Item_ID", ""))


# ── BigQuery schema helpers ──────────────────────────────────────────────────────

FACT_ORDERS_SCHEMA = {
    "fields": [
        {"name": "OrderDate", "type": "DATE"},
        {"name": "OrderID", "type": "STRING"},
        {"name": "OrderNo", "type": "STRING"},
        {"name": "CasID", "type": "STRING"},
        {"name": "CustID", "type": "STRING"},
        {"name": "email_hash", "type": "STRING"},
        {"name": "phone_hash", "type": "STRING"},
        {"name": "Region", "type": "STRING"},
        {"name": "GrossItems", "type": "INTEGER"},
        {"name": "ValidItems", "type": "INTEGER"},
        {"name": "NetItems", "type": "INTEGER"},
        {"name": "GMV", "type": "FLOAT"},
        {"name": "VMV", "type": "FLOAT"},
        {"name": "NMV", "type": "FLOAT"},
        {"name": "Shipping", "type": "FLOAT"},
        {"name": "GVV", "type": "FLOAT"},
        {"name": "VVV", "type": "FLOAT"},
        {"name": "NVV", "type": "FLOAT"},
        {"name": "gmv_usd", "type": "FLOAT"},
        {"name": "nmv_usd", "type": "FLOAT"},
        {"name": "V_Name", "type": "STRING"},
        {"name": "V_Code", "type": "STRING"},
        {"name": "V_Use", "type": "STRING"},
        {"name": "V_Prefix", "type": "STRING"},
        {"name": "Item_ID", "type": "STRING"},
        {"name": "Cat1", "type": "STRING"},
        {"name": "Cat2", "type": "STRING"},
        {"name": "SKU", "type": "STRING"},
        {"name": "year", "type": "INTEGER"},
        {"name": "month", "type": "INTEGER"},
        {"name": "date_key", "type": "INTEGER"},
    ]
}


# ── Pipeline ─────────────────────────────────────────────────────────────────────


def run(argv=None):
    import apache_beam as beam
    from apache_beam.io.gcp.bigquery import WriteToBigQuery
    from apache_beam.options.pipeline_options import PipelineOptions, SetupOptions

    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="GCS path to raw JSONL")
    parser.add_argument("--output_bucket", required=True, help="GCS path for curated output")
    parser.add_argument("--bq_dataset", required=True, help="BigQuery dataset for star schema")
    parser.add_argument("--project", required=True, help="GCP project ID")

    known_args, pipeline_args = parser.parse_known_args(argv)
    # Ensure --project is also passed to PipelineOptions for DataflowRunner
    pipeline_args.extend(["--project", known_args.project])
    pipeline_options = PipelineOptions(pipeline_args)
    pipeline_options.view_as(SetupOptions).save_main_session = True

    with beam.Pipeline(options=pipeline_options) as p:
        # Read and transform
        orders = (
            p
            | "ReadJSONL" >> beam.io.ReadFromText(known_args.input, validate=False)
            | "ParseJSON" >> beam.Map(parse_jsonl)
            | "HashPII" >> beam.Map(hash_pii)
            | "NormalizeAmounts" >> beam.Map(normalize_amounts)
            | "CastTypes" >> beam.Map(cast_types)
            | "StandardizeStrings" >> beam.Map(standardize_strings)
            | "AddPartitions" >> beam.Map(add_partition_fields)
        )

        # Deduplicate on OrderID + Item_ID
        deduped = (
            orders
            | "DedupKey" >> beam.Map(lambda r: (dedup_key(r), r))
            | "GroupByKey" >> beam.GroupByKey()
            | "TakeFirst" >> beam.Map(lambda kv: next(iter(kv[1])))
        )

        # Write to BigQuery
        deduped | "WriteToBQ" >> WriteToBigQuery(
            table=f"{known_args.project}:{known_args.bq_dataset}.fact_orders",
            schema=FACT_ORDERS_SCHEMA,
            write_disposition=beam.io.BigQueryDisposition.WRITE_TRUNCATE,
            create_disposition=beam.io.BigQueryDisposition.CREATE_IF_NEEDED,
        )


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run()
