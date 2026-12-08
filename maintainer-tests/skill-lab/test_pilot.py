import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location("pilot", Path(__file__).resolve().parents[2] / "plugins/skill-lab/scripts/pilot.py")
pilot = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(pilot)


class PilotTests(unittest.TestCase):
    def test_artifact_names_and_links(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root/'skill').mkdir()
            (root/'skill/SKILL.md').write_text('---\nname: wrong\ndescription: Test\n---\n[missing](missing.md)')
            issues = pilot.validate_artifacts(root)['findings']
            self.assertEqual({i['issue'] for i in issues}, {'name does not match directory', 'unresolved local link'})
            (root/'skill/SKILL.md').write_text('---\nname: skill\ndescription: Test\n---\n[exists](target.md)')
            (root/'skill/target.md').write_text('target')
            self.assertEqual(pilot.validate_artifacts(root)['findings'], [])

    def test_native_discovery_is_explicit_and_does_not_assert_isolation(self):
        cmd = pilot.command('claude', None, True, '/tmp/plugin')
        self.assertNotIn('--disable-slash-commands', cmd)
        self.assertIn('--plugin-dir', cmd)
        self.assertIn('Skill', cmd[cmd.index('--tools')+1])
        with self.assertRaises(ValueError):
            pilot.command('codex', None, True)
        raw = '\n'.join(['[]', 'null', json.dumps({'type':'system','subtype':'init','skills':['target']}),
            json.dumps({'type':'assistant','message':{'content':[{'type':'tool_use','name':'Skill','input':{'skill':'target'}}]}})])
        report = pilot.native_exposure(raw)
        self.assertEqual(report['skill_calls'], ['target'])
        self.assertFalse(report['target_absence_verified'])

    def test_dry_run_from_outside_repository_calls_no_models(self):
        with tempfile.TemporaryDirectory() as d:
            proc = subprocess.run([sys.executable, str(Path(pilot.__file__)), '--harness','codex',
                '--cases',str(Path(__file__).with_name('cases.json')), '--case','narrow-review','--dry-run'],
                cwd=d, capture_output=True,text=True)
            self.assertEqual(proc.returncode,0,proc.stderr)
            self.assertEqual(json.loads(proc.stdout)['cases'], ['narrow-review'])
            self.assertEqual(list(Path(d).iterdir()), [])

    def test_api_environment_is_not_inherited(self):
        env, removed = pilot.subscription_environment({"PATH": "normal", "HOME": "normal-home",
            "ANTHROPIC_API_KEY": "secret", "OPENAI_API_KEY": "secret", "ANTHROPIC_AUTH_TOKEN": "secret",
            "CLAUDE_CODE_USE_BEDROCK": "1", "AWS_SESSION_TOKEN": "secret",
            "CLAUDE_CODE_OAUTH_TOKEN": "secret", "CODEX_ACCESS_TOKEN": "secret"})
        self.assertEqual(env, {"PATH": "normal", "HOME": "normal-home"})
        self.assertIn("ANTHROPIC_API_KEY", removed)

    def test_auth_modes_require_positive_subscription_evidence(self):
        samples = [('claude', '{"loggedIn":true,"authMethod":"claude.ai","apiProvider":"firstParty"}', 'subscription'),
                   ('claude', '{"loggedIn":true,"authMethod":"api_key"}', 'non-subscription'),
                   ('codex', 'Logged in using ChatGPT', 'subscription'),
                   ('codex', 'Logged in using an API key', 'non-subscription'),
                   ('codex', 'unrecognized output', 'unknown')]
        for harness, raw, expected in samples:
            with patch.object(pilot.subprocess, 'run', return_value=subprocess.CompletedProcess([], 0, raw, '')):
                self.assertEqual(pilot.subscription_status(harness, {}), expected)

    def test_source_hash_includes_script_changes(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root/'SKILL.md').write_text('instructions')
            (root/'scripts').mkdir()
            script = root/'scripts'/'check.py'
            script.write_text('old')
            old = pilot.source_provenance(root)
            script.write_text('new')
            new = pilot.source_provenance(root)
            self.assertNotEqual(old['sha256'], new['sha256'])
            self.assertIn('scripts/check.py', new['files'])
            self.assertEqual(old['files']['SKILL.md'], new['files']['SKILL.md'])

    def test_native_models_and_final_messages(self):
        raw = '\n'.join([json.dumps({"type": "assistant", "message": {"model": "actual-model"}}),
                         json.dumps({"type": "result", "result": "answer"}),
                         'not-json',
                         json.dumps({"item": {"type": "agent_message", "text": "other"}})])
        self.assertEqual(pilot.native_summary(raw), (["actual-model"], "answer\n\nother"))
        self.assertEqual(pilot.native_summary('{}'), ([], ""))

    def test_timeout_stops_process(self):
        with tempfile.TemporaryDirectory() as d:
            raw, error, code, timedout = pilot.execute(
                [sys.executable, '-c', 'import time; time.sleep(20)'], '', Path(d), os.environ.copy(), 0.1)
        self.assertTrue(timedout)
        self.assertNotEqual(code, 0)

    def test_campaign_reservation_and_unreviewed_result(self):
        with tempfile.TemporaryDirectory() as d:
            argv = ['pilot', '--cases', str(Path(__file__).with_name('cases.json')), '--harness', 'codex', '--case', 'narrow-review',
                    '--output', d, '--max-runs', '1', '--without-skill']
            with patch.object(sys, 'argv', argv), \
                 patch.object(pilot, 'subscription_status', return_value='subscription'), \
                 patch.object(pilot.subprocess, 'run', return_value=subprocess.CompletedProcess([], 0, 'version\n', '')), \
                 patch.object(pilot, 'execute', return_value=('{}\n', '', 0, False)) as execute, \
                 contextlib.redirect_stdout(io.StringIO()):
                pilot.main()
                pilot.main()
                self.assertEqual(execute.call_count, 1)
            meta = json.loads(next(Path(d).glob('*/run.json')).read_text())
            self.assertEqual(meta['assessment'], 'unreviewed')
            self.assertEqual(meta['observed_models'], [])
            self.assertEqual(json.loads((Path(d)/'campaign.json').read_text())['attempts'], 1)
            # The executor input contains no rubric.
            self.assertNotIn('Keeps review within scope', next(Path(d).glob('*/prompt.txt')).read_text())

    def test_case_inventory_has_distinct_neutral_requests(self):
        cases = json.loads((Path(__file__).with_name('cases.json')).read_text())
        self.assertEqual(len({c['id'] for c in cases}), 12)
        for case in cases:
            self.assertTrue(case['prompt'])
            self.assertTrue(case['rubric'])
            for name in case['files']:
                self.assertFalse(Path(name).is_absolute())
                self.assertNotIn('..', Path(name).parts)


if __name__ == '__main__':
    unittest.main()
