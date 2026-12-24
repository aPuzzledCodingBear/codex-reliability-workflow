"""Offline checks for a claim about activity per unit of exposure."""
import hashlib
import json
import sys
import unicodedata
from datetime import datetime
from decimal import Decimal
from fractions import Fraction
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def stamp(value):
    instant = datetime.fromisoformat(value.replace("Z", "+00:00"))
    require(instant.utcoffset() is not None, "timezone required")
    return instant


def window(pair):
    start, end = map(stamp, pair)
    require(start < end, "empty or reversed period")
    return start, end


def text(value):
    require(isinstance(value, str), "expected text")
    folded = unicodedata.normalize("NFKC", value).casefold()
    token = "".join(c for c in folded if c.isalnum())
    require(token and token not in {
        "none", "unknown", "na", "tbd", "todo", "null", "pending",
        "placeholder", "unspecified", "notavailable", "notapplicable"
    }, "missing or placeholder text")
    return value.strip().casefold()


def number(value):
    require(type(value) in (int, Decimal), "expected JSON number")
    return Fraction(value)


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "duplicate JSON key")
    return obj


def decode(raw):
    def invalid(token):
        raise ValueError("non-finite number")

    return json.loads(raw, parse_float=Decimal, object_pairs_hook=unique,
                      parse_constant=invalid)


def index_sources(register):
    """Keep every vintage, but select only published, comparable observations."""
    prior = window(register["prior"])
    start, end = window(register["target"])
    cutoff = stamp(register["cutoff"])
    require(prior[1] <= start < cutoff < end, "inconsistent cutoff")
    scope = text(register["scope"])
    eligible = {}
    seen = set()
    for row in register["sources"]:
        key = row["id"]
        text(key)
        require(key not in seen, "duplicate source ID")
        seen.add(key)
        released = stamp(row["released"])
        if released >= cutoff:
            continue
        period = window(row["period"])
        require(period[1] <= released, "release predates observation")
        require(text(row["scope"]) == scope, "wrong scope")
        text(row["origin"])
        text(row["locator"])
        if row["kind"] in ("units", "exposure"):
            require(period == prior, "wrong reference period")
            require(row["unit"] == register[row["kind"] + "_unit"], "wrong unit")
        else:
            require(row["kind"] == "interim" and start <= period[0]
                    and period[1] < end, "invalid interim period")
        eligible[key] = row
    return eligible


def baseline(kind, sources, card):
    rows = [row for row in sources.values() if row["kind"] == kind]
    require(rows, "missing " + kind)
    latest = max(stamp(row["released"]) for row in rows)
    rows = [row for row in rows if stamp(row["released"]) == latest]
    require(len(rows) == 1, "ambiguous revision")
    row = rows[0]
    value = number(row["value"])
    require(value > 0 and card["id"] == row["id"]
            and number(card["value"]) == value, "unbound " + kind)
    return value, text(row["origin"])


def rates(drivers, declared, units, exposure):
    """Validate linked low, central and high inputs, then stress both tails."""
    totals, days = [], []
    require(len(drivers) == len(declared) == 3, "three points required")
    for row, point in zip(drivers, declared):
        gross, cancelled, active, price, cost = map(number, row)
        net, change, contribution = map(number, point)
        require(gross >= cancelled >= 0 and active > 0 and price > 0 and cost >= 0,
                "invalid driver")
        require(gross - cancelled == net and active == exposure * (1 + change)
                and net * (price - cost) == contribution, "scenario mismatch")
        totals.append(net)
        days.append(active)
    require(totals == sorted(totals) and days == sorted(days), "unordered range")

    def growth(i, j):
        return totals[i] * exposure / (days[j] * units) - 1

    return growth(0, 2), growth(1, 1), growth(2, 0)


def assess(register, card):
    sources = index_sources(register)
    for field in ("units_unit", "exposure_unit"):
        text(register[field])
    units, producer = baseline("units", sources, card["units"])
    exposure, operator = baseline("exposure", sources, card["exposure"])
    weak = rates(register["weak"], card["weak"], units, exposure)
    recovery = rates(register["recovery"], card["recovery"], units, exposure)
    ceiling, floor = map(number, register["thresholds"])
    require(-1 < ceiling < floor, "overlapping thresholds")
    require(weak[1] <= ceiling and recovery[1] >= floor, "contradictory center")
    require(weak[2] <= ceiling and recovery[0] >= floor, "ambiguous tails")
    text(card["falsifier"])
    text(card["settlement"])
    required = register["required"]
    require(required and len(set(required)) == len(required)
            and set(required) == set(card["calls"]), "changed coverage")
    for metric in required:
        text(metric)
        call = card["calls"][metric]
        for field in ("claim", "falsifier", "settlement"):
            text(call[field])
        source = sources[call["reference"]]
        require(source["kind"] == "interim" and source["independent"] is True
                and text(source["origin"]) not in (producer, operator)
                and isinstance(source["supports"], list)
                and metric in source["supports"], "missing independent evidence")
    return {"status": "REVIEW_ONLY", "weak_center": str(weak[1]),
            "recovery_center": str(recovery[1])}


def check(raw_register, raw_card, expected):
    try:
        require(hashlib.sha256(raw_register).hexdigest() == expected,
                "register digest mismatch")
        return assess(decode(raw_register), decode(raw_card))
    except (ValueError, TypeError, KeyError, ArithmeticError, AttributeError) as exc:
        return {"status": "STOP", "reason": str(exc)}


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit("usage: python3 preflight.py REGISTER CARD EXPECTED_SHA256")
    result = check(Path(sys.argv[1]).read_bytes(), Path(sys.argv[2]).read_bytes(),
                   sys.argv[3])
    print(json.dumps(result))
    sys.exit(0 if result["status"] == "REVIEW_ONLY" else 2)
