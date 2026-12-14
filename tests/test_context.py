import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import fv


def sample():
    return {"schema":"drk-review/1", "rows":[
        {"id":"E1", "source_id":"P1", "title":"가상 자료", "sha256":"a"*64,
         "field":"계약액", "value":"계약액은 3억원이다.", "review":"edit", "match":"matched",
         "locators":[{"page":2, "quote":"계약액 3억원"}]}]}


class TestContext(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.source = Path(folder.name)/"input.json"
        self.output = Path(folder.name)/"out.json"
        self.args = SimpleNamespace(input=str(self.source), output=str(self.output))

    def test_import(self):
        self.source.write_text(json.dumps(sample()))
        fv.cmd_import_review(self.args)
        ledger = fv.load(self.output)
        claim = ledger["claims"][0]
        self.assertEqual(claim["verdict"], "PENDING")
        self.assertEqual(claim["matrix"]["id"], "E1")
        self.assertIn("미검색", fv.render_md(ledger))
        self.assertTrue(any(x[0]=="필수" for x in fv.check_ledger(ledger,final=True)))
        with self.assertRaises(FileExistsError):
            fv.cmd_import_review(self.args)

    def test_bad_rows(self):
        for changes in [{"match":"unmatched"}, {"review":"hold"}, {"locators":[]}, {"sha256":"X"}]:
            data = sample()
            data["rows"][0].update(changes)
            self.source.write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                fv.cmd_import_review(self.args)

    def test_relation_and_counter(self):
        claim = {"critical":True, "verdict":"VERIFIED",
                 "checks":[{"relation":"support","evidence_status":"SUPPORTS"}],
                 "counter":{"status":"not_found_in_scope","query":"반대 결과","scope":"가상 표","limits":"1개 표"}}
        self.assertFalse(list(fv.context_issues(claim,{},True)))
        for status in ("blocked","pending","found"):
            claim["counter"]["status"]=status
            self.assertTrue(list(fv.context_issues(claim,{},True)))
        claim["counter"]["status"]="not_found_in_scope"
        for relation in ("method","oppose","background","uncertain"):
            claim["checks"][0]["relation"] = relation
            self.assertTrue(list(fv.context_issues(claim,{},True)))
