import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "glue"))
from contract_utils import parse_contract, validate

GOOD = """Contract ID: C001
Client Name: Sample Client A
Start Date: 2026-01-01
End Date: 2026-12-31
Contract Value: 5,000"""


def test_parse():
    record = parse_contract(GOOD)
    assert record["contract_id"] == "C001"
    assert record["value"] == 5000.0


def test_duplicate_rejected():
    valid, rejected = validate([parse_contract(GOOD), parse_contract(GOOD)])
    assert len(valid) == 1
    assert "duplicate" in rejected[0]["reason"]


def test_missing_field_rejected():
    _, rejected = validate([parse_contract("Contract ID: C002")])
    assert "missing client_name" in rejected[0]["reason"]
