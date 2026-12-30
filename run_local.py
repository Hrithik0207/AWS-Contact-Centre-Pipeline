"""Runs parsing and checks on the sample PDFs without AWS."""
import sys
from pathlib import Path

root = Path(__file__).parents[1]
sys.path.insert(0, str(root / "glue"))
from contract_utils import parse_contract, pdf_to_text, validate

files = sorted((root / "data" / "sample_contracts").glob("*.pdf"))
valid, rejected = validate([parse_contract(pdf_to_text(f.read_bytes())) for f in files])
print(f"valid={len(valid)} rejected={len(rejected)}")
for r in rejected:
    print(r["contract_id"], "->", r["reason"])
