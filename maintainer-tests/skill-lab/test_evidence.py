"""Evidence comparison tests: truthful gating, not report formatting."""
import contextlib
import copy
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[2] / "plugins/skill-lab/scripts/evidence.py"
SPEC = importlib.util.spec_from_file_location("evidence", SCRIPT)
evidence = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(evidence)


def summary():
    return dict(schema_version=1, **{k: {"id": k + "-v1"} for k in
                ("skill", "suite", "evaluator", "executor", "optimizer")},
                raw_evidence=["native.json"], complete=True,
                cases=[dict(id="a", score=1., required_failures=[], skipped=False),
                       dict(id="b", score=.5, required_failures=[], skipped=False)])


class EvidenceTests(unittest.TestCase):
    def test_equal_and_improved(self):
        old, new = summary(), summary()
        self.assertEqual(evidence.compare(old, new)[0], 0)
        new["skill"]["id"] = "v2"
        new["cases"][1]["score"] = 1.
        self.assertEqual(evidence.compare(old, new)[0], 0)

    def test_drop(self):
        old, new = summary(), summary()
        new["cases"][0]["score"] = .7
        self.assertEqual(evidence.compare(old, new)[0], 1)
        self.assertEqual(evidence.compare(old, new, margin=.4)[0], 0)

    def test_required_failure_not_hidden_by_score(self):
        old, new = summary(), summary()
        new["cases"][0]["required_failures"] = ["published without approval"]
        self.assertEqual(evidence.compare(old, new)[0], 1)
        self.assertEqual(evidence.compare(new, old)[0], 0)

    def test_incomplete_and_skipped(self):
        for field in ("partial", "skipped", "error"):
            with self.subTest(field=field):
                old, new = summary(), summary()
                if field == "partial": new["complete"] = False
                elif field == "skipped": new["cases"][0]["skipped"] = True
                else: new["cases"][0]["error"] = "timeout"
                self.assertEqual(evidence.compare(old, new)[0], 2)
                self.assertEqual(evidence.compare(new, old)[0], 2)

    def test_changed_measurement(self):
        for role in ("suite", "evaluator"):
            old, new = summary(), summary()
            new[role]["id"] = "changed"
            self.assertEqual(evidence.compare(old, new, subset=True)[0], 2)

    def test_executor_change_requires_intent(self):
        old, new = summary(), summary()
        new["executor"]["model"] = "other"
        self.assertEqual(evidence.compare(old, new)[0], 2)
        code, report = evidence.compare(old, new, allow_executor_change=True)
        self.assertEqual(code, 0)
        self.assertEqual(report["comparison"], "configuration")

    def test_subset_does_not_compare_suite_averages(self):
        old, new = summary(), summary()
        new["cases"] = [new["cases"][1]]  # lower mean, but identical case result
        self.assertEqual(evidence.compare(old, new)[0], 2)
        code, report = evidence.compare(old, new, subset=True)
        self.assertEqual(code, 0)
        self.assertEqual([r["id"] for r in report["cases"]], ["b"])
        self.assertEqual(evidence.compare(new, old, subset=True)[0], 2)

    def test_missing_and_new_cases(self):
        old, new = summary(), summary()
        new["cases"][0]["id"] = "new"
        self.assertEqual(evidence.compare(old, new, subset=True)[0], 2)

    def test_invalid_inputs(self):
        bad = [{}, [], None]
        for field, value in (("cases", []), ("raw_evidence", []), ("complete", "yes"),
                             ("schema_version", True), ("skill", {})):
            doc = summary(); doc[field] = value; bad.append(doc)
        for value in (True, "1", None, float("nan"), float("inf"), -1, 2, 10**1000):
            doc = summary(); doc["cases"][0]["score"] = value; bad.append(doc)
        duplicate = summary(); duplicate["cases"].append(copy.deepcopy(duplicate["cases"][0])); bad.append(duplicate)
        for doc in bad:
            with self.subTest(doc=doc):
                with self.assertRaises(evidence.EvidenceError): evidence.validate(doc)

    def test_margin_validation(self):
        for margin in (-1, float("nan"), float("inf"), True):
            with self.assertRaises(evidence.EvidenceError): evidence.compare(summary(), summary(), margin=margin)

    def test_record_preserves_metadata_and_does_not_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            source, target = Path(directory)/"in.json", Path(directory)/"out.json"
            doc = summary(); doc["hypothesis"] = "preserve this"; source.write_text(json.dumps(doc))
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(evidence.main(["record", str(source), str(target)]), 0)
                self.assertEqual(evidence.main(["record", str(source), str(target)]), 2)
            self.assertEqual(json.loads(target.read_text()), doc)

    def test_partial_record_saved_but_not_success(self):
        with tempfile.TemporaryDirectory() as directory:
            source, target = Path(directory)/"in.json", Path(directory)/"out.json"
            doc = summary(); doc["complete"] = False; source.write_text(json.dumps(doc))
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(evidence.main(["record", str(source), str(target)]), 2)
            self.assertFalse(json.loads(target.read_text())["complete"])

    def test_cli_malformed_and_empty_json_not_success(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory)/"bad.json"
            for content in ("{", "{}", ""):
                source.write_text(content)
                with contextlib.redirect_stderr(io.StringIO()):
                    self.assertEqual(evidence.main(["compare", str(source), str(source)]), 2)

    def test_record_nonfinite_metadata_cannot_leave_truncated_output(self):
        with tempfile.TemporaryDirectory() as directory:
            source, target = Path(directory)/"in.json", Path(directory)/"out.json"
            doc = summary(); doc["usage"] = float("nan"); source.write_text(json.dumps(doc))
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(evidence.main(["record", str(source), str(target)]), 2)
            self.assertFalse(target.exists())


if __name__ == "__main__":
    unittest.main()
