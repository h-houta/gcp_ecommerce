"""
Unit tests for Dataflow ETL transform functions.

Tests the pure Python transform functions from the Dataflow pipeline
(no Beam runner required — functions are imported directly).

Run: pytest tests/test_transforms.py -v
"""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

# Add dataflow/etl to path for direct import
sys.path.insert(0, str(Path(__file__).parent.parent / "dataflow" / "etl"))

import apache_beam as beam  # noqa: E402

# ── Orders transform tests ───────────────────────────────────────────────────────


class TestParseJsonl:
    """Tests for parse_jsonl across all transform modules."""

    def test_parse_orders_jsonl(self) -> None:
        from transform_orders import parse_jsonl

        result = parse_jsonl('{"OrderID": "EG-001", "GMV": "10.5"}')
        assert result == {"OrderID": "EG-001", "GMV": "10.5"}

    def test_parse_customers_jsonl(self) -> None:
        from transform_customers import parse_jsonl

        result = parse_jsonl('{"CustID": "C1", "Region": "Cairo"}')
        assert result == {"CustID": "C1", "Region": "Cairo"}

    def test_parse_categories_jsonl(self) -> None:
        from transform_categories import parse_jsonl

        result = parse_jsonl('{"Cat1": "Electronics", "Cat2": "Phones"}')
        assert result == {"Cat1": "Electronics", "Cat2": "Phones"}

    def test_parse_vouchers_jsonl(self) -> None:
        from transform_vouchers import parse_jsonl

        result = parse_jsonl('{"V_Code": "SAVE10", "V_Name": "Discount"}')
        assert result == {"V_Code": "SAVE10", "V_Name": "Discount"}


class TestTransformOrders:
    """Tests for transform_orders.py functions."""

    def test_pii_hashing_removes_raw_fields(self) -> None:
        """Raw PII fields should be removed and hashes added."""
        from transform_orders import hash_pii

        record = {
            "Email": "user@ecommerce.com",
            "Email_1": "user@ecommerce.com",
            "Phone": "+201001234567",
            "Phone_1": "+201001234567",
            "CustID": "12345",
        }
        result = hash_pii(record)

        assert "Email" not in result
        assert "Email_1" not in result
        assert "Phone" not in result
        assert "Phone_1" not in result
        assert "email_hash" in result
        assert "phone_hash" in result
        assert len(result["email_hash"]) == 64  # SHA-256 hex

    def test_pii_hashing_deterministic(self) -> None:
        """Same email should always produce the same hash."""
        from transform_orders import hash_pii

        r1 = hash_pii({"Email": "test@ecommerce.com", "Phone": "+1234"})
        r2 = hash_pii({"Email": "test@ecommerce.com", "Phone": "+1234"})

        assert r1["email_hash"] == r2["email_hash"]
        assert r1["phone_hash"] == r2["phone_hash"]

    def test_pii_hashing_case_insensitive(self) -> None:
        """Email hashing should be case-insensitive."""
        from transform_orders import hash_pii

        r_lower = hash_pii({"Email": "user@ecommerce.com", "Phone": "+1"})
        r_upper = hash_pii({"Email": "USER@ECOMMERCE.COM", "Phone": "+1"})

        assert r_lower["email_hash"] == r_upper["email_hash"]

    def test_normalize_amounts_casts_to_float(self) -> None:
        """Monetary fields should be cast to float."""
        from transform_orders import normalize_amounts

        record = {
            "GMV": "6.736324926301701",
            "VMV": "6.736324926301701",
            "NMV": "6.736324926301701",
            "Shipping": "1.27",
            "GVV": "0",
            "VVV": "0",
            "NVV": "0",
        }
        result = normalize_amounts(record)

        assert isinstance(result["GMV"], float)
        assert abs(result["GMV"] - 6.736324926301701) < 0.0001
        assert "gmv_usd" in result
        assert result["gmv_usd"] > 0

    def test_normalize_amounts_none_defaults_to_zero(self) -> None:
        """None monetary values should default to 0.0."""
        from transform_orders import normalize_amounts

        record = {
            "GMV": None,
            "VMV": None,
            "NMV": None,
            "Shipping": None,
            "GVV": None,
            "VVV": None,
            "NVV": None,
        }
        result = normalize_amounts(record)

        assert result["GMV"] == 0.0
        assert result["gmv_usd"] == 0.0

    def test_cast_types_integers(self) -> None:
        """Item count fields should be cast to int."""
        from transform_orders import cast_types

        record = {"GrossItems": "6", "ValidItems": "6", "NetItems": "6"}
        result = cast_types(record)

        assert result["GrossItems"] == 6
        assert isinstance(result["GrossItems"], int)

    def test_standardize_strings_region(self) -> None:
        """Regions should be title-cased and trimmed."""
        from transform_orders import standardize_strings

        record = {"Region": "  cairo  ", "Cat1": "Beauty & perfumes", "Cat2": "test"}
        result = standardize_strings(record)

        assert result["Region"] == "Cairo"

    def test_standardize_strings_strips_whitespace(self) -> None:
        """Category and voucher fields should be stripped."""
        from transform_orders import standardize_strings

        record = {
            "Region": "Cairo",
            "Cat1": "  Beauty & perfumes  ",
            "V_Use": "refund            ",
        }
        result = standardize_strings(record)

        assert result["Cat1"] == "Beauty & perfumes"
        assert result["V_Use"] == "refund"

    def test_add_partition_fields(self) -> None:
        """Year, month, date_key should be derived from OrderDate."""
        from transform_orders import add_partition_fields

        record = {"OrderDate": "2023-03-15"}
        result = add_partition_fields(record)

        assert result["year"] == 2023
        assert result["month"] == 3
        assert result["date_key"] == 20230315

    def test_add_partition_fields_empty_date(self) -> None:
        """Empty OrderDate should produce None partition fields."""
        from transform_orders import add_partition_fields

        record = {"OrderDate": ""}
        result = add_partition_fields(record)

        assert result["year"] is None

    def test_add_partition_fields_invalid_date(self) -> None:
        """Invalid date format should produce None partition fields."""
        from transform_orders import add_partition_fields

        record = {"OrderDate": "not-a-date"}
        result = add_partition_fields(record)

        assert result["year"] is None
        assert result["month"] is None
        assert result["date_key"] is None

    def test_dedup_key(self) -> None:
        """Dedup key should be (OrderID, Item_ID) tuple."""
        from transform_orders import dedup_key

        record = {"OrderID": "EG-123", "Item_ID": "456"}
        key = dedup_key(record)

        assert key == ("EG-123", "456")


