# Looker Studio Dashboard Setup

Looker Studio connects directly to BigQuery — no local setup needed.

## Steps

1. **Open Looker Studio**: Go to [lookerstudio.google.com](https://lookerstudio.google.com)

2. **Create Report**: Click "Create" → "Report"

3. **Add Data Source**:
   - Select "BigQuery" connector
   - Choose project → `ecommerce_dw` dataset → `fact_orders` table
   - Click "Add"

4. **Recommended Charts**:

   | Chart | Source | Dimensions | Metrics |
   |-------|--------|------------|---------|
   | Scorecard | fact_orders | — | COUNT(DISTINCT OrderID), SUM(nmv_usd) |
   | Time series | fact_orders | OrderDate | COUNT(DISTINCT OrderID) |
   | Bar chart | fact_orders | Region | SUM(nmv_usd) |
   | Pie chart | fact_orders | Cat1 | COUNT(*) |
   | Table | fact_orders | V_Prefix | COUNT(*), SUM(GVV) |
   | Geo map | fact_orders | Region | COUNT(DISTINCT OrderID) |

5. **Add Filters**:
   - Date range: OrderDate
   - Region dropdown
   - Category dropdown (Cat1)

6. **Share**: Set to "Anyone with the link can view" for portfolio
