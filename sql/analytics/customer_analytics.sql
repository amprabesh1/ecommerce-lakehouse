SELECT
    customer_id,
    COUNT(DISTINCT order_id) AS order_count,
    SUM(order_total) AS lifetime_order_value,
    MIN(order_date) AS first_order_date,
    MAX(order_date) AS most_recent_order_date
FROM silver.orders
WHERE status <> 'cancelled'
GROUP BY customer_id
ORDER BY lifetime_order_value DESC;
