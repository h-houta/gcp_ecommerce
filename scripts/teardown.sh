#!/usr/bin/env bash
# =============================================================================
# Script: teardown.sh
# Purpose: Destroy ALL GCP resources for this project (irreversible)
#          Empties GCS buckets before Terraform destroy
# WARNING: This will permanently delete all data and infrastructure.
# =============================================================================

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

echo "=============================================="
echo "  ECOMMERCE GCP PIPELINE — TEARDOWN"
echo "  This will destroy ALL GCP resources."
echo "=============================================="
echo ""
read -rp "Type 'destroy' to confirm: " confirm
if [[ "$confirm" != "destroy" ]]; then
    echo "Cancelled."
    exit 0
fi

GCP_PROJECT=$(gcloud config get-value project 2>/dev/null)
PROJECT_NUMBER=$(gcloud projects describe "$GCP_PROJECT" --format='value(projectNumber)' 2>/dev/null)

# ── Step 1: Empty GCS buckets (required before Terraform destroy) ──────────────────
echo ""
echo "[1/3] Emptying GCS buckets..."

BUCKETS=(
    "ecommerce-data-lake-raw-${PROJECT_NUMBER}"
    "ecommerce-data-lake-curated-${PROJECT_NUMBER}"
    "ecommerce-dataflow-temp-${PROJECT_NUMBER}"
)

for bucket in "${BUCKETS[@]}"; do
    if gsutil ls "gs://${bucket}/" 2>/dev/null; then
        echo "  Emptying: gs://${bucket}/"
        gsutil -m rm -r "gs://${bucket}/**" 2>/dev/null || true
        echo "  Emptied: ${bucket}"
    else
        echo "  SKIP (not found): ${bucket}"
    fi
done

# ── Step 2: Terraform destroy ─────────────────────────────────────────────────────
echo ""
echo "[2/3] Running terraform destroy..."
cd "$PROJECT_ROOT/terraform"
terraform destroy -var="gcp_project=${GCP_PROJECT}" -auto-approve
echo "  Terraform destroy complete"

# ── Step 3: Clean local artifacts ─────────────────────────────────────────────────
echo ""
echo "[3/3] Cleaning local artifacts..."
rm -f "$PROJECT_ROOT/terraform/tfplan"
rm -f "$PROJECT_ROOT/cloud_functions/gcs_trigger.zip"
echo "  Local artifacts cleaned"

echo ""
echo "=============================================="
echo "  Teardown complete. GCP costs stopped."
echo "=============================================="
