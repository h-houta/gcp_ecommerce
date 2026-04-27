"""
Dataflow ETL Job: transform_categories
========================================
Extracts dim_categories from the denormalized orders dataset.

- Deduplicate on Cat1 + Cat2 combination
- Standardize strings
- Write to BigQuery dim_categories
"""

from __future__ import annotations

import argparse
import json
import logging
from typing import Any, Dict

logger = logging.getLogger(__name__)


DIM_CATEGORIES_SCHEMA = {
    "fields": [
        {"name": "Cat1", "type": "STRING"},
        {"name": "Cat2", "type": "STRING"},
    ]
}


def parse_jsonl(line: str) -> Dict[str, Any]:
    return json.loads(line)


def extract_category(record: Dict[str, Any]) -> Dict[str, Any]:
    cat1 = (record.get("Cat1") or "").strip().title()
    cat2 = (record.get("Cat2") or "").strip().title()
    return {"Cat1": cat1, "Cat2": cat2}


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
        categories = (
            p
            | "ReadJSONL" >> beam.io.ReadFromText(known_args.input)
            | "ParseJSON" >> beam.Map(parse_jsonl)
            | "ExtractCategory" >> beam.Map(extract_category)
            | "DedupKey" >> beam.Map(lambda r: ((r["Cat1"], r["Cat2"]), r))
            | "GroupByKey" >> beam.GroupByKey()
            | "TakeFirst" >> beam.Map(lambda kv: next(iter(kv[1])))
        )

        categories | "WriteToBQ" >> WriteToBigQuery(
            table=f"{known_args.project}:{known_args.bq_dataset}.dim_categories",
            schema=DIM_CATEGORIES_SCHEMA,
            write_disposition=beam.io.BigQueryDisposition.WRITE_TRUNCATE,
            create_disposition=beam.io.BigQueryDisposition.CREATE_IF_NEEDED,
        )


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run()
