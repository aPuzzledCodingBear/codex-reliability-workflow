"""Opt-in source-bound handoff checker. No semantic or workflow-wide enforcement."""
import argparse
from decimal import Decimal, InvalidOperation
import hashlib
import json
from datetime import date
from pathlib import Path

FIELDS = ("id", "entity", "period", "basis", "metric", "source", "coordinate",
          "header", "column", "unit", "published", "version", "value", "scope")
EVIDENCE = ("id", "state", "source", "coordinate", "published", "version", "reason")
UNKNOWN = ("", "UNKNOWN", "UNVERIFIED", "N/A")

def index(rows, fields, label, errors):
    result = {}
    for row in rows:
        key = row.get("id")
        if any(not isinstance(row.get(f), str) or row[f].strip() in UNKNOWN
               for f in fields):
            errors.append(f"{label}:{key}: missing/unknown field")
            continue
        if key in result:
            errors.append(f"{label}:{key}: duplicate ID")
            continue
        result[key] = row
    return result

def check(expected, observed):
    """Freeze expected independently before downstream conversion; critical subset only."""
    errors = []
    if not expected["rows"] and not expected["evidence"]:
        errors.append("empty critical contract")
    cutoff = date.fromisoformat(expected["cutoff"])
    er = index(expected["rows"], FIELDS, "expected row", errors)
    ar = index(observed["rows"], FIELDS, "observed row", errors)
    ee = index(expected["evidence"], EVIDENCE, "expected evidence", errors)
    ae = index(observed["evidence"], EVIDENCE, "observed evidence", errors)
    for key, row in er.items():
        actual = ar.get(key)
        if actual is None:
            errors.append(f"row:{key}: missing"); continue
        for f in FIELDS:
            if row[f] != actual[f]:
                errors.append(f"row:{key}:{f}: differs from frozen expectation")
        try:
            col = int(actual["column"])
            header = actual["header"].split("|")
            if not 0 <= col < len(header) or header[col] != actual["period"]:
                errors.append(f"row:{key}: period/header/column conflict")
            if date.fromisoformat(actual["published"]) > cutoff:
                errors.append(f"row:{key}: after cutoff")
            if not Decimal(actual["value"]).is_finite():
                errors.append(f"row:{key}: non-finite value")
        except (ValueError, InvalidOperation):
            errors.append(f"row:{key}: invalid date, column, or numeric value")
    for key in sorted(ar.keys()-er.keys()):
        errors.append(f"row:{key}: unexpected critical ID")
    for key, record in ee.items():
        actual = ae.get(key)
        if actual is None:
            errors.append(f"evidence:{key}: missing"); continue
        if actual["state"] not in ("retained", "corrected", "not_applicable"):
            errors.append(f"evidence:{key}: unresolved")
        for f in EVIDENCE:
            if record[f] != actual[f]:
                errors.append(f"evidence:{key}:{f}: differs from approved disposition")
        try:
            if date.fromisoformat(actual["published"]) > cutoff:
                errors.append(f"evidence:{key}: after cutoff")
        except ValueError:
            errors.append(f"evidence:{key}: bad date")
    for key in sorted(ae.keys()-ee.keys()):
        errors.append(f"evidence:{key}: unexpected critical ID")
    for ratio in expected.get("ratios", []):
        try:
            n, d = (ar[ratio[key]] for key in ("numerator", "denominator"))
            value = ar[ratio["id"]]
            for f in ("entity","period","basis","scope","version"):
                if not n[f] == d[f] == value[f]:
                    raise ValueError(f"ratio scope mismatch: {f}")
            if n["unit"] != d["unit"] or value["unit"] != "percent":
                raise ValueError("ratio unit mismatch")
            if (Decimal(n["value"])/Decimal(d["value"])*100
                ).quantize(Decimal(ratio["precision"])) != Decimal(value["value"]):
                raise ValueError("ratio reconciliation failed")
        except (ArithmeticError, KeyError, ValueError) as exc:
            errors.append(f"ratio:{ratio.get('id')}: {exc}")
    return errors

def main():
    p = argparse.ArgumentParser()
    p.add_argument("expected", type=Path)
    p.add_argument("observed", type=Path)
    p.add_argument("--expected-sha256", required=True,
                   help="digest held by upstream/root, NOT supplied by downstream")
    a = p.parse_args()
    try:
        data = a.expected.read_bytes()
        if hashlib.sha256(data).hexdigest() != a.expected_sha256:
            raise ValueError("upstream contract digest mismatch")
        errors = check(json.loads(data), json.loads(a.observed.read_bytes()))
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        errors = [f"invalid handoff: {exc}"]
    if errors:
        print("HOLD\n" + "\n".join(errors)); return 3
    print("PASS: declared critical handoff only"); return 0

if __name__ == "__main__":
    raise SystemExit(main())
