#!/usr/bin/env bash
# =============================================================================
# Script: deploy.sh
# Purpose: Full deployment — Terraform apply, upload data, verify pipeline
# Usage: bash scripts/deploy.sh
# =============================================================================

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

echo "=============================================="
echo "  Ecommerce GCP Pipeline — Full Deployment"
echo "=============================================="
echo ""

# ── Step 1: Validate prerequisites ────────────────────────────────────────────────
echo "[1/5] Checking prerequisites..."

command -v terraform >/dev/null 2>&1 || { echo "ERROR: terraform not found"; exit 1; }
command -v gcloud >/dev/null 2>&1 || { echo "ERROR: gcloud CLI not found"; exit 1; }
command -v gsutil >/dev/null 2>&1 || { echo "ERROR: gsutil not found"; exit 1; }
command -v python3 >/dev/null 2>&1 || { echo "ERROR: python3 not found"; exit 1; }

GCP_PROJECT=$(gcloud config get-value project 2>/dev/null)
if [[ -z "$GCP_PROJECT" ]]; then
    echo "ERROR: No GCP project set (run: gcloud config set project PROJECT_ID)"
    exit 1
fi

echo "  GCP Project: ${GCP_PROJECT}"
echo "  Region: ${GCP_REGION:-europe-west1}"
echo "  Prerequisites OK"
echo ""

# ── Step 2: Anonymize PII ─────────────────────────────────────────────────────────
echo "[2/5] Anonymizing PII in orders data..."
python3 "$PROJECT_ROOT/scripts/anonymize_data.py"
echo ""

# ── Step 3: Terraform ─────────────────────────────────────────────────────────────
echo "[3/5] Deploying infrastructure with Terraform..."
cd "$PROJECT_ROOT/terraform"

if [[ ! -d ".terraform" ]]; then
    echo "  Initializing Terraform..."
    terraform init
fi

terraform plan -var="gcp_project=${GCP_PROJECT}" -out=tfplan
echo ""
read -rp "  Apply Terraform plan? [y/N] " confirm
if [[ "$confirm" != "y" && "$confirm" != "Y" ]]; then
    echo "  Aborting."
    exit 0
fi

terraform apply tfplan
echo "  Terraform apply complete"
echo ""

# ── Step 4: Upload raw data ───────────────────────────────────────────────────────
echo "[4/5] Uploading raw data to GCS..."
cd "$PROJECT_ROOT"

RAW_BUCKET=$(terraform -chdir=terraform output -raw raw_bucket_name 2>/dev/null || echo "ecommerce-data-lake-raw")
export RAW_BUCKET

bash scripts/upload_to_gcs.sh
echo "  Data upload complete"
echo ""

# ── Step 5: Verify ───────────────────────────────────────────────────────────────
echo "[5/5] Verifying deployment..."

COMPOSER_URI=$(terraform -chdir=terraform output -raw composer_airflow_uri 2>/dev/null || echo "unknown")
echo "  Cloud Composer Airflow UI: ${COMPOSER_URI}"

gsutil ls "gs://${RAW_BUCKET}/orders/" 2>/dev/null && echo "  Raw data present in GCS"

echo ""
echo "=============================================="
echo "  Deployment complete!"
echo "=============================================="
echo ""
echo "Next steps:"
echo "  1. Trigger pipeline: Go to Composer Airflow UI → trigger ecommerce_gcp_pipeline DAG"
echo "  2. Monitor Dataflow: GCP Console → Dataflow → Jobs"
echo "  3. Query data: GCP Console → BigQuery → ecommerce_dw dataset"
echo "  4. View dashboard: Looker Studio (connect to ecommerce_dw.fact_orders)"
echo "  5. Teardown: make teardown"
