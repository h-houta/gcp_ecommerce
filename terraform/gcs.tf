# ── GCS Buckets ──────────────────────────────────────────────────────────────────
# Raw landing zone, curated Parquet store, Dataflow temp

resource "google_storage_bucket" "raw" {
  name                        = "${var.raw_bucket_name}-${data.google_project.current.number}"
  location                    = var.gcp_region
  uniform_bucket_level_access = true
  force_destroy               = true # Set false in production

  versioning {
    enabled = true
  }

  # Lifecycle: transition raw files to Nearline after 90 days, delete after 365
  lifecycle_rule {
    condition {
      age = var.nearline_transition_days
    }
    action {
      type          = "SetStorageClass"
      storage_class = "NEARLINE"
    }
  }

  lifecycle_rule {
    condition {
      age = 365
    }
    action {
      type = "Delete"
    }
  }
}

# ── Curated (Parquet) Bucket ─────────────────────────────────────────────────────

resource "google_storage_bucket" "curated" {
  name                        = "${var.curated_bucket_name}-${data.google_project.current.number}"
  location                    = var.gcp_region
  uniform_bucket_level_access = true
  force_destroy               = true

  versioning {
    enabled = true
  }
}

# ── Dataflow Temp Bucket ─────────────────────────────────────────────────────────

resource "google_storage_bucket" "dataflow_temp" {
  name                        = "${var.dataflow_temp_bucket}-${data.google_project.current.number}"
  location                    = var.gcp_region
  uniform_bucket_level_access = true
  force_destroy               = true

  lifecycle_rule {
    condition {
      age = 7
    }
    action {
      type = "Delete"
    }
  }
}
