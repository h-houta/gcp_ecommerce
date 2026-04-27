#!/usr/bin/env bash
# =============================================================================
# Script: upload_to_gcs.sh
# Purpose: Upload anonymized raw JSONL files to GCS raw landing bucket
# Prerequisites:
#   - gcloud CLI configured (gcloud auth login)
#   - Anonymized data exists in data/ (run: make anonymize first)
#   - RAW_BUCKET env var set (or edit BUCKET below)
# Usage: bash scripts/upload_to_gcs.sh
# =============================================================================

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
DATA_DIR="$PROJECT_ROOT/data"

# Read from env or use placeholder (Terraform sets actual name with project number suffix)
BUCKET="${RAW_BUCKET:-ecommerce-data-lake-raw}"

echo "Uploading raw data files to gs://${BUCKET}/"
echo ""

# Upload the orders JSONL file
ORDERS_FILE="$DATA_DIR/bq-results-20230601-071336-1685603701199/EG Orders Jan_23-May_23 .json"

if [[ -f "$ORDERS_FILE" ]]; then
    echo "  Uploading: orders JSONL → gs://${BUCKET}/orders/"
    gsutil -m cp "$ORDERS_FILE" "gs://${BUCKET}/orders/eg_orders.json"
    UPLOADED=1
else
    echo "  SKIPPING: orders file not found at $ORDERS_FILE"
    UPLOADED=0
fi

echo ""
echo "Done: ${UPLOADED} file(s) uploaded."