# ── Customer transform tests ─────────────────────────────────────────────────────


class TestTransformCustomers:
    """Tests for transform_customers.py functions."""

    def test_extract_customer_hashes_pii(self) -> None:
        """Extracted customer should have hashed PII, no raw values."""
        from transform_customers import extract_customer

        record = {
            "CustID": "123",
            "CasID": "abc-def",
            "Email": "test@ecommerce.com",
            "Phone": "+201001234567",
            "Region": "  cairo  ",
        }
        result = extract_customer(record)

        assert result["CustID"] == "123"
        assert result["Region"] == "Cairo"
        assert len(result["email_hash"]) == 64
        assert "Email" not in result

    def test_extract_customer_none_email(self) -> None:
        """None email should produce None hash."""
        from transform_customers import extract_customer

        record = {"CustID": "123", "CasID": "abc", "Email": None, "Phone": None, "Region": "Giza"}
        result = extract_customer(record)

        assert result["email_hash"] is None
        assert result["phone_hash"] is None


# ── Category transform tests ─────────────────────────────────────────────────────


class TestTransformCategories:
    """Tests for transform_categories.py functions."""

    def test_extract_category_title_cases(self) -> None:
        """Categories should be title-cased."""
        from transform_categories import extract_category

        record = {"Cat1": "beauty & perfumes", "Cat2": "hair care"}
        result = extract_category(record)

        assert result["Cat1"] == "Beauty & Perfumes"
        assert result["Cat2"] == "Hair Care"


# ── Voucher transform tests ──────────────────────────────────────────────────────


class TestTransformVouchers:
    """Tests for transform_vouchers.py functions."""

    def test_extract_voucher_strips_whitespace(self) -> None:
        """Voucher fields should be stripped."""
        from transform_vouchers import extract_voucher

        record = {
            "V_Code": "  REF123  ",
            "V_Name": "  Test  ",
            "V_Use": "refund   ",
            "V_Prefix": " REF ",
        }
        result = extract_voucher(record)

        assert result["V_Code"] == "REF123"
        assert result["V_Name"] == "Test"
        assert result["V_Use"] == "refund"
        assert result["V_Prefix"] == "REF"


