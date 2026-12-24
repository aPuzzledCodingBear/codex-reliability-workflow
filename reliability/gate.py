#!/usr/bin/env python3
"""Fail-closed checks for guarded L2 work; read GATE.md for the trust boundary."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile

PASS, ERROR, HOLD = 0, 2, 3
DESIGN = ("intent", "feasibility")
AUDIT = ("coverage", "evidence")
STATES = {"PASS", "FAIL", "UNVERIFIED"}
KINDS = {"objective", "boundary", "exclusion", "premise", "criterion", "authorization"}


class Invalid(ValueError):
    pass


class Blocked(ValueError):
    pass


def require(ok, message):
    if not ok:
        raise Invalid(message)


def check(ok, message):
    if not ok:
        raise Blocked(message)


def record(value):
    require(isinstance(value, dict), "expected an object")
    return value


def items(value):
    require(isinstance(value, list), "expected a list")
    return value


def say(value):
    require(isinstance(value, str) and value.strip() and "\0" not in value,
            "expected nonempty text")
    require(value.strip().casefold() not in {"tbd", "todo", "n/a", "pending", "placeholder"},
            "placeholder is not a record")
    return value


def digest(value):
    require(isinstance(value, str) and re.fullmatch("[a-f0-9]{64}", value),
            "expected a lowercase SHA-256")
    return value


def sha(data):
    return hashlib.sha256(data).hexdigest()


def sha_file(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def manifest_digest(value):
    return sha(json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))


def decode(raw):
    def no_duplicates(pairs):
        obj = dict(pairs)
        require(len(pairs) == len(obj), "duplicate JSON key")
        return obj

    def no_constants(_):
        raise Invalid("nonfinite JSON number")

    return record(json.loads(raw, object_pairs_hook=no_duplicates, parse_constant=no_constants))


def read_path(root, relative):
    say(relative)
    parts = relative.split("/")
    require(not any(part in {"", ".", ".."} or "\\" in part for part in parts),
            "only normalized bundle-relative paths are allowed")
    path = root
    for part in parts:
        path /= part
        check(not path.is_symlink(), "symlink not allowed: " + relative)
    check(path.is_file(), "missing/nonregular file: " + relative)
    return path


def ref_path(root, ref):
    ref = record(ref)
    return read_path(root, ref["path"]), digest(ref["sha256"])


def checked_bytes(root, ref):
    path, expected = ref_path(root, ref)
    data = path.read_bytes()
    check(sha(data) == expected, "file digest mismatch: " + ref["path"])
    return data


def checked_json(root, ref):
    return decode(checked_bytes(root, ref))


def checked_file(root, ref):
    path, expected = ref_path(root, ref)
    check(sha_file(path) == expected, "file digest mismatch: " + ref["path"])
    return path


def same_keys(value, expected, label):
    check(set(record(value)) == set(expected), label + " coverage mismatch")
    return value


def distinct(value, label):
    value = [say(i) for i in items(value)]
    require(len(value) == len(set(value)), "duplicate " + label)
    return set(value)


def status(value):
    check(value in STATES, "missing/invalid decision")
    return value


def cite(sources, excerpt):
    excerpt = record(excerpt)
    source = say(excerpt["source"])
    quote = say(excerpt["quote"])
    check(source in sources and quote in sources[source],
          "source quote absent from exact original source")


def assess(root, lock_path, current, current_scope, current_revision, phase, report):
    check(lock_path.is_file() and not lock_path.is_symlink(), "trusted lock must be a regular file")
    check(not lock_path.resolve().is_relative_to(root), "trusted lock must be outside the mutable bundle")
    lock = decode(lock_path.read_bytes())
    require(type(lock["schema"]) is int and lock["schema"] == 1, "unsupported lock schema")
    check(digest(current) == digest(lock["current_intent_sha256"]) and
          say(current_scope) == say(lock["scope"]) and say(current_revision) == say(lock["revision"]),
          "lock superseded by current intent, scope or revision")
    contract = checked_json(root, lock["contract"])
    contract_hash = lock["contract"]["sha256"]
    plan = checked_json(root, lock["plan"])
    plan_hash = lock["plan"]["sha256"]
    check(contract["scope"] == lock["scope"] and contract["revision"] == lock["revision"] and
          plan["contract_sha256"] == contract_hash, "scope/revision/plan binding mismatch")
    say(lock["scope"])
    say(lock["revision"])
    current_source = say(contract["current_source"])
    source_manifest = record(contract["sources"])
    source_manifest_sha256 = manifest_digest(source_manifest)
    sources = {say(k): checked_bytes(root, r).decode("utf-8")
               for k, r in source_manifest.items()}
    check(current_source in sources and
          contract["sources"][current_source]["sha256"] == current,
          "current original request not anchored")
    contract_items = record(contract["items"])
    kinds = set()
    for identity, req in contract_items.items():
        say(identity)
        require(req["kind"] in KINDS, "unknown material item kind")
        kinds.add(req["kind"])
        say(req["statement"])
        cite(sources, req["anchor"])
        if req["kind"] in {"premise", "criterion"}:
            say(req["falsifier"])
        if req["kind"] == "criterion":
            say(req["threshold"])
            say(req["method"])
    check({"objective", "boundary", "premise", "criterion", "authorization"}.issubset(kinds),
          "contract lacks original objective, boundary, premise, criterion or authority")
    criterion_ids = {i for i, req in contract_items.items() if req["kind"] == "criterion"}
    targets = {k: distinct(contract_items[k]["targets"], "target ID") for k in criterion_ids}
    for key, covered in targets.items():
        check(key in covered and covered <= set(contract_items), "wrong frozen criterion targets: " + key)
    plan_map = same_keys(plan["coverage"], contract_items, "plan material item")
    for key, detail in plan_map.items():
        say(detail["how"])
        say(detail["limits"])
        covered = distinct(detail["criteria"], "criterion ID")
        required = {criterion for criterion, mapped in targets.items() if key in mapped}
        check(required and covered == required, "criterion substitution/missing/material target mismatch: " + key)
        if key in criterion_ids:
            check(key in covered, "substitution for original criterion: " + key)
    author_ids = {say(plan["author"]).strip().casefold(), say(plan["implementer"]).strip().casefold()}
    seen_receipts = set()

    def reviewer(row, reference, role, *, initial=False):
        check(row["role"] == role, "review role mismatch")
        identity = say(row["reviewer"]).strip().casefold()
        receipt = say(row["receipt"]).strip().casefold()
        check(receipt not in seen_receipts, "reused review receipt")
        check(identity not in author_ids, "reused/non-independent reviewer")
        seen_receipts.add(receipt)
        if not initial:
            check(row["contract_sha256"] == contract_hash and
                  row["plan_sha256"] == plan_hash, "stale review for " + role)
        return identity

    design_intakes = same_keys(lock["intakes"], DESIGN, "initial interpretations")
    design_reviews = same_keys(lock["design_reviews"], DESIGN, "design reviews")
    for role in DESIGN:
        original = checked_json(root, design_intakes[role])
        report_id = reviewer(original, design_intakes[role], role, initial=True)
        check(original["current_intent_sha256"] == current and
              original["source_manifest_sha256"] == source_manifest_sha256,
              "initial reading is not bound to all current original sources")
        check(status(original["status"]) == "PASS", "original intent unresolved: " + role)
        interpretations = record(original["interpretations"])
        check(interpretations, "missing independent initial reading")
        for key, item in interpretations.items():
            say(key)
            say(item["meaning"])
            require(item["kind"] in KINDS, "unknown initial material item kind")
            cite(sources, item["anchor"])
        review = checked_json(root, design_reviews[role])
        check(reviewer(review, design_reviews[role], role) == report_id,
              "comparison is not from original reviewer")
        author_ids.add(report_id)
        check(review["intake_sha256"] == design_intakes[role]["sha256"], "stale initial reading")
        mapping = same_keys(review["comparisons"], contract_items, "independent comparison")
        used = set()
        for key, item in mapping.items():
            ids = distinct(item["interpretations"], "initial item ID")
            check(ids and ids <= set(interpretations), "unanchored comparison: " + key)
            check(not used & ids, "one initial interpretation reused across material items: " + key)
            required_anchor = contract_items[key]["anchor"]
            for intake_id in ids:
                intake_item = interpretations[intake_id]
                original_anchor = intake_item["anchor"]
                check(intake_item["kind"] == contract_items[key]["kind"] and
                      required_anchor["source"] == original_anchor["source"] and
                      required_anchor["quote"] in original_anchor["quote"],
                      "initial meaning not anchored to this original material item: " + key)
            used.update(ids)
            say(item["reason"])
            check(status(item["status"]) == "PASS", "material disagreement: " + key)
        check(used == set(interpretations), "an original interpretation was omitted")
        check(status(review["status"]) == "PASS", "design review did not pass: " + role)

    say(plan["release_destination"])
    if phase == "design":
        design_entry(root, plan)
        return plan, None

    candidate = checked_file(root, lock["candidate"])
    candidate_hash = lock["candidate"]["sha256"]
    results = checked_json(root, lock["results"])
    check(results["candidate_sha256"] == candidate_hash and
          results["contract_sha256"] == contract_hash and
          results["plan_sha256"] == plan_hash, "stale release results")
    measured = same_keys(results["criteria"], criterion_ids, "release result")
    failures = []
    for key, observed in measured.items():
        result = status(observed["status"])
        report["counts"][result] += 1
        if result != "PASS":
            say(observed["reason"])
            failures.append(key)
            continue
        say(observed["result"])
        evidence = items(observed["evidence"])
        check(evidence, "no observed evidence for " + key)
        for entry in evidence:
            say(entry["locator"])
            check(checked_file(root, entry).stat().st_size > 0, "empty evidence for " + key)
    check(not failures, "release criteria not passed: " + ", ".join(sorted(failures)))

    audits = same_keys(lock["release_audits"], AUDIT, "release audits")
    for role in AUDIT:
        audit = checked_json(root, audits[role])
        author_ids.add(reviewer(audit, audits[role], role))
        check(audit["candidate_sha256"] == candidate_hash and
              audit["results_sha256"] == lock["results"]["sha256"], "audit not for exact release")
        assessed = same_keys(audit["criteria"], criterion_ids, "release audit criterion")
        for key, row in assessed.items():
            say(row["finding"])
            check(status(row["status"]) == "PASS", "unresolved audit: " + key)
        check(status(audit["status"]) == "PASS", "release audit did not pass: " + role)

    return plan, (candidate, candidate_hash)


def design_entry(root, plan):
    action = record(plan["execution"])
    check(action["interpreter"] == "gate-python" and
          digest(action["interpreter_sha256"]) == sha_file(Path(sys.executable).resolve()),
          "reviewed execution interpreter mismatch")
    working = say(action["cwd"])
    if working == ".":
        cwd = root
    else:
        # Reuse file checks; the working-directory marker also binds its path.
        marker = checked_file(root, action["cwd_marker"])
        check(marker.parent.relative_to(root).as_posix() == working, "working directory mismatch")
        cwd = marker.parent
    checked = items(action["inputs"])
    for entry in checked:
        checked_file(root, entry)
    script = checked_bytes(root, action["script"]).decode("utf-8")
    argv = [say(i) for i in items(action["argv"])]
    return cwd, script, argv


def run_design(root, plan):
    cwd, script, argv = design_entry(root, plan)
    # Python receives exactly the reviewed script bytes. Other tools/imports and
    # mutable dependencies remain ordinary trusted local execution, not sandboxed.
    return subprocess.run([sys.executable, "-I", "-B", "-c", script, *argv],
                          cwd=cwd, env={"PATH": os.defpath}, stdout=sys.stderr, check=False).returncode


def promote(plan, candidate, expected, destination):
    # An absolute destination is part of the reviewed private plan, not candidate data.
    allowed = Path(plan["release_destination"])
    check(allowed.is_absolute() and destination.is_absolute() and destination == allowed,
          "unreviewed release destination")
    check(not destination.exists() and not destination.is_symlink(), "release would overwrite")
    check(destination.parent.is_dir() and destination.parent.resolve() == destination.parent,
          "release destination parent must exist and must not traverse symlinks")
    fd, name = tempfile.mkstemp(prefix=".reliability-release-", dir=destination.parent)
    try:
        with os.fdopen(fd, "wb") as output, candidate.open("rb") as source:
            shutil.copyfileobj(source, output)
            output.flush()
            os.fsync(output.fileno())
        frozen = Path(name)
        check(sha_file(frozen) == expected, "candidate changed before promotion")
        # Atomic publish without clobber, including a racer creating the destination.
        try:
            os.link(frozen, destination)
        except FileExistsError as exc:
            raise Blocked("release would overwrite") from exc
    finally:
        Path(name).unlink()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "run-design", "promote"))
    parser.add_argument("--phase", choices=("design", "release"))
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--lock", type=Path, required=True)
    parser.add_argument("--current-intent-sha256", required=True)
    parser.add_argument("--current-scope", required=True)
    parser.add_argument("--current-revision", required=True)
    parser.add_argument("--destination", type=Path)
    args = parser.parse_args(argv)
    if (args.action == "check") != bool(args.phase) or (args.action == "promote") != bool(args.destination):
        parser.error("check requires --phase; promote requires --destination")
    phase = args.phase or ("design" if args.action == "run-design" else "release")
    out = {"decision": "HOLD", "operation": args.action, "phase": phase,
           "counts": {k: 0 for k in sorted(STATES)}}
    try:
        root = args.bundle.resolve(strict=True)
        require(root.is_dir(), "bundle must be a directory")
        plan, bound = assess(root, args.lock, args.current_intent_sha256,
                             args.current_scope, args.current_revision, phase, out)
        if args.action == "promote":
            promote(plan, *bound, args.destination)
        if args.action == "run-design":
            code = run_design(root, plan)
            if code:
                out["command_exit"] = code
                raise Blocked("reviewed execution command failed")
        out["decision"] = "PASS"
        result = PASS
    except Blocked as exc:
        out["reason"] = str(exc)
        result = HOLD
    except (KeyError, Invalid, ValueError, TypeError, OSError) as exc:
        out["decision"] = "ERROR"
        out["reason"] = str(exc)
        result = ERROR
    print(json.dumps(out, ensure_ascii=False, sort_keys=True))
    return result


if __name__ == "__main__":
    sys.exit(main())
