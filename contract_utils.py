"""Parsing and data quality rules, shared by the local run and the Glue job."""
import io
import re
from datetime import date

from pypdf import PdfReader

FIELDS = ["contract_id", "client_name", "start_date", "end_date", "value"]
LABELS = {
    "contract_id": "Contract ID",
    "client_name": "Client Name",
    "start_date": "Start Date",
    "end_date": "End Date",
    "value": "Contract Value",
}


def pdf_to_text(content: bytes) -> str:
    return "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(content)).pages)


def parse_contract(text: str) -> dict:
    record = {}
    for field, label in LABELS.items():
        match = re.search(rf"^{label}:[ \t]*(.*)$", text, re.MULTILINE)
        record[field] = (match.group(1).strip() or None) if match else None
    for field in ("start_date", "end_date"):
        try:
            record[field] = date.fromisoformat(record[field])
        except (TypeError, ValueError):
            record[field] = None
    try:
        record["value"] = float(record["value"].replace(",", ""))
    except (AttributeError, ValueError):
        record["value"] = None
    return record


def validate(records: list) -> tuple:
    """Split records into (valid, rejected). Rejected rows carry a reason."""
    valid, rejected, seen = [], [], set()
    for r in records:
        errors = [f"missing {f}" for f in FIELDS if r.get(f) is None]
        if r.get("contract_id") in seen:
            errors.append("duplicate contract_id")
        if r.get("start_date") and r.get("end_date") and r["end_date"] <= r["start_date"]:
            errors.append("end_date not after start_date")
        if r.get("value") is not None and r["value"] < 0:
            errors.append("negative value")
        if errors:
            rejected.append({**r, "reason": "; ".join(errors)})
        else:
            seen.add(r["contract_id"])
            valid.append(r)
    return valid, rejected
