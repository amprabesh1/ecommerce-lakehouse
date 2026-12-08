SELECT
    DATE_TRUNC('month', order_date) AS sales_month,
    currency,
    COUNT(DISTINCT order_id) AS order_count,
    SUM(order_total) AS gross_order_value
FROM silver.orders
WHERE status <> 'cancelled'
GROUP BY DATE_TRUNC('month', order_date), currency
ORDER BY sales_month, currency;
