# ── Cloud Composer (Managed Airflow) ──────────────────────────────────────────────
# Composer 2 with smallest footprint for dev/portfolio use

resource "google_composer_environment" "ecommerce" {
  name   = var.composer_env_name
  region = var.gcp_region

  config {
    software_config {
      image_version = "composer-3-airflow-2.10.5-build.31"

      env_variables = {
        PIPELINE_PROJECT = var.gcp_project
        PIPELINE_REGION  = var.gcp_region
        RAW_BUCKET       = google_storage_bucket.raw.name
        CURATED_BUCKET   = google_storage_bucket.curated.name
        TEMP_BUCKET      = google_storage_bucket.dataflow_temp.name
        BQ_DATASET_RAW   = google_bigquery_dataset.raw.dataset_id
        BQ_DATASET_DW    = google_bigquery_dataset.dw.dataset_id
      }

      pypi_packages = {
        "google-cloud-bigquery" = ">=3.20"
        "google-cloud-storage"  = ">=2.16"
      }
    }

    workloads_config {
      scheduler {
        cpu        = 0.5
        memory_gb  = 2.0
        storage_gb = 1
        count      = 1
      }
      web_server {
        cpu        = 0.5
        memory_gb  = 2.0
        storage_gb = 1
      }
      worker {
        cpu        = 0.5
        memory_gb  = 2.0
        storage_gb = 1
        min_count  = 1
        max_count  = 2
      }
    }

    environment_size = "ENVIRONMENT_SIZE_SMALL"

    node_config {
      service_account = "${data.google_project.current.number}-compute@developer.gserviceaccount.com"
    }
  }
}
