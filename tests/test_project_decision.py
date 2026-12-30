from pathlib import Path
import runpy
import unittest

ROOT = Path(__file__).resolve().parents[1]
decide = runpy.run_path(str(ROOT / "examples/project-decision/decision.py"))["decide"]


class ProjectDecisionTests(unittest.TestCase):
    def setUp(self):
        self.basis = dict(criterion="reconcile every row", evidence="sample-2", current=True)

    def test_probe_closure_leaves_project_open(self):
        self.assertEqual(decide("close_probe", **self.basis)[0], "CHECK")
        self.assertEqual(decide("complete", **self.basis)[0], "REPAIR")

    def test_proxy_and_unchanged_gap_cannot_expand(self):
        for direct, improved in ((False, True), (True, False), ("yes", True)):
            self.assertEqual(decide("expand", **self.basis, direct=direct,
                                    improved=improved)[0], "REPAIR")

    def test_stale_evidence_cannot_close(self):
        self.basis["current"] = False
        self.assertEqual(decide("complete", **self.basis, direct=True, covered=True)[0], "REPAIR")

    def test_bounded_diagnostic(self):
        args = dict(self.basis, bounded=True, discriminator="compare missing IDs")
        self.assertEqual(decide("diagnose", **args)[0], "REPAIR")
        self.assertEqual(decide("diagnose", **args, budget_stop="one sample")[0], "CHECK")

    def test_user_stop_precedes_evidence(self):
        for action in ("user_stop", "user_close"):
            self.assertEqual(decide(action)[0], "STOPPED")

    def test_eligible_decisions_still_need_existing_controls(self):
        self.assertEqual(decide("expand", **self.basis, direct=True, improved=True)[0], "CHECK")
        self.assertEqual(decide("complete", **self.basis, direct=True, covered=True)[0], "CHECK")
