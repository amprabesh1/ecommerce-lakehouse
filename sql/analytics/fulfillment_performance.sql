SELECT
    carrier,
    COUNT(*) AS shipment_count,
    SUM(CASE WHEN shipment_status = 'delivered' THEN 1 ELSE 0 END)
        AS delivered_count,
    AVG(
        CASE
            WHEN delivered_at IS NOT NULL
            THEN DATEDIFF(delivered_at, shipped_at)
        END
    ) AS average_transit_days
FROM silver.shipments
GROUP BY carrier
ORDER BY carrier;
