"""Reusable validation, deduplication, and incremental Silver transforms."""


def validate_required_columns(dataframe, required_columns):
    """Raise ValueError when a DataFrame is missing required columns."""
    missing = sorted(set(required_columns) - set(dataframe.columns))
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}")
    return dataframe


def validate_schema(dataframe, expected_schema):
    """Raise ValueError when DataFrame fields or types differ from a schema."""
    expected = {field.name: field.dataType for field in expected_schema.fields}
    actual = {field.name: field.dataType for field in dataframe.schema.fields}
    missing = sorted(expected.keys() - actual.keys())
    unexpected = sorted(actual.keys() - expected.keys())
    mismatched = sorted(
        name
        for name in expected.keys() & actual.keys()
        if expected[name] != actual[name]
    )

    if missing or unexpected or mismatched:
        details = []
        if missing:
            details.append(f"missing fields: {', '.join(missing)}")
        if unexpected:
            details.append(f"unexpected fields: {', '.join(unexpected)}")
        if mismatched:
            details.append(f"type mismatches: {', '.join(mismatched)}")
        raise ValueError("Schema validation failed (" + "; ".join(details) + ")")
    return dataframe


def deduplicate_records(dataframe, key_columns):
    """Keep one record per business key using Spark's dropDuplicates."""
    if not key_columns:
        raise ValueError("key_columns must contain at least one column")
    validate_required_columns(dataframe, key_columns)
    return dataframe.dropDuplicates(list(key_columns))


def filter_incremental(dataframe, watermark_column, watermark):
    """Return records newer than a previously persisted watermark."""
    validate_required_columns(dataframe, [watermark_column])
    if watermark is None:
        return dataframe

    from pyspark.sql import functions as F

    return dataframe.filter(F.col(watermark_column) > F.lit(watermark))
