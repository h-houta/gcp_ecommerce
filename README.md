![CI](https://github.com/h-houta/gcp_ecommerce/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.11+-blue)
![Coverage](https://img.shields.io/badge/coverage-95%25-brightgreen)
![Terraform](https://img.shields.io/badge/terraform-1.7+-purple)
![License](https://img.shields.io/badge/license-MIT-green)

# Ecommerce GCP Data Engineering Pipeline

> **Designed for enterprise-scale e-commerce order processing. Demonstrated with anonymized Ecommerce Egypt dataset.**

An end-to-end GCP data engineering pipeline for Ecommerce, Africa's leading e-commerce platform. Ingests raw order data (2.2M rows), transforms it through a multi-stage ETL, loads it into a dimensional warehouse (BigQuery star schema), applies data quality checks, and serves a BI dashboard — all orchestrated by Cloud Composer and provisioned with Terraform.

---

## Architecture

```
Raw JSONL (local)
     |
     v
+---------------------------------------------------------------------+
|  GCS Raw Landing (ecommerce-data-lake-raw)                              |
|  orders/*.json                                                       |
+----------------------------+----------------------------------------+
                             |  GCS object finalize event
                             v
                      +-------------+
                      | Cloud       |  GCS Trigger -> start Dataflow
                      | Function    |
                      +------+------+
                             |
                             v
          +--------------------------------------+
          |      Dataflow ETL (Apache Beam)       |
          |  PII masking (SHA-256)                |
          |  Currency normalization (EGP -> USD)  |
          |  String standardization               |
          |  Type casting + deduplication          |
          |  Star schema extraction               |
          +------------------+-------------------+
                             |
                             v
+---------------------------------------------------------------------+
|  GCS Curated (ecommerce-data-lake-curated) — Parquet                    |
|  orders/year=*/month=*/                                              |
+-----------+-----------------------------------------------+---------+
            |                                               |
            v                                               v
  +-------------------+                          +--------------------+
  | BigQuery          |                          | Data Catalog       |
  | Star Schema       |                          | Schema Registry    |
  | (ecommerce_dw)        |                          +--------------------+
  | fact_orders       |
  | dim_customers     |
  | dim_categories    |
  | dim_vouchers      |
  | dim_dates         |
  | dim_regions       |
  +--------+----------+
           |
           v
  +-------------------+
  | Looker Studio     |
  | BI Dashboard      |
  +-------------------+

Orchestration: Cloud Composer (Managed Airflow) — ecommerce_gcp_pipeline DAG
Infrastructure: Terraform (all resources labeled project: ecommerce-gcp-pipeline)
Security: IAM service accounts (least-privilege)
Monitoring: Cloud Monitoring alerts + Pub/Sub notifications
```

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Storage | Google Cloud Storage (raw + curated), Nearline (archive) |
| Schema Discovery | Google Data Catalog |
| ETL | Google Dataflow (Apache Beam, Python) |
| Event Trigger | Google Cloud Functions (2nd gen, Python 3.11) |
| Data Warehouse | Google BigQuery (star schema) |
| Data Quality | BigQuery SQL checks + custom DQ rules |
| Orchestration | Cloud Composer 2 (Managed Airflow 2.9) |
| BI Dashboard | Looker Studio |
| Infrastructure | Terraform 1.7+ |
| Security | GCP IAM (3 service accounts) |
| Alerting | Cloud Monitoring + Pub/Sub |

---

## Repository Structure

```
ecommerce-gcp-pipeline/
├── terraform/              # All GCP infrastructure as code
│   ├── main.tf             # Provider + backend config
│   ├── gcs.tf              # GCS buckets + lifecycle policies
│   ├── bigquery.tf         # Datasets + external tables
│   ├── cloud_function.tf   # GCS trigger function
│   ├── composer.tf         # Cloud Composer environment
│   ├── iam.tf              # Service accounts + IAM bindings
│   ├── monitoring.tf       # Alerts + Pub/Sub + budget
│   ├── variables.tf        # Input variables
│   └── outputs.tf          # Terraform outputs
│
├── dataflow/etl/           # Dataflow (Apache Beam) ETL jobs
│   ├── transform_orders.py      # Main fact table ETL
│   ├── transform_customers.py   # dim_customers extraction
│   ├── transform_categories.py  # dim_categories extraction
│   └── transform_vouchers.py    # dim_vouchers extraction
│
├── cloud_functions/        # Cloud Function source
│   └── gcs_trigger/
│       ├── main.py         # GCS → Dataflow trigger handler
│       └── requirements.txt
│
├── composer/dags/          # Cloud Composer DAG
│   └── ecommerce_gcp_pipeline.py  # End-to-end orchestration DAG
│
├── bigquery/
│   ├── ddl/                # Star schema DDL
│   │   ├── create_dimensions.sql
│   │   └── create_facts.sql
│   └── queries/            # Analytics queries
│       ├── top_categories.sql
│       ├── monthly_volume.sql
│       ├── region_breakdown.sql
│       └── voucher_analysis.sql
│
├── data_quality/           # DQ rule definitions
│   └── bq_dq_rules.json
│
├── data/                   # Raw dataset (anonymized)
│   └── bq-results-.../     # 2.2M Ecommerce Egypt orders (Jan-May 2023)
│
├── scripts/
│   ├── deploy.sh           # Full deployment script
│   ├── teardown.sh         # Resource destruction
│   ├── upload_to_gcs.sh    # Upload raw data to GCS
│   ├── anonymize_data.py   # PII anonymization
│   └── generate_architecture_diagram.py
│
├── tests/
│   ├── test_transforms.py  # 15 unit tests for ETL transforms
│   └── test_dq_rules.py    # 11 unit tests for DQ rule logic
│
├── upwork_media/           # Portfolio evidence & screenshots
├── pyproject.toml          # Python project config
├── Makefile                # Developer workflow targets
└── .gitignore
```

---

## Dataset

**Ecommerce Egypt Orders (Jan–May 2023)** — 2,193,279 order line items

| Field | Description |
|-------|------------|
| OrderDate | Order date (2023-01-01 to 2023-05-31) |
| Email/Phone | Customer PII (SHA-256 hashed) |
| Region | Egyptian governorate (25 distinct) |
| CustID | Customer identifier |
| OrderID/OrderNo | Order identifiers |
| GrossItems/ValidItems/NetItems | Item counts |
| GMV/VMV/NMV | Monetary values (gross/valid/net) |
| Shipping | Shipping cost |
| GVV/VVV/NVV | Voucher values |
| V_Name/V_Code/V_Use/V_Prefix | Voucher details |
| Cat1/Cat2 | Product category hierarchy (34 categories) |
| SKU/Item_ID | Product identifiers |

---

## Star Schema (BigQuery)

```
                    +---------------+
                    | dim_dates     |
                    | date_key (PK) |
                    +-------+-------+
                            |
+---------------+   +-------+-------+   +----------------+
| dim_customers |   | fact_orders   |   | dim_categories |
| CustID (PK)   +---+ OrderID       +---+ Cat1, Cat2     |
| email_hash    |   | CustID (FK)   |   +----------------+
| phone_hash    |   | date_key (FK) |
| Region        |   | Region        |   +----------------+
+---------------+   | GMV, NMV      |   | dim_vouchers   |
                    | gmv_usd       +---+ V_Code (PK)    |
+---------------+   | Shipping      |   | V_Name         |
| dim_regions   |   | Cat1, Cat2    |   | V_Prefix       |
| Region (PK)   +---+ V_Code        |   +----------------+
| country       |   | SKU, Item_ID  |
+---------------+   +---------------+
```

Partitioned by `DATE_TRUNC(OrderDate, MONTH)`, clustered by `Region, Cat1`.

---

## ETL Transformations

| Step | Description |
|------|------------|
| PII Masking | Email + phone → SHA-256 hash, raw fields dropped |
| Currency Normalization | GMV/NMV → USD conversion (EGP rate) |
| Type Casting | Item counts string → integer, monetary → float |
| String Standardization | Region → title-case, categories/vouchers → trimmed |
| Date Enrichment | OrderDate → year, month, date_key (YYYYMMDD) |
| Deduplication | Composite key (OrderID + Item_ID) |
| Star Schema Split | 1 flat table → 4 dimensions + 1 fact |

---

## Quick Start

```bash
# 1. Clone and enter project
cd ecommerce-gcp-pipeline

# 2. Set GCP project
gcloud config set project YOUR_PROJECT_ID

# 3. Anonymize PII (if using raw data)
make anonymize

# 4. Deploy infrastructure + upload data
make deploy

# 5. Trigger pipeline (via Composer Airflow UI)
# Navigate to Cloud Composer → Airflow UI → trigger ecommerce_gcp_pipeline

# 6. Run tests
make test

# 7. Teardown (when done)
make teardown
```

---

## Tests

35 tests covering ETL transform functions, pipeline integration, and data quality rules:

```
tests/test_transforms.py   — 24 tests (PII hashing, amounts, types, strings, dates, dedup, pipeline runs)
tests/test_dq_rules.py     — 11 tests (nulls, ranges, PII leaks, duplicates, config validation)
```

Run: `make test`

---

## Cost Optimization

- **Cloud Composer**: Smallest environment (SMALL, 0.5 CPU workers)
- **Dataflow**: Auto-scaling, pay per job
- **BigQuery**: On-demand pricing, partitioned + clustered tables
- **GCS**: Nearline transition after 90 days, deletion after 365
- **Budget Alerts**: $5, $10, $50 thresholds via Cloud Monitoring
