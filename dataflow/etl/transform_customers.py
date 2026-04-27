"""
Dataflow ETL Job: transform_customers
=======================================
Extracts dim_customers from the denormalized orders dataset.

- Deduplicate on CustID
- Hash PII (email, phone)
- Write to BigQuery dim_customers
"""

from __future__ import annotations

import argparse
import hashlib
import json
import logging
from typing import Any, Dict

logger = logging.getLogger(__name__)


DIM_CUSTOMERS_SCHEMA = {
    "fields": [
        {"name": "CustID", "type": "STRING"},
        {"name": "CasID", "type": "STRING"},
        {"name": "email_hash", "type": "STRING"},
        {"name": "phone_hash", "type": "STRING"},
        {"name": "Region", "type": "STRING"},
    ]
}


def parse_jsonl(line: str) -> Dict[str, Any]:
    return json.loads(line)


def extract_customer(record: Dict[str, Any]) -> Dict[str, Any]:
    email = (record.get("Email") or "").strip().lower()
    phone = (record.get("Phone") or "").strip()

    return {
        "CustID": record.get("CustID"),
        "CasID": record.get("CasID"),
        "email_hash": hashlib.sha256(email.encode()).hexdigest() if email else None,
        "phone_hash": hashlib.sha256(phone.encode()).hexdigest() if phone else None,
        "Region": (record.get("Region") or "").strip().title(),
    }


def run(argv=None):
    import apache_beam as beam
    from apache_beam.io.gcp.bigquery import WriteToBigQuery
    from apache_beam.options.pipeline_options import PipelineOptions, SetupOptions

    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--bq_dataset", required=True)
    parser.add_argument("--project", required=True)

    known_args, pipeline_args = parser.parse_known_args(argv)
    pipeline_options = PipelineOptions(pipeline_args)
    pipeline_options.view_as(SetupOptions).save_main_session = True

    with beam.Pipeline(options=pipeline_options) as p:
        customers = (
            p
            | "ReadJSONL" >> beam.io.ReadFromText(known_args.input)
            | "ParseJSON" >> beam.Map(parse_jsonl)
            | "ExtractCustomer" >> beam.Map(extract_customer)
            | "DedupKey" >> beam.Map(lambda r: (r["CustID"], r))
            | "GroupByKey" >> beam.GroupByKey()
            | "TakeFirst" >> beam.Map(lambda kv: next(iter(kv[1])))
        )

        customers | "WriteToBQ" >> WriteToBigQuery(
            table=f"{known_args.project}:{known_args.bq_dataset}.dim_customers",
            schema=DIM_CUSTOMERS_SCHEMA,
            write_disposition=beam.io.BigQueryDisposition.WRITE_TRUNCATE,
            create_disposition=beam.io.BigQueryDisposition.CREATE_IF_NEEDED,
        )


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run()
