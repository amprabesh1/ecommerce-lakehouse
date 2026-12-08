"""Small Spark DataFrame checks that can be composed into pipeline tasks."""

from ecommerce_lakehouse.transformations.silver import validate_required_columns


def assert_no_nulls(dataframe, columns):
    """Raise ValueError if any selected column contains a null value."""
    validate_required_columns(dataframe, columns)
    if not columns:
        return dataframe

    from pyspark.sql import functions as F

    null_condition = F.col(columns[0]).isNull()
    for column in columns[1:]:
        null_condition = null_condition | F.col(column).isNull()

    if dataframe.filter(null_condition).limit(1).count():
        raise ValueError(f"Null values found in required columns: {', '.join(columns)}")
    return dataframe
