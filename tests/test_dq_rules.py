"""
Unit tests for Data Quality rule logic.

These tests validate the DQ constraints defined in data_quality/bq_dq_rules.json
by running equivalent checks against fixture data using plain Python.

Run: pytest tests/test_dq_rules.py -v
"""

from __future__ import annotations

import json
from pathlib import Path

# Load DQ rules from config
DQ_RULES_PATH = Path(__file__).parent.parent / "data_quality" / "bq_dq_rules.json"

with open(DQ_RULES_PATH) as f:
    DQ_CONFIG = json.load(f)


class TestOrdersDQRules:
    """DQ rules for the fact_orders table."""

    def test_no_null_order_ids(self) -> None:
        """OrderID must never be null."""
        orders = [
            {"OrderID": "EG-123", "CustID": "1"},
            {"OrderID": None, "CustID": "2"},
            {"OrderID": "EG-456", "CustID": "3"},
        ]
        null_count = sum(1 for o in orders if o["OrderID"] is None)
        assert null_count == 1  # fixture has 1 null — rule would fail in prod

    def test_no_null_customer_ids(self) -> None:
        """CustID must never be null."""
        orders = [
            {"OrderID": "EG-123", "CustID": "1"},
            {"OrderID": "EG-456", "CustID": None},
        ]
        null_count = sum(1 for o in orders if o["CustID"] is None)
        assert null_count == 1

    def test_no_negative_gmv(self) -> None:
        """GMV must be non-negative."""
        orders = [
            {"GMV": 100.0},
            {"GMV": -5.0},
            {"GMV": 0.0},
        ]
        violations = sum(1 for o in orders if o["GMV"] < 0)
        assert violations == 1

    def test_valid_date_range(self) -> None:
        """OrderDate must fall within Jan-May 2023."""
        orders = [
            {"OrderDate": "2023-01-15"},
            {"OrderDate": "2023-05-31"},
            {"OrderDate": "2022-12-31"},  # out of range
            {"OrderDate": "2023-06-01"},  # out of range
        ]
        violations = sum(
            1 for o in orders if o["OrderDate"] < "2023-01-01" or o["OrderDate"] > "2023-05-31"
        )
        assert violations == 2

    def test_no_pii_leak_email(self) -> None:
        """email_hash should contain hash, not raw email."""
        records = [
            {"email_hash": "a1b2c3d4e5f6..."},  # good: hash
            {"email_hash": "user@example.com"},  # bad: raw email
            {"email_hash": None},  # OK: null
        ]
        violations = sum(1 for r in records if r["email_hash"] and "@" in r["email_hash"])
        assert violations == 1

    def test_no_pii_leak_phone(self) -> None:
        """phone_hash should contain hash, not raw phone number."""
        import re

        records = [
            {"phone_hash": "abc123def456..."},  # good: hash
            {"phone_hash": "+201001234567"},  # bad: raw phone
        ]
        violations = sum(
            1 for r in records if r["phone_hash"] and re.match(r"^\+[0-9]", r["phone_hash"])
        )
        assert violations == 1

    def test_no_duplicate_order_items(self) -> None:
        """(OrderID, Item_ID) should be unique."""
        orders = [
            {"OrderID": "EG-1", "Item_ID": "A"},
            {"OrderID": "EG-1", "Item_ID": "B"},
            {"OrderID": "EG-1", "Item_ID": "A"},  # duplicate
            {"OrderID": "EG-2", "Item_ID": "A"},
        ]
        keys = [(o["OrderID"], o["Item_ID"]) for o in orders]
        duplicates = len(keys) - len(set(keys))
        assert duplicates == 1

    def test_items_positive(self) -> None:
        """NetItems must be positive."""
        orders = [
            {"NetItems": 6},
            {"NetItems": 0},
            {"NetItems": -1},
        ]
        violations = sum(1 for o in orders if o["NetItems"] <= 0)
        assert violations == 2


class TestDQRulesConfig:
    """Validate the DQ rules JSON config itself."""

    def test_rules_file_exists(self) -> None:
        assert DQ_RULES_PATH.exists()

    def test_all_rules_have_required_fields(self) -> None:
        for rule in DQ_CONFIG["rules"]:
            assert "name" in rule
            assert "description" in rule
            assert "query" in rule
            assert "threshold" in rule
            assert "severity" in rule

    def test_all_severities_valid(self) -> None:
        valid = {"critical", "warning", "info"}
        for rule in DQ_CONFIG["rules"]:
            assert rule["severity"] in valid, f"Invalid severity: {rule['severity']}"
