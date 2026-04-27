-- Order distribution by Egyptian governorate
SELECT
    Region,
    COUNT(DISTINCT OrderID)          AS order_count,
    COUNT(DISTINCT CustID)           AS unique_customers,
    ROUND(SUM(NMV), 2)              AS total_nmv,
    ROUND(SUM(nmv_usd), 2)          AS total_nmv_usd,
    ROUND(AVG(NMV), 2)              AS avg_order_value
FROM `ecommerce_dw.fact_orders`
GROUP BY Region
ORDER BY order_count DESC;
