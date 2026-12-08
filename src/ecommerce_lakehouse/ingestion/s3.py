"""Read source CSV files from S3 and append them to Bronze Delta storage."""


def read_csv_from_s3(spark, source_uri, schema):
    """Read a CSV source with an explicit schema and fail on malformed rows."""
    if not isinstance(source_uri, str) or not source_uri.startswith(
        ("s3://", "s3a://")
    ):
        raise ValueError("source_uri must use the s3:// or s3a:// scheme")

    return (
        spark.read.format("csv")
        .option("header", "true")
        .option("mode", "FAILFAST")
        .schema(schema)
        .load(source_uri)
    )


def write_bronze_delta(dataframe, destination):
    """Append a raw DataFrame to a Bronze Delta path."""
    if not isinstance(destination, str) or not destination.strip():
        raise ValueError("destination must be a non-empty Delta path")

    (
        dataframe.write.format("delta")
        .mode("append")
        .option("mergeSchema", "false")
        .save(destination)
    )
