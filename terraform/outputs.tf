output "raw_bucket_name" {
  description = "GCS raw landing bucket"
  value       = google_storage_bucket.raw.name
}

output "curated_bucket_name" {
  description = "GCS curated Parquet bucket"
  value       = google_storage_bucket.curated.name
}

output "bq_dataset_raw" {
  description = "BigQuery raw dataset"
  value       = google_bigquery_dataset.raw.dataset_id
}

output "bq_dataset_curated" {
  description = "BigQuery curated dataset"
  value       = google_bigquery_dataset.curated.dataset_id
}

output "bq_dataset_dw" {
  description = "BigQuery dimensional warehouse dataset"
  value       = google_bigquery_dataset.dw.dataset_id
}

output "cloud_function_uri" {
  description = "Cloud Function URI for GCS trigger"
  value       = try(google_cloudfunctions2_function.gcs_trigger.service_config[0].uri, "pending")
}

output "composer_airflow_uri" {
  description = "Cloud Composer Airflow web UI URL"
  value       = google_composer_environment.ecommerce.config[0].airflow_uri
}

output "composer_dag_gcs_prefix" {
  description = "GCS path for Composer DAG uploads"
  value       = google_composer_environment.ecommerce.config[0].dag_gcs_prefix
}

output "pubsub_alert_topic" {
  description = "Pub/Sub topic for pipeline alerts"
  value       = google_pubsub_topic.pipeline_alerts.id
}

output "dataflow_sa_email" {
  description = "Dataflow worker service account email"
  value       = google_service_account.dataflow.email
}
