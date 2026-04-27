# Looker Studio Dashboard — Setup Guide

## Step 1: Create Report

1. Go to https://lookerstudio.google.com
2. Click **Blank Report**
3. Name it: **Ecommerce E-Commerce Pipeline — GCP Data Engineering**

## Step 2: Add Data Sources

Click **Add data** > **BigQuery** > **ecommerce-pipeline-XXXXXX** > **ecommerce_dw** for each:

| Data Source | View/Table | Use For |
|---|---|---|
| KPI Summary | `v_kpi_summary` | Scorecards at top |
| Monthly Trend | `v_monthly_trend` | Time series chart |
| Top Categories | `v_top_categories` | Bar chart |
| Region Breakdown | `v_region_breakdown` | Bar chart / table |
| Voucher Analysis | `v_voucher_analysis` | Table |

## Step 3: Build Dashboard Layout

### Row 1 — Title & KPI Scorecards
- Title text: **Ecommerce Egypt E-Commerce Analytics** (subtitle: Jan-May 2023 | 2.19M orders)
- 5 scorecards from `v_kpi_summary`:
  - Total Orders: `total_orders`
  - Total Customers: `total_customers`
  - Total NMV (USD): `total_nmv_usd`
  - Avg Order Value: `avg_order_value`
  - Regions: `total_regions`

### Row 2 — Monthly Trend
- **Time Series chart** from `v_monthly_trend`
  - Dimension: `month`
  - Metrics: `order_count`, `total_nmv_usd`
  - Style: Line + bar combo (orders = bars, NMV = line)

### Row 3 — Categories & Regions side by side

**Left: Top Categories (Bar Chart)**
- Data source: `v_top_categories`
- Dimension: `category`
- Metric: `total_nmv_usd`
- Sort: `total_nmv_usd` descending
- Show top 10

**Right: Regional Breakdown (Bar Chart)**
- Data source: `v_region_breakdown`
- Dimension: `Region`
- Metric: `order_count`
- Sort: `order_count` descending

### Row 4 — Voucher Analysis Table
- **Table** from `v_voucher_analysis`
- Columns: `voucher_campaign`, `voucher_type`, `usage_count`, `orders_with_voucher`, `total_voucher_value`
- Sort: `usage_count` descending
- Show top 15

### Row 5 — Footer
- Text: "Data pipeline: GCS -> Dataflow (Apache Beam) -> BigQuery | Orchestrated by Cloud Composer (Airflow)"
- Text: "Infrastructure managed with Terraform | Built by Hassan Houta"

## Step 4: Styling

- Theme: **Simple Dark** or **Constellation** (looks professional)
- Colors: Use Ecommerce orange (#F68B1E) as accent color
- Font: Roboto
- Background: White or very light gray (#F8F9FA)

## Step 5: Screenshots

After building, capture:
- `looker_dashboard_full.png` — Full page view
- `looker_monthly_chart.png` — Zoom on monthly trend
- `looker_regional_breakdown.png` — Zoom on regional chart
- `looker_data_source.png` — Edit mode > Resources > Manage added data sources
