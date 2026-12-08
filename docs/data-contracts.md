# Starter data contracts

These are suggested source fields for the synthetic CSVs in `data/sample/`.
They are not production contracts; confirm types, nullability, ownership, and
change-management expectations with source-system owners before deployment.

| Dataset | Suggested key | Important fields |
| --- | --- | --- |
| customers | `customer_id` | `email`, `created_at` |
| products | `product_id` | `category`, `unit_price` |
| orders | `order_id` | `customer_id`, `order_date`, `status`, `currency`, `order_total` |
| payments | `payment_id` | `order_id`, `payment_status`, `amount`, `paid_at` |
| shipments | `shipment_id` | `order_id`, `shipment_status`, `shipped_at`, `delivered_at` |

Use an explicit schema at ingestion, reject malformed input, and define
dataset-specific rules for required fields, uniqueness, accepted status values,
referential integrity, and monetary precision. The sample values are synthetic;
emails use the reserved `.invalid` domain.
