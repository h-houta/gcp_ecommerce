# ── Service Accounts & IAM ────────────────────────────────────────────────────────
# Three service accounts: Cloud Function, Dataflow, Composer

# ── Cloud Function Service Account ──────────────────────────────────────────────

resource "google_service_account" "cloud_function" {
  account_id   = "ecommerce-cf-trigger"
  display_name = "Ecommerce Cloud Function GCS Trigger"
}

resource "google_project_iam_member" "function_invoker" {
  project = var.gcp_project
  role    = "roles/run.invoker"
  member  = "serviceAccount:${google_service_account.cloud_function.email}"
}

resource "google_project_iam_member" "function_dataflow" {
  project = var.gcp_project
  role    = "roles/dataflow.developer"
  member  = "serviceAccount:${google_service_account.cloud_function.email}"
}

resource "google_project_iam_member" "function_storage" {
  project = var.gcp_project
  role    = "roles/storage.objectViewer"
  member  = "serviceAccount:${google_service_account.cloud_function.email}"
}

resource "google_project_iam_member" "function_pubsub" {
  project = var.gcp_project
  role    = "roles/pubsub.publisher"
  member  = "serviceAccount:${google_service_account.cloud_function.email}"
}

# ── Dataflow Service Account ────────────────────────────────────────────────────

resource "google_service_account" "dataflow" {
  account_id   = "ecommerce-dataflow-worker"
  display_name = "Ecommerce Dataflow ETL Worker"
}

resource "google_project_iam_member" "dataflow_worker" {
  project = var.gcp_project
  role    = "roles/dataflow.worker"
  member  = "serviceAccount:${google_service_account.dataflow.email}"
}

resource "google_project_iam_member" "dataflow_storage_raw" {
  project = var.gcp_project
  role    = "roles/storage.objectViewer"
  member  = "serviceAccount:${google_service_account.dataflow.email}"
}

resource "google_project_iam_member" "dataflow_storage_curated" {
  project = var.gcp_project
  role    = "roles/storage.objectAdmin"
  member  = "serviceAccount:${google_service_account.dataflow.email}"
}

resource "google_project_iam_member" "dataflow_bq" {
  project = var.gcp_project
  role    = "roles/bigquery.dataEditor"
  member  = "serviceAccount:${google_service_account.dataflow.email}"
}

resource "google_project_iam_member" "dataflow_bq_job" {
  project = var.gcp_project
  role    = "roles/bigquery.jobUser"
  member  = "serviceAccount:${google_service_account.dataflow.email}"
}

# ── Composer Service Account ────────────────────────────────────────────────────

resource "google_service_account" "composer" {
  account_id   = "ecommerce-composer-worker"
  display_name = "Ecommerce Cloud Composer Worker"
}

resource "google_project_iam_member" "composer_worker" {
  project = var.gcp_project
  role    = "roles/composer.worker"
  member  = "serviceAccount:${google_service_account.composer.email}"
}

resource "google_project_iam_member" "composer_storage" {
  project = var.gcp_project
  role    = "roles/storage.objectAdmin"
  member  = "serviceAccount:${google_service_account.composer.email}"
}

resource "google_project_iam_member" "composer_bq" {
  project = var.gcp_project
  role    = "roles/bigquery.dataEditor"
  member  = "serviceAccount:${google_service_account.composer.email}"
}

resource "google_project_iam_member" "composer_bq_job" {
  project = var.gcp_project
  role    = "roles/bigquery.jobUser"
  member  = "serviceAccount:${google_service_account.composer.email}"
}

resource "google_project_iam_member" "composer_dataflow" {
  project = var.gcp_project
  role    = "roles/dataflow.developer"
  member  = "serviceAccount:${google_service_account.composer.email}"
}
