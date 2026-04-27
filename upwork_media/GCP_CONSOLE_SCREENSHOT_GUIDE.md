# GCP Console Screenshot Guide — Ecommerce Pipeline Portfolio

Project: `ecommerce-pipeline-XXXXXX` | Region: `europe-west1`

Open each link, take a full-page screenshot, save to `upwork_media/`.
Use **light mode** and **browser zoom 90%** for wider captures.

---

## Cloud Storage

1. **gcs_buckets_list.png** — Storage > Buckets (shows all 3 ecommerce-* buckets)
   https://console.cloud.google.com/storage/browser?project=ecommerce-pipeline-XXXXXX

2. **gcs_raw_objects.png** — Click `ecommerce-data-lake-raw` > `orders/` folder
   https://console.cloud.google.com/storage/browser/ecommerce-data-lake-raw-XXXXXXXXXXXX/orders

3. **gcs_curated_objects.png** — Click `ecommerce-data-lake-curated`
   https://console.cloud.google.com/storage/browser/ecommerce-data-lake-curated-XXXXXXXXXXXX

4. **gcs_lifecycle_rules.png** — Raw bucket > Lifecycle tab
   https://console.cloud.google.com/storage/browser/ecommerce-data-lake-raw-XXXXXXXXXXXX;tab=lifecycle

## Dataflow

5. **dataflow_jobs_list.png** — Dataflow > Jobs (show the completed `ecommerce-etl-orders` job)
   https://console.cloud.google.com/dataflow/jobs?project=ecommerce-pipeline-XXXXXX
   > NOTE: Jobs ran in us-east4. Switch region filter to "us-east4" if needed.

6. **dataflow_job_graph.png** — Click the successful job > Job Graph tab (pipeline DAG)

7. **dataflow_job_metrics.png** — Click job > Metrics tab (throughput, workers)

8. **dataflow_job_logs.png** — Click job > Logs tab (records processed)

## BigQuery

9. **bq_datasets.png** — BigQuery Explorer panel (ecommerce_raw, ecommerce_curated, ecommerce_dw)
   https://console.cloud.google.com/bigquery?project=ecommerce-pipeline-XXXXXX

10. **bq_fact_orders_schema.png** — Click `ecommerce_dw.fact_orders` > Schema tab

11. **bq_fact_orders_details.png** — Click `ecommerce_dw.fact_orders` > Details tab (partitioning, clustering, 2.19M rows)

12. **bq_star_schema_tables.png** — Expand `ecommerce_dw` showing all tables: fact_orders + 5 dims + 5 views

13. **bq_top_categories_query.png** — New Query > paste & run:
    ```sql
    SELECT Cat1 AS category, COUNT(DISTINCT OrderID) AS order_count,
           ROUND(SUM(NMV), 2) AS total_nmv, ROUND(SUM(nmv_usd), 2) AS total_nmv_usd
    FROM `ecommerce_dw.fact_orders` WHERE Cat1 IS NOT NULL
    GROUP BY Cat1 ORDER BY total_nmv_usd DESC LIMIT 10;
    ```

14. **bq_monthly_volume_query.png** — Run:
    ```sql
    SELECT FORMAT_DATE('%Y-%m', OrderDate) AS month,
           COUNT(DISTINCT OrderID) AS order_count, ROUND(SUM(NMV), 2) AS total_nmv
    FROM `ecommerce_dw.fact_orders` GROUP BY month ORDER BY month;
    ```

15. **bq_region_breakdown_query.png** — Run:
    ```sql
    SELECT Region, COUNT(DISTINCT OrderID) AS order_count,
           COUNT(DISTINCT CustID) AS unique_customers, ROUND(SUM(NMV), 2) AS total_nmv
    FROM `ecommerce_dw.fact_orders` GROUP BY Region ORDER BY order_count DESC;
    ```

16. **bq_voucher_analysis_query.png** — Run:
    ```sql
    SELECT V_Prefix AS campaign, COUNT(*) AS usage_count,
           ROUND(SUM(GVV), 2) AS total_voucher_value
    FROM `ecommerce_dw.fact_orders` WHERE V_Prefix != 'N/A'
    GROUP BY V_Prefix ORDER BY usage_count DESC LIMIT 20;
    ```

