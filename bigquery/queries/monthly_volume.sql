-- Monthly order count and GMV trend (Jan–May 2023)
SELECT
    FORMAT_DATE('%Y-%m', OrderDate)  AS month,
    COUNT(DISTINCT OrderID)          AS order_count,
    COUNT(*)                         AS line_items,
    ROUND(SUM(NMV), 2)              AS total_nmv,
    ROUND(SUM(nmv_usd), 2)          AS total_nmv_usd,
    ROUND(SUM(Shipping), 2)         AS total_shipping
FROM `ecommerce_dw.fact_orders`
GROUP BY month
ORDER BY month;
