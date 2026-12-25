"""Synthetic, offline integration tests of the public CLI (no private project data)."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def manifest_digest(value):
    data = json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def put(base, path, data):
    target = base / path
    if not isinstance(data, bytes):
        data = (json.dumps(data, ensure_ascii=False, sort_keys=True) + "\n").encode()
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    return {"path": path, "sha256": hashlib.sha256(data).hexdigest()}


class Bundle:
    def __init__(self, parent):
        self.parent = Path(parent)
        self.root = self.parent / "candidate-bundle"
        self.file = self.parent / "authority-lock.json"
        self.destination = self.parent / "released-report.bin"
        self.launch_marker = self.root / "started.txt"
        original = ("Make the restored export readable by reconnecting under load.\n"
                    "Keep the original record order; do not publish live data.\n"
                    "Use the offline test setup and stage one local reviewed file.\n")
        self.original = put(self.root, "original.txt", original.encode())
        self.current = self.original["sha256"]
        self.anchors = [{"source": "U1", "quote": q} for q in original.splitlines()]
        self.contract = {
            "scope": "fictional-export-offline",
            "revision": "v1",
            "current_source": "U1",
            "sources": {"U1": self.original},
            "items": {
                "GOAL": {"kind": "objective", "statement": "Reconnection under load works", "anchor": self.anchors[0]},
                "ORDER": {"kind": "boundary", "statement": "Preserve record order", "anchor": self.anchors[1]},
                "NO-LIVE": {"kind": "exclusion", "statement": "Never publish live data", "anchor": self.anchors[1]},
                "P1": {"kind": "premise", "statement": "Offline load is representative",
                       "falsifier": "Restore stalls on reconnect with ordered replay", "anchor": self.anchors[0]},
                "C1": {"kind": "criterion", "statement": "Full ordered restore after reconnect",
                       "method": "Replay interruption during 100 synthetic records",
                       "threshold": "100/100 unique records in original order after one reconnect",
                       "falsifier": "A lost, reordered, or repeated record",
                       "targets": ["GOAL", "ORDER", "P1", "C1"], "anchor": self.anchors[0]},
                "C2": {"kind": "criterion", "statement": "Stage only one local synthetic export",
                       "method": "Record offline filesystem effects and network attempts",
                       "threshold": "One local output; zero network attempts",
                       "falsifier": "External transmission or an extra output",
                       "targets": ["NO-LIVE", "A1", "C2"], "anchor": self.anchors[1]},
                "A1": {"kind": "authorization", "statement": "Stage one reviewed local file",
                       "anchor": self.anchors[2]},
            },
        }
        self.contract_ref = put(self.root, "contract.json", self.contract)
        script = put(self.root, "entry.py", b"import pathlib, sys\npathlib.Path(sys.argv[1]).write_text('started')\n")
        self.plan = {
            "contract_sha256": self.contract_ref["sha256"],
            "author": "planner",
            "implementer": "builder",
            "release_destination": str(self.destination),
            "coverage": {k: {"how": ("Measure offline I/O effects" if k in {"A1", "C2", "NO-LIVE"}
                                    else "Demonstrate full restore under interrupted load"),
                              "limits": "Shows offline behavior, not production availability.",
                              "criteria": ["C2" if k in {"A1", "C2", "NO-LIVE"} else "C1"]}
                         for k in self.contract["items"]},
            "execution": {"interpreter": "gate-python",
                          "interpreter_sha256": hashlib.sha256(Path(sys.executable).read_bytes()).hexdigest(),
                          "cwd": ".", "script": script,
                          "argv": ["started.txt"], "inputs": [self.original]},
        }
        # Deliberately synthetic files exercise admission and binding, not real engineering outcomes.
        self.route_source = put(self.root, "route/source.txt", b"SYNTHETIC fixture: ordered replay is the existing method.\n")
        self.route_trial = put(self.root, "route/trial.txt", b"SYNTHETIC fixture: ordered=100 unique=100\n")
        self.plan["route_evidence"] = {
            "kind": "research", "scope": self.contract["scope"], "revision": "v1",
            "purpose": "Evaluate ordered reconnection", "gap": "Synthetic uncertainty",
            "selected_route": "Existing ordered replay", "why_simplest": "No new mechanism",
            "bounded_action": "One offline synthetic check", "budget_stop": "One invocation",
            "stage": "research", "method_and_falsifier": "Check order; a reorder disproves it",
            "references": [{**self.route_source, "kind": "primary-source",
                            "locator": "synthetic source fixture", "relevance": "method"}],
        }
        self.plan_ref = put(self.root, "plan.json", self.plan)
        self.intakes = {}
        self.designs = {}
        self.lock = {"schema": 1, "current_intent_sha256": self.current, "scope": self.contract["scope"],
                     "revision": "v1", "contract": self.contract_ref, "plan": self.plan_ref,
                     "intakes": {}, "design_reviews": {}, "release_audits": {},
                     "route_kind": "research",
                     "route_evidence_sha256": manifest_digest(self.plan["route_evidence"])}
        for role in ("intent", "feasibility"):
            intake = {"role": role, "reviewer": f"{role}-assessor", "receipt": f"{role}-first-read",
                      "status": "PASS", "current_intent_sha256": self.current,
                      "source_manifest_sha256": manifest_digest(self.contract["sources"]),
                      "interpretations": {f"{role}-{k}": {"meaning": v["statement"], "anchor": v["anchor"], "kind": v["kind"]}
                                          for k, v in self.contract["items"].items()}}
            self.intakes[role] = intake
            initial = put(self.root, f"reviews/{role}-intake.json", intake)
            self.lock["intakes"][role] = initial
            review = {"role": role, "reviewer": intake["reviewer"], "receipt": f"{role}-comparison",
                      "intake_sha256": initial["sha256"], "contract_sha256": self.contract_ref["sha256"],
                      "plan_sha256": self.plan_ref["sha256"], "status": "PASS",
                      "route_check": {"status": "PASS", "kind": "research",
                                      "evidence_sha256": self.lock["route_evidence_sha256"],
                                      "finding": "Synthetic route fixture, not actual engineering evidence."},
                      "comparisons": {k: {"interpretations": [f"{role}-{k}"], "status": "PASS",
                                          "reason": "Plan tests interrupted ordered replay, not a ping alone."}
                                      for k in self.contract["items"]}}
            self.designs[role] = review
            self.lock["design_reviews"][role] = put(self.root, f"reviews/{role}-design.json", review)

        self.candidate = put(self.root, "export.bin", b"reviewed synthetic report")
        self.log = put(self.root, "reports/reconnect-test.txt", b"input=100 ordered=100 unique=100 reconnects=1\n")
        self.io_log = put(self.root, "reports/io-audit.txt", b"network_attempts=0 local_outputs=1\n")
        self.results = {"candidate_sha256": self.candidate["sha256"], "contract_sha256": self.contract_ref["sha256"],
                        "plan_sha256": self.plan_ref["sha256"],
                        "criteria": {"C1": {"status": "PASS", "result": "100/100 ordered and unique",
                                            "evidence": [{**self.log, "locator": "line 1: actual counts"}]},
                                     "C2": {"status": "PASS", "result": "One local output; no network",
                                            "evidence": [{**self.io_log, "locator": "line 1: offline trace"}]}}}
        self.lock["candidate"] = self.candidate
        self.lock["results"] = put(self.root, "results.json", self.results)
        self.audits = {}
        for role in ("coverage", "evidence"):
            audit = {"role": role, "reviewer": f"{role}-auditor", "receipt": f"actual-{role}-receipt",
                     "candidate_sha256": self.candidate["sha256"], "results_sha256": self.lock["results"]["sha256"],
                     "contract_sha256": self.contract_ref["sha256"], "plan_sha256": self.plan_ref["sha256"],
                     "status": "PASS",
                     "criteria": {"C1": {"status": "PASS", "finding": "Replay trace reports all 100 in order."},
                                  "C2": {"status": "PASS", "finding": "Trace shows no network and one output."}}}
            self.audits[role] = audit
            self.lock["release_audits"][role] = put(self.root, f"reviews/{role}.json", audit)

    def rebind_route(self, kind, **fields):
        evidence = self.plan["route_evidence"]
        evidence.update(kind=kind, **fields)
        self.lock["route_kind"] = kind
        self.lock["route_evidence_sha256"] = manifest_digest(evidence)
        self.lock["plan"] = put(self.root, "plan.json", self.plan)
        for role, review in self.designs.items():
            review["plan_sha256"] = self.lock["plan"]["sha256"]
            review["route_check"].update(kind=kind, evidence_sha256=self.lock["route_evidence_sha256"])
            self.lock["design_reviews"][role] = put(self.root, f"reviews/{role}-design.json", review)

    def trial_ref(self):
        return {**self.route_trial, "kind": "raw-trial", "locator": "synthetic trace", "relevance": "mechanism test"}

    def cli(self, action, phase=None, *, gate=ROOT / "reliability/gate.py", current=None, lock=None,
            destination=None, current_revision=None, current_scope=None, lock_mode=0o600):
        put(self.parent, self.file.name, self.lock)
        self.file.chmod(lock_mode)
        cmd = [sys.executable, "-B", str(gate), action, "--bundle", str(self.root),
               "--lock", str(lock or self.file), "--current-intent-sha256", current or self.current,
               "--current-scope", current_scope or self.contract["scope"],
               "--current-revision", current_revision or self.contract["revision"]]
        if phase:
            cmd.extend(["--phase", phase])
        if action == "promote":
            cmd.extend(["--destination", str(destination or self.destination)])
        completed = subprocess.run(cmd, check=False, capture_output=True, text=True)
        if completed.stderr:
            raise AssertionError(completed.stderr)
        return completed.returncode, json.loads(completed.stdout)


class GateTests(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.b = Bundle(Path(td.name).resolve())

    def assertDecision(self, actual, code=3, contains=None):
        got, report = actual
        self.assertEqual(got, code, report)
        if contains:
            self.assertIn(contains, report["reason"])
        return report

    def test_positive_design_and_exact_promotion(self):
        self.assertDecision(self.b.cli("check", "design"), 0)
        self.assertFalse(self.b.launch_marker.exists())
        self.assertDecision(self.b.cli("run-design"), 0)
        self.assertEqual(self.b.launch_marker.read_text(), "started")
        report = self.assertDecision(self.b.cli("promote"), 0)
        self.assertEqual(report["counts"]["PASS"], 2)
        self.assertEqual(hashlib.sha256(self.b.destination.read_bytes()).hexdigest(), self.b.candidate["sha256"])

    def test_no_launch_on_real_semantic_disagreement_even_with_valid_receipts(self):
        review = self.b.designs["intent"]
        review["comparisons"]["GOAL"].update(status="FAIL", reason="Plan checks endpoint ping, not ordered reconnect.")
        self.b.lock["design_reviews"]["intent"] = put(self.b.root, "reviews/intent-design.json", review)
        self.assertDecision(self.b.cli("run-design"), contains="material disagreement")
        self.assertFalse(self.b.launch_marker.exists())

    def test_same_thin_initial_read_cannot_be_reused_for_all_material_items(self):
        for role, intake in self.b.intakes.items():
            goal_id = f"{role}-GOAL"
            intake["interpretations"] = {goal_id: intake["interpretations"][goal_id]}
            ref = put(self.b.root, f"reviews/{role}-intake.json", intake)
            self.b.lock["intakes"][role] = ref
            review = self.b.designs[role]
            review["intake_sha256"] = ref["sha256"]
            for item in review["comparisons"].values():
                item["interpretations"] = [goal_id]
            self.b.lock["design_reviews"][role] = put(self.b.root, f"reviews/{role}-design.json", review)
        for action in ("run-design", "promote"):
            self.assertDecision(self.b.cli(action), contains="initial meaning not anchored")
        self.assertFalse(self.b.launch_marker.exists())
        self.assertFalse(self.b.destination.exists())

    def test_old_sources_changed_while_latest_excerpt_remains_the_same(self):
        self.b.contract["sources"]["ORIGINAL"] = put(self.b.root, "earlier.txt", b"New older goal wording")
        contract = put(self.b.root, "contract.json", self.b.contract)
        self.b.lock["contract"] = contract
        self.b.plan["contract_sha256"] = contract["sha256"]
        self.b.lock["plan"] = put(self.b.root, "plan.json", self.b.plan)
        self.assertDecision(self.b.cli("run-design"), contains="all current original sources")
        self.assertFalse(self.b.launch_marker.exists())

    def test_proxy_mapping_cannot_cover_nonreciprocal_boundaries(self):
        self.b.plan["coverage"]["NO-LIVE"]["criteria"] = ["C1"]
        self.b.lock["plan"] = put(self.b.root, "plan.json", self.b.plan)
        self.assertDecision(self.b.cli("run-design"), contains="material target mismatch")
        self.assertFalse(self.b.launch_marker.exists())

    def test_legitimate_proxy_does_not_substitute(self):
        self.b.plan["coverage"].pop("ORDER")
        self.b.lock["plan"] = put(self.b.root, "plan.json", self.b.plan)
        self.assertDecision(self.b.cli("run-design"), contains="plan material item coverage mismatch")
        self.assertFalse(self.b.launch_marker.exists())

    def test_superseded_authority_never_runs_or_releases(self):
        for action in ("run-design", "promote"):
            self.assertDecision(self.b.cli(action, current="b" * 64), contains="superseded")
        self.assertDecision(self.b.cli("run-design", current_revision="v2"), contains="superseded")
        self.assertDecision(self.b.cli("promote", current_scope="unrelated"), contains="superseded")
        self.assertFalse(self.b.launch_marker.exists())
        self.assertFalse(self.b.destination.exists())

    def test_changed_original_bytes(self):
        (self.b.root / "original.txt").write_text("Allow posting live data.")
        self.assertDecision(self.b.cli("run-design"), contains="file digest mismatch")
        self.assertFalse(self.b.launch_marker.exists())

    def test_changed_measured_result_blocks_freshly_rehashed_but_stale_audits(self):
        self.b.results["criteria"]["C1"]["result"] = "Different trace with 100 records"
        self.b.lock["results"] = put(self.b.root, "results.json", self.b.results)
        self.assertDecision(self.b.cli("promote"), contains="audit not for exact release")
        self.assertFalse(self.b.destination.exists())

    def test_changed_reviewed_script(self):
        (self.b.root / "entry.py").write_text("raise RuntimeError('should not launch')")
        self.assertDecision(self.b.cli("run-design"), contains="file digest mismatch: entry.py")
        self.assertFalse(self.b.launch_marker.exists())

    def test_changed_plan_even_if_rehashed_invalidates_design(self):
        self.b.plan["execution"]["argv"] = ["new-scope.txt"]
        self.b.lock["plan"] = put(self.b.root, "plan.json", self.b.plan)
        self.assertDecision(self.b.cli("run-design"), contains="stale review")
        self.assertFalse((self.b.root / "new-scope.txt").exists())

    def test_source_quote_must_be_original_words(self):
        self.b.intakes["intent"]["interpretations"]["intent-GOAL"]["anchor"]["quote"] = "Ping is enough."
        self.b.lock["intakes"]["intent"] = put(self.b.root, "reviews/intent-intake.json", self.b.intakes["intent"])
        self.assertDecision(self.b.cli("run-design"), contains="quote absent")

    def test_release_cannot_reuse_implementer_or_review_receipt(self):
        for field, value, reason in (("reviewer", " BUILDER ", "non-independent"),
                                     ("receipt", "intent-comparison", "reused review receipt")):
            with self.subTest(field=field):
                audit = {**self.b.audits["coverage"], field: value}
                self.b.lock["release_audits"]["coverage"] = put(self.b.root, "reviews/coverage.json", audit)
                self.assertDecision(self.b.cli("promote"), contains=reason)
                self.assertFalse(self.b.destination.exists())

    def test_evidence_digest_and_locator(self):
        (self.b.root / self.b.log["path"]).write_text("not the signed-off result")
        self.assertDecision(self.b.cli("promote"), contains="digest mismatch")
        self.assertFalse(self.b.destination.exists())

    def test_negative_result_states_even_with_otherwise_valid_review(self):
        for bad in ("FAIL", "UNVERIFIED"):
            with self.subTest(bad=bad):
                self.b.results["criteria"]["C1"] = {"status": bad, "reason": "Only a ping is available"}
                self.b.lock["results"] = put(self.b.root, "results.json", self.b.results)
                report = self.assertDecision(self.b.cli("promote"), contains="criteria not passed")
                self.assertEqual(report["counts"][bad], 1)
                self.assertFalse(self.b.destination.exists())

    def test_missing_release_evidence_not_a_pass(self):
        self.b.results["criteria"]["C1"]["evidence"] = []
        self.b.lock["results"] = put(self.b.root, "results.json", self.b.results)
        self.assertDecision(self.b.cli("promote"), contains="no observed evidence")

    def test_stale_candidate_and_no_overwrite(self):
        artifact = self.b.root / self.b.candidate["path"]
        artifact.write_bytes(b"stale or mutated candidate")
        self.assertDecision(self.b.cli("promote"), contains="file digest mismatch")
        artifact.write_bytes(b"reviewed synthetic report")
        self.b.destination.write_bytes(b"prior existing delivery")
        self.assertDecision(self.b.cli("promote"), contains="overwrite")
        self.assertEqual(self.b.destination.read_bytes(), b"prior existing delivery")

    def test_unreviewed_destination_and_symlinked_candidate_are_rejected(self):
        other = self.b.parent / "unauthorized"
        self.assertDecision(self.b.cli("promote", destination=other), contains="unreviewed")
        self.assertFalse(other.exists())
        artifact = self.b.root / self.b.candidate["path"]
        moved = self.b.parent / "outside.bin"
        artifact.rename(moved)
        artifact.symlink_to(moved)
        self.assertDecision(self.b.cli("promote"), contains="symlink")

    def test_path_traversal_and_duplicate_json_rejected(self):
        self.b.lock["contract"]["path"] = "../contract.json"
        self.assertDecision(self.b.cli("check", "design"), 2, "normalized")
        self.b.lock["contract"] = put(self.b.root, "contract.json", b'{"x": 1, "x": 2}')
        self.assertDecision(self.b.cli("check", "design"), 2, "duplicate JSON key")

    def test_lock_is_outside_mutable_bundle(self):
        wrong_path = self.b.root / "authority-lock.json"
        put(self.b.root, wrong_path.name, self.b.lock)
        wrong_path.chmod(0o600)
        self.assertDecision(self.b.cli("check", "design", lock=wrong_path), contains="outside")

    def test_route_old_lock_and_broad_permissions_block(self):
        self.assertDecision(self.b.cli("check", "design", lock_mode=0o644), contains="owner-only")
        del self.b.lock["route_kind"]
        self.assertDecision(self.b.cli("check", "design"), contains="missing root-owned route_kind")

    def test_route_source_hash_and_review_binding(self):
        (self.b.root / self.b.route_source["path"]).write_text("Changed source")
        self.assertDecision(self.b.cli("check", "design"), contains="digest mismatch")
        (self.b.root / self.b.route_source["path"]).write_bytes(b"SYNTHETIC fixture: ordered replay is the existing method.\n")
        self.b.designs["intent"]["route_check"]["evidence_sha256"] = "a" * 64
        self.b.lock["design_reviews"]["intent"] = put(self.b.root, "reviews/intent-design.json", self.b.designs["intent"])
        self.assertDecision(self.b.cli("check", "design"), contains="independently assess exact route evidence")

    def test_route_probe_never_releases(self):
        self.b.rebind_route("existing-probe", stage="probe-only", prior_probe_status="none")
        self.assertDecision(self.b.cli("check", "design"), contains="stable probe ID")
        self.b.lock["probe_id"] = "a" * 64
        self.assertDecision(self.b.cli("check", "design"), 0)
        self.assertDecision(self.b.cli("promote"), contains="probe-only route cannot release")
        self.assertFalse(self.b.destination.exists())
        self.b.rebind_route("existing-probe", prior_probe_status="already-run")
        self.assertDecision(self.b.cli("check", "design"), contains="repeated probe")

    def test_route_reuse_requires_adjudicated_trial_pass(self):
        refs = self.b.plan["route_evidence"]["references"] + [self.b.trial_ref()]
        self.b.rebind_route("reuse-validated", stage="validated-route", references=refs, trial_outcome="FAIL", trial_limits="Synthetic fixture only")
        self.assertDecision(self.b.cli("check", "design"), contains="failed trial")
        self.b.rebind_route("reuse-validated", trial_outcome="PASS")
        self.assertDecision(self.b.cli("check", "design"), contains="missing root adjudication")
        self.b.lock["trial_adjudication"] = {"outcome":"PASS", "raw_trial_sha256": self.b.route_trial["sha256"],
                                             "prior_scope":"synthetic earlier test", "semantic_outcome":"synthetic ordered replay",
                                             "limits":"Synthetic fixture only"}
        self.assertDecision(self.b.cli("check", "design"), 0)
        self.b.rebind_route("reuse-validated", scope="changed")
        self.assertDecision(self.b.cli("check", "design"), contains="scope/revision")

    def test_route_custom_probe_requires_real_counterevidence_binding(self):
        refs = self.b.plan["route_evidence"]["references"] + [self.b.trial_ref()]
        self.b.rebind_route("custom-probe", stage="probe-only", prior_probe_status="none", references=refs,
                            existing_outcome="FAIL", existing_counterevidence="Synthetic failed comparator",
                            trial_limits="Synthetic fixture only")
        self.b.lock["probe_id"] = "b" * 64
        self.assertDecision(self.b.cli("check", "design"), contains="missing root adjudication")
        self.b.lock["trial_adjudication"] = {"outcome":"FAIL", "raw_trial_sha256": self.b.route_trial["sha256"],
                                             "prior_scope":"synthetic earlier test", "semantic_outcome":"synthetic counterexample",
                                             "limits":"Synthetic fixture only"}
        self.assertDecision(self.b.cli("check", "design"), 0)
        self.assertDecision(self.b.cli("promote"), contains="probe-only route cannot release")

    def test_route_technical_fix_bound_to_parent_and_not_release(self):
        old_plan = put(self.b.root, "route/parent-plan.json", self.b.plan)
        old_lock = put(self.b.root, "route/parent-lock.json", {"plan": old_plan, "scope": self.b.lock["scope"]})
        refs = [{**old_plan, "kind":"prior-reviewed-plan", "locator":"synthetic reviewed plan", "relevance":"parent"},
                {**old_lock, "kind":"prior-lock", "locator":"synthetic parent lock", "relevance":"parent"},
                self.b.trial_ref()]
        self.b.rebind_route("technical-fix", stage="within-reviewed-route", references=refs,
                            same_constraints=True, observed_defect="Synthetic observed defect")
        self.assertDecision(self.b.cli("check", "design"), contains="bound parent lock")
        self.b.lock["parent_route"] = {"plan_sha256":old_plan["sha256"], "lock_sha256":old_lock["sha256"], "scope":self.b.lock["scope"]}
        self.assertDecision(self.b.cli("check", "design"), 0)
        self.assertDecision(self.b.cli("promote"), contains="probe-only route cannot release")
        self.assertFalse(self.b.destination.exists())

    def test_installed_entrypoint(self):
        target = self.b.parent / "test-codex-home"
        subprocess.run([sys.executable, "-B", str(ROOT / "install.py"), "--policy-only",
                        "--target", str(target)], check=True, capture_output=True)
        self.assertDecision(self.b.cli("check", "release", gate=target / "reliability/gate.py"), 0)
        self.assertFalse((target / "config.toml").exists())
        self.assertIn("gate.py", (target / "AGENTS.md").read_text())


if __name__ == "__main__":
    unittest.main()