17. **bq_query_execution_details.png** — After any query > Execution details tab (bytes processed, slots)

18. **bq_external_table.png** — Click `ecommerce_raw.orders_external` > Preview tab

## Cloud Functions

19. **cf_function_overview.png** — Cloud Functions > `ecommerce-gcs-etl-trigger`
    https://console.cloud.google.com/functions/details/europe-west1/ecommerce-gcs-etl-trigger?project=ecommerce-pipeline-XXXXXX

20. **cf_trigger_config.png** — Click Trigger tab (GCS object.finalize event)

21. **cf_source_code.png** — Click Source tab (main.py visible)

22. **cf_logs_success.png** — Click Logs tab > filter for "Launched Dataflow job" (shows successful trigger)

23. **cf_env_variables.png** — Click Variables & Secrets tab (environment variables)

## Cloud Composer

24. **composer_environment.png** — Composer > Environments > `ecommerce-composer` (RUNNING)
    https://console.cloud.google.com/composer/environments?project=ecommerce-pipeline-XXXXXX

25. **airflow_dag_list.png** — Click "Open Airflow UI" > DAGs page (shows `ecommerce_gcp_pipeline`)
    Airflow URL: https://a3343c28945e43caa877701b42e6364b-dot-europe-west1.composer.googleusercontent.com

26. **airflow_dag_graph.png** — Click `ecommerce_gcp_pipeline` > Graph tab (5-step pipeline)

27. **airflow_dag_grid.png** — Grid tab with green successful runs

28. **airflow_gantt.png** — Gantt tab showing task timing

29. **airflow_task_log.png** — Click `check_gcs_raw` task (green) > Log tab

## IAM & Security

30. **iam_service_accounts.png** — 3 ecommerce-* service accounts
    https://console.cloud.google.com/iam-admin/serviceaccounts?project=ecommerce-pipeline-XXXXXX

31. **iam_roles_overview.png** — IAM page > filter "ecommerce" (role bindings)
    https://console.cloud.google.com/iam-admin/iam?project=ecommerce-pipeline-XXXXXX

## Monitoring & Pub/Sub

32. **monitoring_alerts.png** — Monitoring > Alerting > Policies
    https://console.cloud.google.com/monitoring/alerting?project=ecommerce-pipeline-XXXXXX

33. **monitoring_budget.png** — Billing > Budgets & alerts
    https://console.cloud.google.com/billing/budgets?project=ecommerce-pipeline-XXXXXX

34. **pubsub_topic.png** — Pub/Sub > Topics > `ecommerce-pipeline-alerts`
    https://console.cloud.google.com/cloudpubsub/topic/list?project=ecommerce-pipeline-XXXXXX

## Looker Studio

35. **looker_dashboard_full.png** — Full dashboard view (scroll capture)

36. **looker_monthly_chart.png** — Monthly volume trend chart

37. **looker_regional_breakdown.png** — Regional bar chart

38. **looker_data_source.png** — Edit mode > Data source config (BigQuery connection)

## Terraform (terminal captures)

39. **terraform_output.png** — Terminal: `cd terraform && terraform output`

40. **terraform_state_list.png** — Terminal: `terraform state list`

41. **terraform_plan.png** — Terminal: `terraform plan` (shows resource count)

## Terminal & IDE

42. **pytest_output.png** — Terminal: `make test` (35 passed, 95% coverage)

43. **gcloud_auth.png** — Terminal: `gcloud auth list && gcloud config list`

44. **ide_file_tree.png** — IDE: full project tree expanded

45. **github_readme.png** — Browser: https://github.com/h-houta/gcp_ecommerce (README with badges)

46. **github_ci_green.png** — Browser: https://github.com/h-houta/gcp_ecommerce/actions (all checks green)

---

**Capture order:** Start with GCP Console (items 1-34), then terminal (39-43), then IDE/GitHub (44-46). Looker Studio (35-38) after dashboard is built.

**Post-capture:**
- Annotate 5-10 key screenshots with arrows/callouts
- Create before/after composites for strongest visuals
- Record 60s Loom elevator pitch + 3-5 min full walkthrough
