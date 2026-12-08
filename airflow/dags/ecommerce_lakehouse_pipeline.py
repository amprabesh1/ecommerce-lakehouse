"""Illustrative Airflow DAG; tasks are placeholders, not a deployed pipeline."""

from datetime import datetime, timedelta

from airflow.providers.standard.operators.empty import EmptyOperator
from airflow.sdk import DAG

with DAG(
    dag_id="ecommerce_lakehouse_daily",
    description="Starter orchestration for the e-commerce Medallion pipeline",
    schedule="@daily",
    start_date=datetime(2025, 1, 1),
    catchup=False,
    default_args={
        "owner": "data-engineering",
        "retries": 2,
        "retry_delay": timedelta(minutes=5),
    },
    doc_md=(
        "Starter-only DAG. Replace the EmptyOperator tasks with configured "
        "Databricks jobs before enabling production runs."
    ),
) as dag:
    # TODO: Replace these placeholders with configured Databricks job operators.
    start = EmptyOperator(task_id="start")
    ingest_bronze = EmptyOperator(task_id="ingest_to_bronze")
    transform_silver = EmptyOperator(task_id="transform_to_silver")
    build_gold = EmptyOperator(task_id="build_gold_analytics")
    finish = EmptyOperator(task_id="finish")

    start >> ingest_bronze >> transform_silver >> build_gold >> finish
