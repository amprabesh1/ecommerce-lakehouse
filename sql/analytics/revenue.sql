-- Revenue from successfully paid orders; align the payment/order date policy
-- with the business definition before production use.
SELECT
    DATE(o.order_date) AS order_date,
    o.currency,
    SUM(p.amount) AS paid_revenue
FROM silver.orders AS o
JOIN silver.payments AS p
    ON o.order_id = p.order_id
WHERE p.payment_status = 'paid'
GROUP BY DATE(o.order_date), o.currency
ORDER BY order_date, o.currency;
