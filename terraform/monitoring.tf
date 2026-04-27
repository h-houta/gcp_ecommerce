# ── Pub/Sub Topic for Alerts ──────────────────────────────────────────────────────

resource "google_pubsub_topic" "pipeline_alerts" {
  name = "ecommerce-pipeline-alerts"
}

resource "google_pubsub_subscription" "email_alert" {
  name  = "ecommerce-pipeline-alerts-email"
  topic = google_pubsub_topic.pipeline_alerts.id

  # Pull subscription — messages can be consumed by a monitoring worker
  expiration_policy {
    ttl = "2678400s" # 31 days
  }
}

# ── Cloud Monitoring Alert: Dataflow Job Failure ─────────────────────────────────

resource "google_monitoring_alert_policy" "dataflow_failure" {
  display_name = "Ecommerce Dataflow Job Failure"
  combiner     = "OR"

  conditions {
    display_name = "Dataflow job failed"

    condition_threshold {
      filter          = "resource.type = \"dataflow_job\" AND metric.type = \"dataflow.googleapis.com/job/is_failed\""
      comparison      = "COMPARISON_GT"
      threshold_value = 0
      duration        = "0s"

      aggregations {
        alignment_period   = "300s"
        per_series_aligner = "ALIGN_SUM"
      }
    }
  }

  notification_channels = [google_monitoring_notification_channel.email.name]
}

# ── Cloud Monitoring Alert: Budget ───────────────────────────────────────────────

resource "google_monitoring_notification_channel" "email" {
  display_name = "Pipeline Alert Email"
  type         = "email"

  labels = {
    email_address = var.alert_email
  }
}

resource "google_billing_budget" "pipeline_budget" {
  billing_account = var.billing_account
  display_name    = "Ecommerce Pipeline Budget"

  budget_filter {
    projects = ["projects/${data.google_project.current.number}"]
  }

  amount {
    specified_amount {
      currency_code = "USD"
      units         = "50"
    }
  }

  threshold_rules {
    threshold_percent = 0.1 # $5
  }

  threshold_rules {
    threshold_percent = 0.2 # $10
  }

  threshold_rules {
    threshold_percent = 1.0 # $50
  }
}
