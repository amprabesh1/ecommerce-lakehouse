"""Example business-level aggregations for the Gold layer."""


def daily_sales(silver_orders):
    """Aggregate order count and revenue by order date."""
    from pyspark.sql import functions as F

    return silver_orders.groupBy("order_date").agg(
        F.countDistinct("order_id").alias("order_count"),
        F.sum("order_total").alias("gross_revenue"),
    )
