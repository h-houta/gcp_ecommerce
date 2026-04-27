-- Voucher usage analysis: redemption count, value, and top campaigns
SELECT
    V_Prefix                         AS voucher_campaign,
    COUNT(*)                         AS usage_count,
    COUNT(DISTINCT OrderID)          AS orders_with_voucher,
    ROUND(SUM(GVV), 2)              AS total_voucher_value,
    ROUND(AVG(GVV), 2)              AS avg_voucher_value
FROM `ecommerce_dw.fact_orders`
WHERE V_Prefix != 'N/A'
GROUP BY V_Prefix
ORDER BY usage_count DESC
LIMIT 20;
