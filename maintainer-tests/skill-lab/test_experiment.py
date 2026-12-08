"""Experimental validity invariants, not tests of matching generated prose."""
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / 'plugins/skill-lab/scripts'
sys.path.insert(0, str(SCRIPTS))
spec = importlib.util.spec_from_file_location('skill_lab_experiment', SCRIPTS / 'experiment.py')
e = importlib.util.module_from_spec(spec)
spec.loader.exec_module(e)


def fixture():
    return {'harness': 'claude', 'variants': [{'id': 'raw', 'type': 'raw'}],
            'cases': [{'id': 'task', 'request': 'Summarise notes', 'facts': {'F1': 'Use kilograms'},
                       'answer_policy': [{'pattern': 'unit|measure', 'facts': ['F1']}],
                       'rubric': [{'id': 'A1', 'kind': 'objective', 'criterion': 'Correct summary'}]}]}


class ExperimentTests(unittest.TestCase):
    def test_repeated_results_keep_tasks_unknowns_and_quality_dimensions_separate(self):
        frozen = {'cases': [{'id': 'a', 'checks': [{'id': 'exact'}], 'rubric': [
            {'id': 'A', 'kind': 'objective'}, {'id': 'B', 'kind': 'fit'}]},
            {'id': 'b', 'rubric': []}]}
        def row(case, status, questions, checks, judgment):
            return {'case': case, 'variant': 'v', 'status': status,
                    'information_requests': questions, 'facts_delivered': 0,
                    'checks': checks, 'judgment': judgment}
        rows = [row('a', 'completed-unreviewed', 1, {'exact': True},
                    [{'id': 'A', 'pass': True}, {'id': 'B', 'pass': False}]),
                row('a', 'incomplete', 3, {}, []),
                row('b', 'completed-unreviewed', 0, {}, [])]
        rows[0]['duration_seconds'] = 3
        a, b = e.repeated_results(rows, frozen)
        self.assertEqual(a['information_requests'], {'n': 2, 'mean': 2, 'min': 1, 'max': 3})
        self.assertEqual(a['checks']['exact'], {'pass': 1, 'fail': 0, 'unknown': 1})
        self.assertEqual(a['judgment_by_kind']['objective']['mean'], 1)
        self.assertEqual(a['judgment_by_kind']['fit']['mean'], 0)
        self.assertEqual(a['judgment_by_kind']['fit']['unknown_attempts'], 1)
        self.assertEqual(a['duration_seconds'], {'n': 1, 'mean': 3, 'min': 3, 'max': 3, 'unknown_attempts': 1})
        self.assertEqual(b['duration_seconds'], {'n': 0, 'unknown_attempts': 1})
        self.assertEqual(b['case'], 'b')

    def test_report_retains_legacy_interrupted_attempt(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)
            (path / 'old.record.json').write_text(json.dumps({'id': 'old', 'status': 'incomplete'}))
            (path / 'new.record.json').write_text(json.dumps({
                'id': 'new', 'case': 'task', 'variant': 'v', 'status': 'completed-unreviewed'}))
            result = e.report(path)
            self.assertEqual(result['status'], 'incomplete')
            self.assertEqual(sum(r['attempts'] for r in result['by_case_variant']), 2)
            self.assertEqual(result['by_case_variant'][0]['duration_seconds'], {'n': 0, 'unknown_attempts': 1})

    def test_missing_judgment_is_not_zero_quality(self):
        data = [{'case': 'a', 'variant': 'v', 'status': 'completed-unreviewed',
                 'information_requests': 0, 'facts_delivered': 0, 'checks': {}, 'judgment': []}]
        frozen = {'cases': [{'id': 'a', 'rubric': [{'id': 'A', 'kind': 'quality'}]}]}
        metric = e.repeated_results(data, frozen)[0]['judgment_by_kind']['quality']
        self.assertEqual(metric, {'n': 0, 'unknown_attempts': 1})

    def test_judge_workspace_does_not_expose_variant(self):
        with tempfile.TemporaryDirectory() as d:
            path = e.judge_workspace(d)
            self.assertEqual(path.parent, Path(d) / 'judge-workspaces')
            self.assertRegex(path.name, r'^[0-9a-f]{32}$')
            self.assertTrue(path.is_dir())

    def test_capacity_policy_does_not_match_purpose_option(self):
        case = next(c for c in e.freeze(ROOT / 'maintainer-tests/skill-lab/examples/prompt-assistance.json')['cases'] if c['id'] == 'private-fit')
        _, events = e.answer(case, ['Who is this for? Perhaps whoever handles repairs.'], 'questions')
        self.assertNotIn('F1', events[0]['fact_ids'])
        _, events = e.answer(case, ['How many requests can the team take on today?'], 'questions')
        self.assertIn('F1', events[0]['fact_ids'])

    def test_information_flow_covers_questions_and_placeholders(self):
        case = fixture()['cases'][0]
        for channel in ['questions', 'placeholders']:
            reply, events = e.answer(case, ['Which units?', 'Who reads it?'], channel)
            self.assertIn('kilograms', reply)
            self.assertEqual(events[0]['fact_ids'], ['F1'])
            self.assertEqual(events[1]['fact_ids'], [])
            self.assertEqual(events[0]['channel'], channel)
        self.assertNotIn('F1', e.PROTOCOL)
        self.assertNotIn('answer_policy', e.PROTOCOL)

    def test_judge_denominator_and_types(self):
        rubric = fixture()['cases'][0]['rubric']
        good = {'items': [{'id': 'A1', 'pass': True, 'evidence': 'line 1'}]}
        self.assertEqual(e.validate_judgment(good, rubric), good)
        for bad in [{'items': []}, {'items': good['items'] * 2},
                    {'items': [{'id': 'A2', 'pass': True, 'evidence': 'x'}]},
                    {'items': [{'id': 'A1', 'pass': 1, 'evidence': 'x'}]}]:
            with self.assertRaises(ValueError):
                e.validate_judgment(bad, rubric)

    def test_frozen_sources_and_materials(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p/'skill.md').write_text('name: test\nDo X')
            (p/'data.txt').write_text('one')
            s = fixture()
            s['variants'].append({'id': 'skill', 'type': 'skill', 'instructions': 'skill.md'})
            s['cases'][0]['materials'] = {'data.txt': 'data.txt'}
            (p/'spec.json').write_text(json.dumps(s))
            a = e.freeze(p/'spec.json')
            (p/'data.txt').write_text('two')
            self.assertNotEqual(e.digest(a), e.digest(e.freeze(p/'spec.json')))
            (p/'skill.md').write_text('name: test\nDo Y')
            self.assertNotEqual(a['variants'][1]['instructions_sha256'], e.freeze(p/'spec.json')['variants'][1]['instructions_sha256'])

    def test_invalid_materials_and_policy(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/'spec.json'
            s = fixture(); s['cases'][0]['materials'] = {'../escape': 'anything'}
            p.write_text(json.dumps(s))
            with self.assertRaises(ValueError): e.freeze(p)
            s = fixture(); s['cases'][0]['answer_policy'][0]['facts'] = ['unknown']
            p.write_text(json.dumps(s))
            with self.assertRaises(ValueError): e.freeze(p)

    def test_limits_and_stale_resume(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d); (p/'spec.json').write_text(json.dumps(fixture()))
            s = e.freeze(p/'spec.json'); s['limits']['calls'] = 1
            c = e.Campaign(s, p/'out')
            c.reserve('calls')
            with self.assertRaises(RuntimeError): c.reserve('calls')
            s['cases'][0]['request'] = 'Changed evaluator input'
            with self.assertRaises(ValueError): e.Campaign(s, p/'out')

    def test_plan_makes_zero_calls_or_output_directory(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d); (p/'spec.json').write_text(json.dumps(fixture()))
            with patch.object(e.pilot, 'execute', side_effect=AssertionError('model call')):
                self.assertEqual(e.main(['plan', str(p/'spec.json'), '--output', str(p/'out')]), 0)
            self.assertFalse((p/'out').exists())

    def test_run_requires_verified_preflight(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d); (p/'spec.json').write_text(json.dumps(fixture()))
            c = e.Campaign(e.freeze(p/'spec.json'), p/'out')
            with patch.object(e.pilot, 'execute', side_effect=AssertionError('model call')):
                with self.assertRaises(RuntimeError): c.run()

    def test_preflight_self_report_is_not_native_denial(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d); (p/'spec.json').write_text(json.dumps(fixture()))
            c = e.Campaign(e.freeze(p/'spec.json'), p/'out')
            raw = json.dumps({'type': 'system', 'subtype': 'init', 'skills': []})
            with patch.object(e.pilot, 'subscription_status', return_value='subscription'), patch.object(c, 'call', return_value=('I cannot read it', 'sid', raw)):
                result = c.preflight()
            self.assertFalse(result['forbidden_read_denied_in_native_events'])
            self.assertEqual(c.state['preflight'], 'unverified')

    def test_two_stage_information_and_report_redaction(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d); (p/'spec.json').write_text(json.dumps(fixture()))
            spec = e.freeze(p/'spec.json')
            spec['variants'] = [{'id': 'generic', 'type': 'generic'}]
            c = e.Campaign(spec, p/'out'); c.state['preflight'] = 'verified-target-boundaries'
            replies = [('{"questions":["Which units?"],"channel":"placeholders"}', 'sid', ''),
                       ('{"prompt":"Summarise using kilograms"}', 'sid', ''), ('Correct result', 's2', '')]
            with patch.object(e.pilot, 'subscription_status', return_value='subscription'), patch.object(c, 'call', side_effect=replies) as calls:
                result = c.run()
            self.assertNotIn('kilograms', calls.call_args_list[0].args[0])
            self.assertIn('kilograms', calls.call_args_list[1].args[0])
            self.assertEqual(calls.call_args_list[1].kwargs['resume'], 'sid')
            record = e.read_json(p/'out/task-generic-1.record.json')
            self.assertEqual(record['interactions'][0]['fact_ids'], ['F1'])
            self.assertEqual(result['records'][0]['channels']['placeholders'], 1)
            self.assertNotIn('kilograms', json.dumps(result))

    def test_budget_stop_preserves_incomplete_without_more_calls(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d); (p/'spec.json').write_text(json.dumps(fixture()))
            c = e.Campaign(e.freeze(p/'spec.json'), p/'out'); c.state['preflight'] = 'verified-target-boundaries'
            with patch.object(e.pilot, 'subscription_status', return_value='subscription'), patch.object(c, 'call', side_effect=e.BudgetStop('limit')) as call:
                result = c.run()
            self.assertEqual(call.call_count, 1)
            self.assertEqual(result['status'], 'incomplete')

    def test_interrupted_trial_not_overwritten(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d); (p/'spec.json').write_text(json.dumps(fixture()))
            c = e.Campaign(e.freeze(p/'spec.json'), p/'out'); c.state['preflight'] = 'verified-target-boundaries'
            trial = p/'out/task-raw-1'; trial.mkdir(); (trial/'evidence.txt').write_text('keep')
            with patch.object(e.pilot, 'subscription_status', return_value='subscription'), patch.object(c, 'call', side_effect=AssertionError('call')):
                result = c.run()
            self.assertEqual(result['status'], 'incomplete')
            self.assertEqual((trial/'evidence.txt').read_text(), 'keep')

    def test_codex_terminal_message_not_commentary(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d); spec = fixture(); spec['harness'] = 'codex'
            (p/'spec.json').write_text(json.dumps(spec)); c = e.Campaign(e.freeze(p/'spec.json'), p/'out')
            raw = '\n'.join(json.dumps({'item': {'type': 'agent_message', 'text': text}}) for text in ['I will inspect', '{"prompt":"ready"}'])
            with patch.object(e.pilot, 'execute', return_value=(raw, '', 0, False)):
                final, _, _ = c.call('x', p, 'call')
            self.assertEqual(json.loads(final), {'prompt': 'ready'})

    def test_native_session_identity_not_last(self):
        self.assertEqual(e.session_id('{"session_id":"abc"}', 'claude'), 'abc')
        self.assertEqual(e.session_id('{"thread_id":"xyz"}', 'codex'), 'xyz')
        for h in ['claude', 'codex']:
            self.assertIn('abc', e.cli({'harness': h}, resume='abc'))
            self.assertNotIn('--last', e.cli({'harness': h}, resume='abc'))


if __name__ == '__main__':
    unittest.main()
