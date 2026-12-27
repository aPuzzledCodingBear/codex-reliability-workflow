"""Handwritten synthetic anchor, clean path plus one-field mutations."""
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from check import check

def fixture():
    def row(i, metric, value, unit, source="release-A"):
        return dict(id=i, entity="Example issuer", period="2024Q2", basis="calendar-quarter",
                    metric=metric, source=source, coordinate="table 1/r "+metric,
                    header="2024Q3|2024Q2", column="1", unit=unit,
                    published="2024-10-17", version="first release", value=value,
                    scope="consolidated")
    E = dict(id="e1", state="corrected", source="notice-A", coordinate="item 2",
             published="2024-09-01", version="first release",
             reason="old date was record date; issuer release confirms date")
    return dict(cutoff="2024-10-31", rows=[row("n","profit","20","currency bn"),
        row("d","revenue","80","currency bn"), row("r","margin","25.0","percent"),
        row("n2","profit","20","currency bn","release-B")], evidence=[E],
        ratios=[dict(id="r", numerator="n", denominator="d", precision="0.1")])
# Clean independent hand-written transfer, not generated from expected.
CLEAN = {"rows":[
 {"id":"n","entity":"Example issuer","period":"2024Q2","basis":"calendar-quarter","metric":"profit","source":"release-A","coordinate":"table 1/r profit","header":"2024Q3|2024Q2","column":"1","unit":"currency bn","published":"2024-10-17","version":"first release","value":"20","scope":"consolidated"},
 {"id":"d","entity":"Example issuer","period":"2024Q2","basis":"calendar-quarter","metric":"revenue","source":"release-A","coordinate":"table 1/r revenue","header":"2024Q3|2024Q2","column":"1","unit":"currency bn","published":"2024-10-17","version":"first release","value":"80","scope":"consolidated"},
 {"id":"r","entity":"Example issuer","period":"2024Q2","basis":"calendar-quarter","metric":"margin","source":"release-A","coordinate":"table 1/r margin","header":"2024Q3|2024Q2","column":"1","unit":"percent","published":"2024-10-17","version":"first release","value":"25.0","scope":"consolidated"},
 {"id":"n2","entity":"Example issuer","period":"2024Q2","basis":"calendar-quarter","metric":"profit","source":"release-B","coordinate":"table 1/r profit","header":"2024Q3|2024Q2","column":"1","unit":"currency bn","published":"2024-10-17","version":"first release","value":"20","scope":"consolidated"}],
 "evidence":[{"id":"e1","state":"corrected","source":"notice-A","coordinate":"item 2","published":"2024-09-01","version":"first release","reason":"old date was record date; issuer release confirms date"}]}
class Handoff(unittest.TestCase):
    def run_case(self, label, actual, should_hold):
        t=time.perf_counter(); errors=check(fixture(),actual)
        elapsed=(time.perf_counter()-t)*1000
        print(f"{label}\t{'HOLD' if errors else 'PASS'}\t{elapsed:.3f}ms\t{' ; '.join(errors)}")
        self.assertEqual(bool(errors),should_hold)
    def test_clean(self):
        self.run_case("clean + distinct source corroboration + approved correction", CLEAN,False)
    def test_mutations(self):
        for field,value in [("header",""),("column","0"),("period","2024Q3"),
            ("unit","currency million"),("published","2024-11-01"),("entity","Different issuer"),
            ("basis","fiscal-quarter"),("coordinate","other table"),("version","restated"),
            ("value","21"),("value",""),("scope","segment")]:
            with self.subTest(field=field,value=value):
                actual=copy.deepcopy(CLEAN); actual["rows"][0][field]=value
                self.run_case(field+"="+value,actual,True)
    def test_evidence(self):
        for field,value in [("state","UNKNOWN"),("state","not_applicable"),
                            ("source","unverified-source"),("reason","")]:
            actual=copy.deepcopy(CLEAN); actual["evidence"][0][field]=value
            self.run_case("evidence "+field+"="+value,actual,True)
        actual=copy.deepcopy(CLEAN); actual["evidence"].clear()
        self.run_case("evidence dropped",actual,True)
    def test_duplicate(self):
        actual=copy.deepcopy(CLEAN); actual["rows"].append(actual["rows"][0])
        self.run_case("duplicate ID",actual,True)
    def test_self_hash(self):
        actual=copy.deepcopy(CLEAN); actual["rows"][0]["value"]="21"
        with tempfile.TemporaryDirectory() as tmp:
            e,a=(Path(tmp)/x for x in ("expected","observed"))
            e.write_text(json.dumps(fixture())); a.write_text(json.dumps(actual))
            h=hashlib.sha256(e.read_bytes()).hexdigest()
            actual["self_sha256"]=hashlib.sha256(a.read_bytes()).hexdigest()
            a.write_text(json.dumps(actual))
            t=time.perf_counter()
            result=subprocess.run([sys.executable,str(Path(__file__).with_name("check.py")),
                str(e),str(a),"--expected-sha256",h],capture_output=True,text=True)
            print(f"self hash but wrong value\t{result.returncode}\t{(time.perf_counter()-t)*1000:.3f}ms\t{result.stdout.strip()}")
            self.assertEqual(result.returncode,3)

if __name__=="__main__": unittest.main()
