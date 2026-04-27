# Upwork Portfolio Project — Copy-Paste Reference

Use this as a reference when manually filling out the Upwork "Add Portfolio Project" form.
Copy-paste each section into the corresponding field.

---

## Project Title
GCP Data Engineering Pipeline — Ecommerce E-Commerce Analytics (2.8M Orders)

## Project Description / Overview
Designed and built a production-grade, end-to-end data engineering pipeline on Google Cloud Platform that processes 2.8 million e-commerce order records from Ecommerce (Egypt's largest online marketplace). The pipeline automates ingestion, transformation, warehousing, and visualization — from raw JSONL files to executive dashboards — with zero manual intervention.

**Business Problem:** Ecommerce Egypt's order data sat in raw JSONL files with no automated processing, inconsistent formatting, unhashed PII, and no analytics layer. Stakeholders had no visibility into regional performance, category trends, or campaign ROI.

**Solution Delivered:**
- Event-driven data ingestion: raw files land in Cloud Storage, automatically triggering the ETL pipeline
- Apache Beam (Dataflow) ETL: PII hashing (SHA-256), currency normalization (EGP→USD), deduplication, type casting
- BigQuery star schema warehouse: 1 fact table (partitioned monthly, clustered by Region), 5 dimension tables, 5 pre-built analytical views
- Cloud Composer (Airflow) orchestration: 5-task DAG running daily — validate, ETL, dimensions, facts, summaries
- Looker Studio dashboard: KPIs, monthly revenue trends, category performance, regional breakdown, voucher campaign analysis
- Full Infrastructure-as-Code with Terraform (34 managed resources)
- CI/CD with GitHub Actions: linting, 95% test coverage, Terraform validation
- IAM security: 3 dedicated least-privilege service accounts

**Key Results:**
- 2,790,274 order records processed across 25 Egyptian governorates and 33 product categories
- Pipeline runs end-to-end in ~3 minutes
- $12M peak monthly NMV identified; Cairo accounts for 50%+ of all orders
- REF voucher campaign identified as top performer (176K uses, $251M revenue)
- Entire infrastructure deployed and torn down within free-tier budget

## Skills / Tags (add all that apply)
- Google Cloud Platform (GCP)
- BigQuery
- Apache Beam
- Google Cloud Dataflow
- Apache Airflow
- Cloud Composer
- Terraform
- ETL Pipeline
- Data Engineering
- Data Warehousing
- Python
- SQL
- Cloud Functions
- Infrastructure as Code
- CI/CD
- Data Modeling
- Looker Studio
- Cloud Storage
- IAM Security
- Pub/Sub

## Tools & Technologies (if separate field)
Google Cloud Platform, BigQuery, Dataflow (Apache Beam), Cloud Composer (Airflow), Cloud Functions, Cloud Storage, Pub/Sub, Cloud Monitoring, IAM, Terraform, Python 3.11, SQL, Looker Studio, GitHub Actions, pytest

## Category
Data Engineering & Data Science > Data Engineering

## Project URL / Link (if field exists)
https://github.com/h-houta/gcp_ecommerce

## My Role
Solo developer — designed architecture, wrote all pipeline code, configured infrastructure, built dashboard, deployed and validated end-to-end.

## Project Date
March 2026

## Media to Upload
When it asks for images/video, upload in this order (the first image becomes the thumbnail):

1. **Video (upload first if possible):** `GCP_Pipeline_60s.mp4` — 60-second narrated walkthrough
2. **Image 1 (thumbnail):** `portfolio_screenshots/02_looker_dashboard.png` — Looker Studio dashboard (most visually striking, best as thumbnail)
3. **Image 2:** `portfolio_screenshots/01_architecture_diagram.png` — Pipeline architecture diagram
4. **Image 3:** `portfolio_screenshots/04_dataflow_pipeline_dag.png` — Dataflow ETL pipeline graph
5. **Image 4:** `portfolio_screenshots/06_bigquery_star_schema.png` — BigQuery star schema
6. **Image 5:** `portfolio_screenshots/07_bigquery_regional_analysis.png` — SQL analytics results
7. **Image 6:** `portfolio_screenshots/09_airflow_dag_pipeline.png` — Airflow DAG orchestration
8. **Image 7:** `portfolio_screenshots/10_cloud_monitoring.png` — Cloud Monitoring alerting
9. **Image 8:** `portfolio_screenshots/03_gcs_data_lake.png` — Cloud Storage data lake
10. **Image 9:** `portfolio_screenshots/05_dataflow_metrics.png` — Pipeline performance metrics
11. **Image 10:** `portfolio_screenshots/08_cloud_function_source.png` — Cloud Function source code

## Client Feedback / Testimonial (if field exists)
Leave blank — this is a personal portfolio project.

## Visibility
Public

---

IMPORTANT NOTES FOR FILLING THE FORM:
- If the form has a rich text editor, use the formatted version with bold headers
- If it only accepts plain text, strip the markdown formatting
- For the description, lead with the business problem, then the solution, then the results — this is the STAR format that Upwork recommends
- The title should be under 70 characters if possible. If it's too long, use: "GCP Data Pipeline — Ecommerce E-Commerce (2.8M Orders)"
- If there's a "completion date" field, use March 2026
- For budget/cost fields, leave blank or mark as "Personal Project"
- Do NOT include any contact information (email, phone) — Upwork prohibits this
```

---

## Alternative Shorter Description (if character limit is tight)

```
Built an end-to-end GCP data pipeline processing 2.8M Ecommerce e-commerce orders. Pipeline: Cloud Storage → Cloud Function trigger → Dataflow (Apache Beam) ETL → BigQuery star schema → Looker Studio dashboard. Orchestrated by Cloud Composer (Airflow), secured with least-privilege IAM, deployed via Terraform IaC, validated with CI/CD (95% test coverage). Key insight: identified $12M peak monthly NMV and top-performing voucher campaigns across 25 Egyptian governorates.
```

## Profile Introduction Video (separate from portfolio)

If you're also setting up the Upwork profile introduction video, link the extended version on YouTube:
- Upload `GCP_Pipeline_Extended.mp4` (3.3 min) to YouTube
- Title: "GCP Data Engineering Pipeline — Full Walkthrough | Hassan Houta"
- Description: "End-to-end data pipeline on Google Cloud Platform processing 2.8M+ e-commerce orders. Technologies: BigQuery, Dataflow, Cloud Composer, Terraform, Looker Studio."
- Tags: GCP, Data Engineering, BigQuery, Dataflow, Apache Beam, Airflow, Terraform, ETL Pipeline
- Set to Unlisted (not Public) — you only need the link for Upwork
- Paste the YouTube URL into Upwork's profile introduction video field
