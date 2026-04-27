# ── Cloud Function: GCS → Dataflow Trigger ───────────────────────────────────────
# Triggered by GCS object finalize on raw bucket → starts Dataflow ETL pipeline

# Zip the Cloud Function source
data "archive_file" "function_zip" {
  type        = "zip"
  source_dir  = "${path.root}/../cloud_functions/gcs_trigger/"
  output_path = "${path.root}/../cloud_functions/gcs_trigger.zip"
}

# Upload function source to GCS
resource "google_storage_bucket_object" "function_source" {
  name   = "cloud-functions/gcs_trigger-${data.archive_file.function_zip.output_md5}.zip"
  bucket = google_storage_bucket.dataflow_temp.name
  source = data.archive_file.function_zip.output_path
}

resource "google_cloudfunctions2_function" "gcs_trigger" {
  name        = "ecommerce-gcs-etl-trigger"
  location    = var.gcp_region
  description = "Triggered on GCS raw upload → starts Dataflow ETL pipeline"

  build_config {
    runtime     = "python311"
    entry_point = "gcs_trigger"

    source {
      storage_source {
        bucket = google_storage_bucket.dataflow_temp.name
        object = google_storage_bucket_object.function_source.name
      }
    }
  }

  service_config {
    max_instance_count = 1
    available_memory   = "256M"
    timeout_seconds    = 120

    environment_variables = {
      GCP_PROJECT    = var.gcp_project
      GCP_REGION     = "us-east4"
      RAW_BUCKET     = google_storage_bucket.raw.name
      CURATED_BUCKET = google_storage_bucket.curated.name
      TEMP_BUCKET    = google_storage_bucket.dataflow_temp.name
      BQ_DATASET_RAW = google_bigquery_dataset.raw.dataset_id
      BQ_DATASET_DW  = google_bigquery_dataset.dw.dataset_id
      PUBSUB_TOPIC   = google_pubsub_topic.pipeline_alerts.id
      DATAFLOW_SA    = google_service_account.dataflow.email
    }

    service_account_email = google_service_account.cloud_function.email
  }

  event_trigger {
    trigger_region = var.gcp_region
    event_type     = "google.cloud.storage.object.v1.finalized"

    event_filters {
      attribute = "bucket"
      value     = google_storage_bucket.raw.name
    }

    retry_policy = "RETRY_POLICY_DO_NOT_RETRY"
  }

  depends_on = [
    google_project_iam_member.function_invoker,
  ]
}
