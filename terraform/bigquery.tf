# ── BigQuery Datasets ────────────────────────────────────────────────────────────
# Three datasets: raw (staging), curated (transformed), dw (star schema)

resource "google_bigquery_dataset" "raw" {
  dataset_id  = var.bq_dataset_raw
  description = "Ecommerce raw/staging data — external tables on GCS"
  location    = var.gcp_region

  delete_contents_on_destroy = true
}

resource "google_bigquery_dataset" "curated" {
  dataset_id  = var.bq_dataset_curated
  description = "Ecommerce curated/transformed data — cleaned and enriched"
  location    = var.gcp_region

  delete_contents_on_destroy = true
}

resource "google_bigquery_dataset" "dw" {
  dataset_id  = var.bq_dataset_dw
  description = "Ecommerce dimensional warehouse — star schema (facts + dimensions)"
  location    = var.gcp_region

  delete_contents_on_destroy = true
}

# ── External Table: raw orders on GCS ────────────────────────────────────────────
# Allows querying raw JSONL directly from GCS without loading

resource "google_bigquery_table" "raw_orders_external" {
  dataset_id          = google_bigquery_dataset.raw.dataset_id
  table_id            = "orders_external"
  deletion_protection = false

  external_data_configuration {
    source_format = "NEWLINE_DELIMITED_JSON"
    autodetect    = false
    source_uris   = ["gs://${google_storage_bucket.raw.name}/orders/eg_orders.json"]

    schema = jsonencode([
      { name = "OrderDate", type = "STRING", mode = "NULLABLE" },
      { name = "Email", type = "STRING", mode = "NULLABLE" },
      { name = "Phone", type = "STRING", mode = "NULLABLE" },
      { name = "Region", type = "STRING", mode = "NULLABLE" },
      { name = "Email_1", type = "STRING", mode = "NULLABLE" },
      { name = "CasID", type = "STRING", mode = "NULLABLE" },
      { name = "CustID", type = "STRING", mode = "NULLABLE" },
      { name = "Phone_1", type = "STRING", mode = "NULLABLE" },
      { name = "OrderID", type = "STRING", mode = "NULLABLE" },
      { name = "OrderNo", type = "STRING", mode = "NULLABLE" },
      { name = "GrossItems", type = "STRING", mode = "NULLABLE" },
      { name = "ValidItems", type = "STRING", mode = "NULLABLE" },
      { name = "NetItems", type = "FLOAT", mode = "NULLABLE" },
      { name = "GMV", type = "FLOAT", mode = "NULLABLE" },
      { name = "VMV", type = "FLOAT", mode = "NULLABLE" },
      { name = "NMV", type = "FLOAT", mode = "NULLABLE" },
      { name = "Shipping", type = "FLOAT", mode = "NULLABLE" },
      { name = "GVV", type = "FLOAT", mode = "NULLABLE" },
      { name = "VVV", type = "FLOAT", mode = "NULLABLE" },
      { name = "NVV", type = "FLOAT", mode = "NULLABLE" },
      { name = "V_Name", type = "STRING", mode = "NULLABLE" },
      { name = "V_Code", type = "STRING", mode = "NULLABLE" },
      { name = "V_Use", type = "STRING", mode = "NULLABLE" },
      { name = "V_Prefix", type = "STRING", mode = "NULLABLE" },
      { name = "Item_ID", type = "STRING", mode = "NULLABLE" },
      { name = "Cat1", type = "STRING", mode = "NULLABLE" },
      { name = "Cat2", type = "STRING", mode = "NULLABLE" },
      { name = "SKU", type = "STRING", mode = "NULLABLE" },
    ])
  }
}
