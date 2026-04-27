"""
Anonymize PII in the raw Ecommerce orders JSONL file.

This dataset has been anonymized for public portfolio use:
  - Emails → SHA-256 hashed
  - Phones → SHA-256 hashed
  - CasID  → SHA-256 hashed (could be linked to customer identity)

Original file is overwritten with the anonymized version.
"""

import hashlib
import json
import sys
from pathlib import Path

RAW_DIR = Path(__file__).parent.parent / "data" / "bq-results-20230601-071336-1685603701199"
INPUT_FILE = RAW_DIR / "EG Orders Jan_23-May_23 .json"
OUTPUT_FILE = RAW_DIR / "EG Orders Jan_23-May_23 .json"


def sha256(value: str) -> str:
    if not value or not value.strip():
        return ""
    return hashlib.sha256(value.strip().lower().encode("utf-8")).hexdigest()


def anonymize_record(record: dict) -> dict:
    """Hash PII fields in a single order record."""
    for field in ("Email", "Email_1"):
        if record.get(field):
            record[field] = sha256(record[field])

    for field in ("Phone", "Phone_1"):
        if record.get(field):
            record[field] = sha256(record[field])

    if record.get("CasID"):
        record["CasID"] = sha256(record["CasID"])

    return record


def main() -> None:
    if not INPUT_FILE.exists():
        print(f"ERROR: {INPUT_FILE} not found")
        sys.exit(1)

    print(f"Anonymizing PII in {INPUT_FILE.name}...")

    records = []
    with open(INPUT_FILE) as f:
        for line in f:
            record = json.loads(line)
            records.append(anonymize_record(record))

    with open(OUTPUT_FILE, "w") as f:
        for record in records:
            f.write(json.dumps(record) + "\n")

    print(f"Done: {len(records)} records anonymized.")
    print("Emails, phones, and CasIDs hashed with SHA-256.")
    print("File is now safe for public GitHub / Upwork showcase.")


if __name__ == "__main__":
    main()
