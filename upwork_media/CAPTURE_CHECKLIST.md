# Upwork Portfolio — Media Capture Checklist (GCP Ecommerce)

Capture at 2x/Retina resolution (min 2000px wide). Upwork displays at 1000x750 (4:3).
Use light mode for GCP Console. Redact project IDs, emails, PII.
File naming: `NN_description.png` (e.g., `04_gcs_bucket_list.png`).

---

## TIER 1 — Must-Have (capture first)

### Architecture & Overview
- [ ] 01. Architecture diagram (already at `00_architecture_diagram.png`, revisit for polish)
- [ ] 02. GCP Console — Resource Manager project overview (project name, ID, APIs enabled)
- [ ] 03. Data lineage diagram: raw JSONL -> Dataflow ETL stages -> BigQuery star schema

### Cloud Storage (Data Lake)
- [ ] 04. GCS Console — all 3 ecommerce-* buckets listed (raw, curated, dataflow-temp)
- [ ] 05. GCS Raw bucket — `orders/` folder with JSONL files
- [ ] 06. GCS Raw bucket — one file detail (storage class, size, metadata)
- [ ] 07. GCS Curated bucket — Parquet output with `orders/year=YYYY/month=MM/` partitions
- [ ] 08. GCS Bucket Details — Lifecycle rules (Nearline 90d, delete 365d)
- [ ] 09. GCS Bucket Details — Uniform bucket-level access enabled
- [ ] 10. GCS Bucket Permissions — no public access
- [ ] 11. GCS Bucket — Object notifications (Cloud Function trigger)

### Dataflow (ETL)
- [ ] 12. Dataflow Console — Jobs list showing completed ETL jobs
- [ ] 13. Dataflow — `ecommerce-etl-orders` job detail (status: Succeeded)
- [ ] 14. Dataflow — job graph (pipeline DAG visualization)
- [ ] 15. Dataflow — job metrics (elements processed, wall time, worker count)
- [ ] 16. Dataflow — autoscaling graph (workers over time)
- [ ] 17. Dataflow — job logs showing records processed

### BigQuery (Warehouse)
- [ ] 18. BigQuery Console — `ecommerce_dw` dataset with all tables listed (fact_orders, dim_*)
- [ ] 19. BigQuery — `fact_orders` table schema detail
- [ ] 20. BigQuery — `fact_orders` table details (partitioning, clustering, row count)
- [ ] 21. BigQuery — `top_categories.sql` query running with results
- [ ] 22. BigQuery — `monthly_volume.sql` query running with results
- [ ] 23. BigQuery — `region_breakdown.sql` query running with results
- [ ] 24. BigQuery — `voucher_analysis.sql` query running with results
- [ ] 25. BigQuery — Query execution details (bytes processed, slot time, cache hit)
- [ ] 26. BigQuery — `ecommerce_raw` dataset with external table on GCS
- [ ] 27. BigQuery — External table query showing raw data preview

### Cloud Functions (Trigger)
- [ ] 28. Cloud Functions Console — `ecommerce-gcs-etl-trigger` overview (runtime, memory, region)
- [ ] 29. Cloud Functions — Trigger tab showing GCS event source (object.finalize)
- [ ] 30. Cloud Functions — Source code tab (main.py visible)
- [ ] 31. Cloud Functions — Logs showing successful trigger execution
- [ ] 32. Cloud Functions — Metrics (invocations, execution time, errors)
- [ ] 33. Cloud Functions — Environment variables (GCP_PROJECT, buckets, etc.)

### Cloud Composer (Orchestration)
- [ ] 34. Composer Console — `ecommerce-composer` environment overview
- [ ] 35. Airflow UI — DAG list showing `ecommerce_gcp_pipeline` with schedule
- [ ] 36. Airflow UI — DAG graph view showing full task flow with dependencies
- [ ] 37. Airflow UI — Grid view with successful runs (green)
- [ ] 38. Airflow UI — Task details for a successful run
- [ ] 39. Airflow UI — Gantt chart showing task parallelism
- [ ] 40. Airflow UI — Task log output (successful completion)

### IAM & Security
- [ ] 41. IAM Console — 3 service accounts listed (dataflow, cloud-function, composer)
- [ ] 42. IAM — Dataflow service account permissions (least-privilege roles)
- [ ] 43. IAM — Cloud Function service account permissions
- [ ] 44. IAM — Composer service account permissions

### Cloud Monitoring & Alerting
- [ ] 45. Monitoring Console — Alert policies list (budget, pipeline failure)
- [ ] 46. Monitoring — Budget alert detail ($5/$10/$50 thresholds)
- [ ] 47. Monitoring — Pipeline failure alert detail
- [ ] 48. Pub/Sub Console — `ecommerce-pipeline-alerts` topic
- [ ] 49. Pub/Sub — Subscription detail (email notification)

