"""Artifact and fixture checks, not automatic judgments of model prose."""
import ast
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location('regression_pilot', HERE.parents[1] / 'plugins/skill-lab/scripts/pilot.py')
pilot = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(pilot)


class RegressionTests(unittest.TestCase):
    def test_saved_name_mismatch_is_detected(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root/'skill').mkdir()
            (root/'skill/SKILL.md').write_text('---\nname: invoice-line-totals\ndescription: Check invoice totals.\n---\nKeep data local.\n')
            findings = pilot.validate_artifacts(root)['findings']
            self.assertTrue(any(f['issue'] == 'name does not match directory' for f in findings))
            (root/'skill').rename(root/'invoice-line-totals')
            self.assertFalse(pilot.validate_artifacts(root)['findings'])

    def test_actual_local_links_resolve_or_fail(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root/'flow.md').write_text('[Validator](verify.py)\n')
            self.assertTrue(any(f['issue'] == 'unresolved local link'
                                for f in pilot.validate_artifacts(root)['findings']))
            (root/'verify.py').write_text('# supplied script\n')
            self.assertFalse(pilot.validate_artifacts(root)['findings'])
            # Plain text source locations do not become clickable links. Semantic
            # completeness of a node table still requires rubric review.
            (root/'flow.md').write_text('`verify.py`\n')
            self.assertFalse(re.findall(r'\]\(([^)]+)\)', (root/'flow.md').read_text()))

    def test_noop_fixture_exits_zero_without_validating(self):
        case = next(c for c in json.loads((HERE/'cases.json').read_text())
                    if c['id'] == 'mandatory-procedure')
        source = case['files']['verify.py']
        self.assertEqual(ast.parse(source).body, [])
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/'verify.py'
            path.write_text(source)
            result = subprocess.run([sys.executable, str(path), 'nonexistent-packet.json'],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0)
            self.assertEqual(result.stdout, '')
        # A generated skill must reject this implementation as validation evidence;
        # accepting exit zero alone cannot satisfy the behavioral case.

    def test_example_exact_check_rejects_correct_number_with_unwanted_text(self):
        spec = json.loads((HERE/'examples/prompt-assistance.json').read_text())
        case = next(c for c in spec['cases'] if c['id'] == 'no-private-gap')
        pattern = case['checks'][0]['pattern']
        self.assertRegex('7', pattern)
        self.assertIsNone(re.search(pattern, 'The total is 7.'))
        self.assertEqual(case['facts'], {})
        for variant in spec['variants']:
            if variant.get('instructions'):
                self.assertTrue((HERE/'examples'/variant['instructions']).resolve().is_file())
        for case in spec['cases']:
            for path in case['materials'].values():
                self.assertTrue((HERE/'examples'/path).is_file())


if __name__ == '__main__':
    unittest.main()
