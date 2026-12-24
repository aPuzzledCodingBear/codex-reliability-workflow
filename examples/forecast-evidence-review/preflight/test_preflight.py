"""Offline regression checks. Run beside the three example files."""
import hashlib
import json
import runpy
import subprocess
import sys
from pathlib import Path

check = runpy.run_path("preflight.py")["check"]
register = Path("register.json").read_bytes()
card = Path("card.json").read_bytes()
digest = "77d09b89568c2835e31218395e7be64ea591636f9824f5d055e45b332944b7f8"


def expect(label, result, reason=None):
    if reason is None:
        if result.get("status") != "REVIEW_ONLY":
            raise ValueError((label, result))
    elif result.get("status") != "STOP" or reason not in result["reason"]:
        raise ValueError((label, result))
    print(label, result["status"])


def change(label, edit, reason):
    # Pin a distinct synthetic register to exercise rules beyond byte integrity.
    r, c = json.loads(register), json.loads(card)
    edit(r, c)
    raw = json.dumps(r).encode()
    expect(label, check(raw, json.dumps(c).encode(), hashlib.sha256(raw).hexdigest()), reason)


def scaled(r, c):
    c["exposure"]["value"] /= 2
    for scenario in ("weak", "recovery"):
        for point in r[scenario]:
            point[2] /= 2


def reversed_period(r, c):
    r["sources"][0]["period"].reverse()


def placeholder(r, c):
    c.update(falsifier="none", settlement="unknown")


def revise(r, kind, released):
    row = r["sources"][kind]
    r["sources"].append(dict(row, id="revision", released=released, value=123))


expect("boundary values", check(register, card, digest))
expect("changed bytes", check(register + b" ", card, digest), "digest")
expect("missing lock", check(register, card, ""), "digest")
expect("duplicate field", check(register, b'{"a":0,"a":1}', digest), "duplicate")
expect("non-finite", check(register, b'{"a":NaN}', digest), "non-finite")
change("rescaled exposure", scaled, "unbound exposure")
change("backwards interval", reversed_period, "reversed")
change("empty test", placeholder, "placeholder")
change("masked actual", lambda r, c: c["units"].update(value=210), "unbound units")
change("zero base", lambda r, c: r["sources"][0].update(value=0), "unbound units")
change("zero denominator", lambda r, c: r["sources"][1].update(value=0), "unbound exposure")
change("wrong unit", lambda r, c: r["sources"][1].update(unit="days"), "wrong unit")
change("wrong scope", lambda r, c: r["sources"][0].update(scope="West"), "wrong scope")
change("overlap", lambda r, c: r.update(prior=r["target"]), "cutoff")
change("no zone", lambda r, c: r.update(cutoff="2032-04-17T12:00"), "timezone")
change("stale base", lambda r, c: revise(r, 0, "2031-06-01T00:00Z"), "unbound units")
change("stale exposure", lambda r, c: revise(r, 1, "2031-06-01T00:00Z"), "unbound exposure")
change("tie", lambda r, c: revise(r, 1, r["sources"][1]["released"]), "ambiguous")
change("revision at cutoff ignored", lambda r, c: revise(r, 1, "2032-04-19T20:00-04:00"), None)
change("late evidence", lambda r, c: r["sources"][2].update(released=r["cutoff"]), "survey")
change("duplicate ID", lambda r, c: r["sources"][1].update(id="rides"), "duplicate")
change("driver mismatch", lambda r, c: c["weak"][1].__setitem__(2, 511), "scenario")
change("impossible cancellations", lambda r, c: r["weak"][0].__setitem__(1, 200), "driver")
change("weak center", lambda r, c: r.update(thresholds=[-0.25, 0]), "center")
change("recovery center", lambda r, c: r.update(thresholds=[-0.1, 0.2]), "center")
change("overlapping tails", lambda r, c: r.update(thresholds=[-0.11, 0.05]), "tails")
change("dropped claim", lambda r, c: c["calls"].pop("trip rate"), "coverage")
change("unsettled", lambda r, c: c["calls"]["trip rate"].update(settlement="N/A"), "placeholder")
change("missing reference", lambda r, c: c["calls"]["trip rate"].pop("reference"), "reference")
change("wrong source", lambda r, c: c["calls"]["trip rate"].update(reference="rides"), "independent")
change("wrong metric", lambda r, c: r["sources"][2].update(supports=["trip rate"]), "independent")
change("same origin", lambda r, c: r["sources"][2].update(origin="example rental desk"), "independent")

for checksum, code in ((digest, 0), ("wrong", 2)):
    child = subprocess.run([sys.executable, "-I", "preflight.py", "register.json",
                            "card.json", checksum], capture_output=True, text=True)
    if child.returncode != code:
        raise ValueError(child)
    expect("CLI", json.loads(child.stdout), "digest" if code else None)
