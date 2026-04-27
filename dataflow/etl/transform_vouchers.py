"""
Dataflow ETL Job: transform_vouchers
======================================
Extracts dim_vouchers from the denormalized orders dataset.

- Deduplicate on V_Code
- Standardize strings
- Write to BigQuery dim_vouchers
"""

from __future__ import annotations

import argparse
import json
import logging
from typing import Any, Dict

logger = logging.getLogger(__name__)


DIM_VOUCHERS_SCHEMA = {
    "fields": [
        {"name": "V_Code", "type": "STRING"},
        {"name": "V_Name", "type": "STRING"},
        {"name": "V_Use", "type": "STRING"},
        {"name": "V_Prefix", "type": "STRING"},
    ]
}


def parse_jsonl(line: str) -> Dict[str, Any]:
    return json.loads(line)


def extract_voucher(record: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "V_Code": (record.get("V_Code") or "").strip(),
        "V_Name": (record.get("V_Name") or "").strip(),
        "V_Use": (record.get("V_Use") or "").strip(),
        "V_Prefix": (record.get("V_Prefix") or "").strip(),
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
        vouchers = (
            p
            | "ReadJSONL" >> beam.io.ReadFromText(known_args.input)
            | "ParseJSON" >> beam.Map(parse_jsonl)
            | "ExtractVoucher" >> beam.Map(extract_voucher)
            | "FilterNA" >> beam.Filter(lambda r: r["V_Code"] != "N/A")
            | "DedupKey" >> beam.Map(lambda r: (r["V_Code"], r))
            | "GroupByKey" >> beam.GroupByKey()
            | "TakeFirst" >> beam.Map(lambda kv: next(iter(kv[1])))
        )

        vouchers | "WriteToBQ" >> WriteToBigQuery(
            table=f"{known_args.project}:{known_args.bq_dataset}.dim_vouchers",
            schema=DIM_VOUCHERS_SCHEMA,
            write_disposition=beam.io.BigQueryDisposition.WRITE_TRUNCATE,
            create_disposition=beam.io.BigQueryDisposition.CREATE_IF_NEEDED,
        )


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run()
