# Video Narration Scripts

---

## VIDEO 1: 60-Second Elevator Pitch

> Start on GitHub README

"This is a full end-to-end data engineering pipeline I built on Google Cloud Platform, processing real Ecommerce e-commerce data from Egypt — 2.2 million order records."

> Switch to GCP Console — Cloud Storage

"Raw order data lands in Cloud Storage as JSONL files."

> Switch to Cloud Functions — show logs with "Launched Dataflow job"

"A Cloud Function automatically detects new files and triggers the ETL pipeline."

> Switch to Dataflow — show job graph

"Dataflow, powered by Apache Beam, transforms the data — hashing PII, normalizing currencies, deduplicating records — and loads it into BigQuery."

> Switch to BigQuery — run a quick query, show results

"The data warehouse uses a star schema — one fact table with 2.2 million rows, five dimension tables. Here's a live query showing top product categories."

> Switch to Airflow UI — show DAG with green runs

"Cloud Composer orchestrates the full pipeline daily — data validation, ETL, dimension loading, quality checks, and alerting. All green."

> Switch to Dashboard

"And everything flows into a dashboard for business stakeholders."

> Switch to terminal — terraform state list

"The entire infrastructure — 34 resources — is managed as code with Terraform. Every service account follows least-privilege IAM. CI/CD runs on every push."

> End

"Multi-cloud, production-grade, fully automated."

---

## VIDEO 2: 3-5 Minute Full Walkthrough

### [0:00-0:20] Intro — GitHub README

> Show GitHub repo with badges

"Hey, I'm Hassan. I'm going to walk you through a data engineering pipeline I built on GCP. This processes real e-commerce data from Ecommerce, Egypt's largest online marketplace — about 2.2 million order line items covering January through May 2023."

"The full codebase is here on GitHub — CI/CD passing, 95% test coverage, MIT licensed."

### [0:20-0:50] Architecture — Data Flow

> Show architecture diagram or just narrate over the GCP console

"Here's the flow: raw order data lands in Cloud Storage as JSONL. A Cloud Function listens for new file uploads and automatically kicks off a Dataflow ETL job. Dataflow transforms the data using Apache Beam — hashing PII fields, normalizing Egyptian Pound amounts to USD, standardizing region names, and deduplicating on order-item composite keys. Clean data loads into BigQuery in a star schema. Cloud Composer orchestrates the whole thing on a daily schedule, and Cloud Monitoring alerts on failures."

### [0:50-1:20] Cloud Storage — Raw & Curated

> Navigate to GCS buckets list, then into the raw bucket

"Three buckets — raw landing zone, curated output, and Dataflow temp storage. In the raw bucket you can see the original 1.3 gigabyte JSONL file. After Dataflow processes it, curated data lands in the second bucket."

### [1:20-1:50] Cloud Function — Event-Driven Trigger

> Show function overview, trigger tab, then logs

"This is the Cloud Function — Python 3.11, triggered by GCS object finalize events. When a file drops into the raw bucket's orders prefix, it launches a Dataflow job using a classic template. Here in the logs you can see — 'GCS event received', then 'Launched Dataflow job' with the job ID. Fully event-driven, no polling."

### [1:50-2:30] Dataflow — ETL Pipeline

> Show job list, click into successful job, show graph tab

"Here's the Dataflow console. This job processed our 2.2 million records. The job graph shows the full pipeline — read JSONL, parse, hash PII with SHA-256, normalize monetary values, cast types, standardize strings, add partition fields, then deduplicate using a GroupByKey on order-item composite keys, and finally write to BigQuery."

> Show metrics tab

"In the metrics you can see throughput, worker utilization, and the autoscaling behavior. This ran on e2-medium workers in us-east4."

### [2:30-3:30] BigQuery — Star Schema & Live Queries

> Show datasets in explorer, expand ecommerce_dw

"BigQuery has three datasets — raw with an external table pointing directly at GCS, curated, and the data warehouse. The DW has a star schema: fact_orders partitioned by month and clustered on Region and Category, plus five dimension tables — customers, regions, categories, vouchers, and dates."

> Click fact_orders details tab

"Fact table: 2.2 million rows, partitioned by month on OrderDate, clustered by Region and Cat1 for query performance."

> Run top categories query

"Let me run a query live. Top product categories by net merchandise value — Beauty and Perfumes leads with 569,000 orders, but Phones dominates revenue at over a billion Egyptian Pounds. Query scanned about 100 megabytes, ran in under 2 seconds."

> Run monthly volume query

"Monthly trend — you can see order volume is fairly consistent at 140-165 thousand orders per month, with March spiking in revenue."

### [3:30-4:10] Composer & Airflow — Orchestration

> Show Composer environment, then open Airflow UI

"Cloud Composer 3 running managed Airflow. Here's the environment — running state, healthy."

> Show DAG graph

"The DAG has five tasks in sequence: validate raw data exists in GCS, launch the Dataflow ETL, populate dimension tables with BigQuery MERGE statements, run data quality checks — null checks, range validation, referential integrity — and finally send a Pub/Sub notification."

> Show grid with green runs

"Grid view shows successful runs. Both the scheduled run and my manual trigger completed — about 3 minutes end to end."

### [4:10-4:30] Security & Monitoring

> Show IAM service accounts, then monitoring alerts

"Three dedicated service accounts — one each for Dataflow, Cloud Functions, and Composer — all following least-privilege. There's a monitoring alert for Dataflow job failures that notifies via Pub/Sub, and a billing budget alert at $50 with thresholds at 10%, 20%, and 100%."

### [4:30-5:00] Infrastructure as Code & Wrap-up

> Show terminal: terraform state list, terraform output

"Everything you've seen — 34 GCP resources — is managed with Terraform. Buckets, datasets, IAM bindings, the Cloud Function, Composer environment, monitoring alerts, billing budget — all declarative, all version-controlled."

> Switch to GitHub Actions — green checks

"CI runs on every push — Black formatting, isort, flake8 linting, 35 pytest tests at 95% coverage, and Terraform format validation. All green."

> Show dashboard

"And finally the analytics dashboard — KPIs, monthly trends, category and regional breakdowns, voucher campaign analysis. All powered by BigQuery views."

> End

"That's the full pipeline — event-driven ingestion, managed ETL, star schema warehouse, orchestrated workflows, infrastructure as code, and CI/CD. Thanks for watching."

---

## Recording Tips

- Use Loom (loom.com) — free, easy, records screen + optional webcam
- Resolution: 1920x1080 minimum
- Browser zoom: 90% for wider captures
- GCP Console: Light mode
- Terminal: Dark background, large font (14-16pt)
- Speak at a steady pace — slightly slower than conversation
- Keep cursor movements deliberate, not jumpy
- Pause 1-2 seconds on each important screen before moving on
