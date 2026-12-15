"""Explicit starter schemas for the synthetic source datasets."""


def source_schemas():
    """Return Spark schemas for the five sample source CSVs."""
    from pyspark.sql.types import (
        DateType,
        DecimalType,
        StringType,
        StructField,
        StructType,
        TimestampType,
    )

    def schema(fields):
        return StructType(
            [StructField(name, data_type(), True) for name, data_type in fields]
        )

    return {
        "customers": schema(
            [
                ("customer_id", StringType),
                ("first_name", StringType),
                ("last_name", StringType),
                ("email", StringType),
                ("created_at", TimestampType),
            ]
        ),
        "products": schema(
            [
                ("product_id", StringType),
                ("product_name", StringType),
                ("category", StringType),
                ("unit_price", lambda: DecimalType(12, 2)),
            ]
        ),
        "orders": schema(
            [
                ("order_id", StringType),
                ("customer_id", StringType),
                ("order_date", DateType),
                ("status", StringType),
                ("currency", StringType),
                ("order_total", lambda: DecimalType(12, 2)),
            ]
        ),
        "payments": schema(
            [
                ("payment_id", StringType),
                ("order_id", StringType),
                ("payment_method", StringType),
                ("payment_status", StringType),
                ("amount", lambda: DecimalType(12, 2)),
                ("paid_at", TimestampType),
            ]
        ),
        "shipments": schema(
            [
                ("shipment_id", StringType),
                ("order_id", StringType),
                ("carrier", StringType),
                ("shipment_status", StringType),
                ("shipped_at", TimestampType),
                ("delivered_at", TimestampType),
            ]
        ),
    }
