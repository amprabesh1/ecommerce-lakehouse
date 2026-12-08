import sys
import unittest
from pathlib import Path
from types import ModuleType, SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from ecommerce_lakehouse.ingestion.s3 import read_csv_from_s3
from ecommerce_lakehouse.ingestion.schemas import source_schemas
from ecommerce_lakehouse.transformations.silver import (
    deduplicate_records,
    filter_incremental,
    validate_required_columns,
    validate_schema,
)


class FakeDataFrame:
    columns = ["order_id", "updated_at"]

    def __init__(self):
        self.deduplicated_by = None
        self.filter_expression = None

    def dropDuplicates(self, columns):
        self.deduplicated_by = columns
        return self

    def filter(self, expression):
        self.filter_expression = expression
        return self


class FakeColumn:
    def __init__(self, name):
        self.name = name

    def __gt__(self, other):
        return ("greater_than", self.name, other)


class FakeField:
    def __init__(self, name, data_type):
        self.name = name
        self.dataType = data_type


class FakeSchema:
    def __init__(self, fields):
        self.fields = [FakeField(name, data_type) for name, data_type in fields]


class PipelineStarterTests(unittest.TestCase):
    def test_validate_required_columns_returns_dataframe(self):
        dataframe = FakeDataFrame()

        self.assertIs(
            validate_required_columns(dataframe, ["order_id", "updated_at"]),
            dataframe,
        )

    def test_validate_required_columns_reports_missing_fields(self):
        with self.assertRaisesRegex(ValueError, "Missing required columns: amount"):
            validate_required_columns(FakeDataFrame(), ["amount"])

    def test_validate_schema_accepts_matching_fields_and_types(self):
        dataframe = SimpleNamespace(
            schema=FakeSchema([("order_id", "string"), ("amount", "decimal")])
        )
        expected = FakeSchema([("order_id", "string"), ("amount", "decimal")])

        self.assertIs(validate_schema(dataframe, expected), dataframe)

    def test_validate_schema_reports_type_mismatch(self):
        dataframe = SimpleNamespace(schema=FakeSchema([("amount", "string")]))
        expected = FakeSchema([("amount", "decimal")])

        with self.assertRaisesRegex(ValueError, "type mismatches: amount"):
            validate_schema(dataframe, expected)

    def test_source_schemas_cover_all_sample_datasets(self):
        types = ModuleType("pyspark.sql.types")
        types.DateType = lambda: "date"
        types.DecimalType = lambda precision, scale: ("decimal", precision, scale)
        types.StringType = lambda: "string"
        types.StructField = lambda name, data_type, nullable: FakeField(
            name, data_type
        )
        types.StructType = lambda fields: FakeSchema(
            [(field.name, field.dataType) for field in fields]
        )
        types.TimestampType = lambda: "timestamp"
        fake_pyspark = ModuleType("pyspark")
        fake_sql = ModuleType("pyspark.sql")
        fake_sql.types = types

        with patch.dict(
            sys.modules,
            {
                "pyspark": fake_pyspark,
                "pyspark.sql": fake_sql,
                "pyspark.sql.types": types,
            },
        ):
            schemas = source_schemas()

        self.assertEqual(
            set(schemas),
            {"customers", "products", "orders", "payments", "shipments"},
        )

    def test_deduplicate_records_uses_business_keys(self):
        dataframe = FakeDataFrame()

        self.assertIs(deduplicate_records(dataframe, ["order_id"]), dataframe)
        self.assertEqual(dataframe.deduplicated_by, ["order_id"])

    def test_incremental_filter_uses_column_and_watermark(self):
        dataframe = FakeDataFrame()
        functions = SimpleNamespace(
            col=FakeColumn,
            lit=lambda value: value,
        )
        fake_pyspark = ModuleType("pyspark")
        fake_sql = ModuleType("pyspark.sql")
        fake_sql.functions = functions

        with patch.dict(
            sys.modules,
            {"pyspark": fake_pyspark, "pyspark.sql": fake_sql},
        ):
            result = filter_incremental(dataframe, "updated_at", "2025-01-01")

        self.assertIs(result, dataframe)
        self.assertEqual(
            dataframe.filter_expression,
            ("greater_than", "updated_at", "2025-01-01"),
        )

    def test_missing_watermark_returns_all_records(self):
        dataframe = FakeDataFrame()

        self.assertIs(filter_incremental(dataframe, "updated_at", None), dataframe)
        self.assertIsNone(dataframe.filter_expression)

    def test_s3_reader_rejects_non_s3_uri(self):
        with self.assertRaisesRegex(ValueError, "s3://"):
            read_csv_from_s3(SimpleNamespace(), "/tmp/orders.csv", schema=None)


if __name__ == "__main__":
    unittest.main()
