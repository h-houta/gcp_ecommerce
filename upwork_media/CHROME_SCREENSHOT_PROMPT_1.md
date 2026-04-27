# Screenshot Prompt — Part 1 of 2: Storage, Dataflow, BigQuery, Cloud Functions

---

``````Capture screenshots of my GCP project. Navigate to each URL, wait for the page to load, and take a screenshot. Project: `ecommerce-pipeline-XXXXXX`. Use light mode. If a page has a region filter, try `europe-west1` first, then `us-east4` for Dataflow.

## Cloud Storage

1. Navigate to: https://console.cloud.google.com/storage/browser?project=ecommerce-pipeline-XXXXXX
   Screenshot: `01_gcs_buckets_list.png` — Should show 3 ecommerce-* buckets

2. Navigate to: https://console.cloud.google.com/storage/browser/ecommerce-data-lake-raw-XXXXXXXXXXXX/orders
   Screenshot: `02_gcs_raw_objects.png`

3. Navigate to: https://console.cloud.google.com/storage/browser/ecommerce-data-lake-curated-XXXXXXXXXXXX
   Screenshot: `03_gcs_curated_bucket.png`

4. Navigate to: https://console.cloud.google.com/storage/browser/ecommerce-data-lake-raw-XXXXXXXXXXXX;tab=lifecycle
   Screenshot: `04_gcs_lifecycle_rules.png`

## Dataflow

5. Navigate to: https://console.cloud.google.com/dataflow/jobs?project=ecommerce-pipeline-XXXXXX
   If no jobs visible, switch region dropdown to "us-east4".
   Screenshot: `05_dataflow_jobs_list.png`

6. Click the most recent completed `ecommerce-etl-orders` job, click "Job Graph" tab.
   Screenshot: `06_dataflow_job_graph.png`

7. Click "Metrics" tab on same job.
   Screenshot: `07_dataflow_job_metrics.png`

8. Click "Logs" tab.
   Screenshot: `08_dataflow_job_logs.png`

## BigQuery

9. Navigate to: https://console.cloud.google.com/bigquery?project=ecommerce-pipeline-XXXXXX
   Expand `ecommerce-pipeline-XXXXXX` in Explorer to show all 3 datasets.
   Screenshot: `09_bq_datasets.png`

10. Expand `ecommerce_dw`, click `fact_orders`, click "Schema" tab.
    Screenshot: `10_bq_fact_orders_schema.png`

11. On same table, click "Details" tab.
    Screenshot: `11_bq_fact_orders_details.png`

12. Expand `ecommerce_dw` fully to show all tables and views.
    Screenshot: `12_bq_star_schema_tables.png`

13. Click "Compose a new query", run this, screenshot query + results:
    SELECT Cat1 AS category, COUNT(DISTINCT OrderID) AS order_count, ROUND(SUM(NMV), 2) AS total_nmv, ROUND(SUM(nmv_usd), 2) AS total_nmv_usd FROM `ecommerce-pipeline-XXXXXX.ecommerce_dw.fact_orders` WHERE Cat1 IS NOT NULL GROUP BY Cat1 ORDER BY total_nmv_usd DESC LIMIT 10;
    Screenshot: `13_bq_top_categories_query.png`

14. Clear and run:
    SELECT FORMAT_DATE('%Y-%m', OrderDate) AS month, COUNT(DISTINCT OrderID) AS order_count, ROUND(SUM(NMV), 2) AS total_nmv, COUNT(DISTINCT CustID) AS unique_customers FROM `ecommerce-pipeline-XXXXXX.ecommerce_dw.fact_orders` GROUP BY month ORDER BY month;
    Screenshot: `14_bq_monthly_volume_query.png`

15. Clear and run:
    SELECT Region, COUNT(DISTINCT OrderID) AS order_count, COUNT(DISTINCT CustID) AS unique_customers, ROUND(SUM(NMV), 2) AS total_nmv FROM `ecommerce-pipeline-XXXXXX.ecommerce_dw.fact_orders` GROUP BY Region ORDER BY order_count DESC;
    Screenshot: `15_bq_region_breakdown_query.png`

16. Clear and run:
    SELECT V_Prefix AS campaign, COUNT(*) AS usage_count, ROUND(SUM(GVV), 2) AS total_voucher_value FROM `ecommerce-pipeline-XXXXXX.ecommerce_dw.fact_orders` WHERE V_Prefix != 'N/A' GROUP BY V_Prefix ORDER BY usage_count DESC LIMIT 20;
    Screenshot: `16_bq_voucher_analysis_query.png`

17. After any query, click "Execution details" tab below results.
    Screenshot: `17_bq_query_execution_details.png`

18. In Explorer, click `ecommerce_raw` > `orders_external` > "Preview" tab.
    Screenshot: `18_bq_external_table_preview.png`

## Cloud Functions

19. Navigate to: https://console.cloud.google.com/functions/details/europe-west1/ecommerce-gcs-etl-trigger?project=ecommerce-pipeline-XXXXXX
    Screenshot: `19_cf_function_overview.png`

20. Click "Trigger" tab.
    Screenshot: `20_cf_trigger_config.png`

21. Click "Source" tab.
    Screenshot: `21_cf_source_code.png`

22. Click "Logs" tab. Look for "Launched Dataflow job".
    Screenshot: `22_cf_logs_success.png`

23. Click "Variables & Secrets" section.
    Screenshot: `23_cf_env_variables.png`
``````