---

## TIER 2 — High Value

### Data Catalog (Schema Discovery)
- [ ] 50. Data Catalog — Search results showing Ecommerce BigQuery tables
- [ ] 51. Data Catalog — `fact_orders` entry with schema + column descriptions
- [ ] 52. Data Catalog — Tags/labels on tables

### Looker Studio (BI Dashboard)
- [ ] 53. Looker Studio — Full dashboard overview (KPI metrics at top)
- [ ] 54. Looker Studio — Monthly order volume chart
- [ ] 55. Looker Studio — Regional breakdown (map or bar chart)
- [ ] 56. Looker Studio — Top categories chart
- [ ] 57. Looker Studio — Voucher analysis section
- [ ] 58. Looker Studio — Data source configuration (BigQuery connection)
- [ ] 59. Looker Studio — Filters in action (date range, region)

### Terraform (IaC)
- [ ] 60. Terminal — `terraform plan` output (resource count)
- [ ] 61. Terminal — `terraform apply` output (Apply complete! Resources: N added)
- [ ] 62. Terminal — `terraform output` (redact sensitive values)
- [ ] 63. Terminal — `terraform state list` (all managed resources)
- [ ] 64. IDE — Terraform file tree (9 .tf files)
- [ ] 65. IDE — `gcs.tf` showing lifecycle/versioning config
- [ ] 66. IDE — `iam.tf` showing least-privilege service accounts
- [ ] 67. IDE — `monitoring.tf` showing alert policies

### Code Quality
- [ ] 68. IDE — Full project file tree (expanded)
- [ ] 69. IDE — `transform_orders.py` showing PII hashing + currency normalization
- [ ] 70. IDE — Cloud Function `main.py` handler
- [ ] 71. IDE — BigQuery DDL (star schema)
- [ ] 72. IDE — `bq_dq_rules.json` (data quality rules)
- [ ] 73. IDE — `ecommerce_gcp_pipeline.py` DAG definition
- [ ] 74. GitHub — CI badge showing green (all checks passing)

### Terminal Output
- [ ] 75. Terminal — `gcloud auth list` (authenticated account)
- [ ] 76. Terminal — `gcloud config list` (active project)
- [ ] 77. Terminal — `make test` pytest output (35 passed, 95% coverage)
- [ ] 78. Terminal — `make lint` (all checks passing)
- [ ] 79. Terminal — data upload script output (files uploaded to GCS)

---

## TIER 3 — Completeness & Polish

### GCP Billing & Cost
- [ ] 80. Billing Console — Cost breakdown by service (GCS, Dataflow, BigQuery, Composer, Cloud Functions)
- [ ] 81. Billing — Daily cost trend
- [ ] 82. Billing — Total project cost (target: under $30 with teardown same day)
- [ ] 83. Billing — Budget alerts configured

### Video & Interactive
- [ ] 84. Loom video (3-5 min) — Full pipeline walkthrough: architecture -> Terraform -> GCS upload -> Cloud Function fires -> Dataflow runs -> BigQuery results -> Looker Studio dashboard
- [ ] 85. Loom video (60s) — Elevator pitch: architecture + dashboard result
- [ ] 86. GIF (15s) — Pipeline trigger in action: upload to GCS -> Cloud Function fires -> Dataflow starts

### Designed Graphics
- [ ] 87. Before/after comparison: Raw JSONL -> Curated Parquet (file sizes, schema)
- [ ] 88. Performance metrics summary: query times, bytes processed, ETL duration
- [ ] 89. Data quality scorecard: all DQ rules passed
- [ ] 90. Cost summary card: total cost, cost per run, savings measures
- [ ] 91. Star schema diagram (fact_orders + 5 dimensions) — polished version

### GitHub
- [ ] 92. GitHub — Rendered README.md with architecture diagram + badges
- [ ] 93. GitHub — Repo root file listing
- [ ] 94. GitHub — Commit history (clean messages)
- [ ] 95. GitHub — CI Actions tab with green workflow runs
- [ ] 96. GitHub — Pull request showing code review (if applicable)

---

## Capture Tips
1. **Resolution**: 2x/Retina, min 2000px wide (Upwork displays at 1000x750, 4:3 ratio)
2. **Browser**: light mode for all GCP Console screenshots
3. **Redact**: project IDs, emails, billing info in every screenshot
4. **Annotate**: add callout boxes/arrows on key screenshots (e.g., "Partitioned by month", "PII hashed")
5. **NDA compliance**: verify no real company names or personal info visible
6. **Thumbnails**: for Upwork portfolio items, put the result/outcome image first
7. **Case study format**: each portfolio item = Situation + Complication + Action + Result + Artifact
