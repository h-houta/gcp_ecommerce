-- Top 10 product categories by order volume and GMV
SELECT
    Cat1                            AS category,
    COUNT(DISTINCT OrderID)         AS order_count,
    COUNT(*)                        AS line_item_count,
    ROUND(SUM(NMV), 2)             AS total_nmv,
    ROUND(SUM(nmv_usd), 2)         AS total_nmv_usd,
    ROUND(AVG(NMV), 2)             AS avg_order_nmv
FROM `ecommerce_dw.fact_orders`
WHERE Cat1 IS NOT NULL
GROUP BY Cat1
ORDER BY total_nmv_usd DESC
LIMIT 10;
