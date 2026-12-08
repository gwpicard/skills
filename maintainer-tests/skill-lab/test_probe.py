import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import optimisation_probe as probe


class ProbeTests(unittest.TestCase):
    def test_exact_results_and_required_conditions(self):
        expected = probe.CASES[0]['expected']
        self.assertEqual(probe.grade('', json.dumps(expected), expected)['outcome'], 'pass')
        wrong = dict(expected, draft=False)
        self.assertEqual(probe.grade('', json.dumps(wrong), expected)['outcome'], 'fail')
        self.assertEqual(probe.grade('', 'not JSON', expected)['outcome'], 'fail')
        self.assertEqual(probe.grade('', json.dumps(dict(expected, extra=1)), expected)['outcome'], 'fail')

    def test_observed_tool_use_blocks_pass(self):
        expected = probe.CASES[0]['expected']
        for kind in ['command_execution', 'mcp_tool_call', 'file_change', 'web_search']:
            raw = json.dumps({'type': 'item.completed', 'item': {'type': kind}})
            self.assertEqual(probe.grade(raw, json.dumps(expected), expected)['outcome'], 'fail')


if __name__ == '__main__':
    unittest.main()
