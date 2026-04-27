variable "gcp_project" {
  description = "GCP project ID"
  type        = string
}

variable "gcp_region" {
  description = "GCP region for all resources"
  type        = string
  default     = "europe-west1"
}

variable "project_label" {
  description = "Label applied to every resource"
  type        = string
  default     = "ecommerce-gcp-pipeline"
}

variable "environment" {
  description = "Deployment environment"
  type        = string
  default     = "dev"
}

variable "raw_bucket_name" {
  description = "GCS bucket for raw JSONL landing zone"
  type        = string
  default     = "ecommerce-data-lake-raw"
}

variable "curated_bucket_name" {
  description = "GCS bucket for curated Parquet output"
  type        = string
  default     = "ecommerce-data-lake-curated"
}

variable "dataflow_temp_bucket" {
  description = "GCS bucket for Dataflow temp/staging files"
  type        = string
  default     = "ecommerce-dataflow-temp"
}

variable "bq_dataset_raw" {
  description = "BigQuery dataset for raw/staging tables"
  type        = string
  default     = "ecommerce_raw"
}

variable "bq_dataset_curated" {
  description = "BigQuery dataset for curated/transformed tables"
  type        = string
  default     = "ecommerce_curated"
}

variable "bq_dataset_dw" {
  description = "BigQuery dataset for star schema (dimensional warehouse)"
  type        = string
  default     = "ecommerce_dw"
}

variable "composer_env_name" {
  description = "Cloud Composer environment name"
  type        = string
  default     = "ecommerce-composer"
}

variable "nearline_transition_days" {
  description = "Days before raw GCS objects transition to Nearline"
  type        = number
  default     = 90
}

variable "billing_account" {
  description = "GCP billing account ID"
  type        = string
}

variable "alert_email" {
  description = "Email address for pipeline failure alerts"
  type        = string
  default     = "alerts@example.com"
}