# ── Pipeline run() tests using DirectRunner ─────────────────────────────────────

SAMPLE_RECORD = {
    "OrderDate": "2023-03-15",
    "Email": "user@ecommerce.com",
    "Email_1": "user@ecommerce.com",
    "Phone": "+201001234567",
    "Phone_1": "+201001234567",
    "CustID": "C100",
    "CasID": "CAS-100",
    "OrderID": "EG-001",
    "OrderNo": "NO-001",
    "Region": "cairo",
    "GrossItems": "6",
    "ValidItems": "5",
    "NetItems": "4",
    "GMV": "10.5",
    "VMV": "9.0",
    "NMV": "8.0",
    "Shipping": "1.5",
    "GVV": "0",
    "VVV": "0",
    "NVV": "0",
    "V_Name": "Summer Sale",
    "V_Code": "SUMMER23",
    "V_Use": "discount",
    "V_Prefix": "SUM",
    "Cat1": "electronics",
    "Cat2": "phones",
    "SKU": "SKU-001",
    "Item_ID": "ITEM-001",
}


class TestOrdersPipeline:
    """Integration test for transform_orders.run() with DirectRunner."""

    @patch("apache_beam.io.gcp.bigquery.WriteToBigQuery")
    def test_orders_pipeline_runs(self, mock_bq_write) -> None:
        from transform_orders import run

        mock_bq_write.return_value = beam.Map(lambda x: x)

        with tempfile.NamedTemporaryFile(mode="w", suffix=".jsonl", delete=False) as f:
            f.write(json.dumps(SAMPLE_RECORD) + "\n")
            input_path = f.name

        run(
            argv=[
                f"--input={input_path}",
                "--output_bucket=gs://fake-bucket",
                "--bq_dataset=fake_dataset",
                "--project=fake-project",
                "--runner=DirectRunner",
            ]
        )


class TestCustomersPipeline:
    """Integration test for transform_customers.run() with DirectRunner."""

    @patch("apache_beam.io.gcp.bigquery.WriteToBigQuery")
    def test_customers_pipeline_runs(self, mock_bq_write) -> None:
        from transform_customers import run

        mock_bq_write.return_value = beam.Map(lambda x: x)

        with tempfile.NamedTemporaryFile(mode="w", suffix=".jsonl", delete=False) as f:
            f.write(json.dumps(SAMPLE_RECORD) + "\n")
            input_path = f.name

        run(
            argv=[
                f"--input={input_path}",
                "--bq_dataset=fake_dataset",
                "--project=fake-project",
                "--runner=DirectRunner",
            ]
        )


class TestCategoriesPipeline:
    """Integration test for transform_categories.run() with DirectRunner."""

    @patch("apache_beam.io.gcp.bigquery.WriteToBigQuery")
    def test_categories_pipeline_runs(self, mock_bq_write) -> None:
        from transform_categories import run

        mock_bq_write.return_value = beam.Map(lambda x: x)

        with tempfile.NamedTemporaryFile(mode="w", suffix=".jsonl", delete=False) as f:
            f.write(json.dumps(SAMPLE_RECORD) + "\n")
            input_path = f.name

        run(
            argv=[
                f"--input={input_path}",
                "--bq_dataset=fake_dataset",
                "--project=fake-project",
                "--runner=DirectRunner",
            ]
        )


class TestVouchersPipeline:
    """Integration test for transform_vouchers.run() with DirectRunner."""

    @patch("apache_beam.io.gcp.bigquery.WriteToBigQuery")
    def test_vouchers_pipeline_runs(self, mock_bq_write) -> None:
        from transform_vouchers import run

        mock_bq_write.return_value = beam.Map(lambda x: x)

        with tempfile.NamedTemporaryFile(mode="w", suffix=".jsonl", delete=False) as f:
            f.write(json.dumps(SAMPLE_RECORD) + "\n")
            input_path = f.name

        run(
            argv=[
                f"--input={input_path}",
                "--bq_dataset=fake_dataset",
                "--project=fake-project",
                "--runner=DirectRunner",
            ]
        )
