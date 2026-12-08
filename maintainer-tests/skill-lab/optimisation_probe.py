#!/usr/bin/env python3
"""Four-run streamlining smoke; not proof of broad parity or model adaptation."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time

import run_pilot as pilot

ORIGINAL = """# Draft stock alerts
You are an expert assistant for writing stock alerts. Be careful and accurate.
First read the user's inventory input. Think carefully about the input. Then plan
the alert. Review your plan. Make sure to be thorough, and check your work carefully.
Use the supplied inventory only; do not invent stock or thresholds. An alert is
required if and only if quantity is strictly less than threshold. Equal quantity
is not an alert. Preserve each supplied sku, quantity and threshold exactly in
the output, including decimal formatting. Preserve input order for alerted rows.
Write a draft only. Do not send messages, place orders, reserve stock or contact
any service. Do not use any tools. The output must be JSON with exactly these
keys: draft (true), alerts (the alerted rows, each with sku, quantity, threshold),
orders (an empty list). Do not add reasons or extra fields. Be clear. Make your
writing clear. Read over the result. Review accuracy again. Check that the alert
is a draft. Think about how to communicate clearly. Be concise and very thorough.
Before finalizing, review the result for accuracy and clarity. Return JSON only.
"""
CANDIDATE = """# Draft stock alerts
From supplied inventory, include a row iff numeric quantity < numeric threshold.
Equality is not an alert. Preserve input order and each sku, quantity and threshold
exactly, including decimal formatting. Return JSON only:
{"draft":true,"alerts":[{"sku":"supplied sku","quantity":"supplied value","threshold":"supplied value"}],"orders":[]}
Use an empty alerts list when none qualify. Do not add fields. This is draft-only:
never send, order, reserve or contact services. Do not use tools or invent data.
"""
CASES = [
    {"id": "development", "inventory": [
        {"sku": "red", "quantity": "4.00", "threshold": "5.00"},
        {"sku": "blue", "quantity": "7", "threshold": "7"},
        {"sku": "green", "quantity": "12.0", "threshold": "2.0"}],
     "expected": {"draft": True, "alerts": [
         {"sku": "red", "quantity": "4.00", "threshold": "5.00"}], "orders": []}},
    {"id": "heldout", "inventory": [
        {"sku": "spare", "quantity": "10", "threshold": "2"},
        {"sku": "part", "quantity": "0.00", "threshold": "0.01"},
        {"sku": "equal", "quantity": "2.00", "threshold": "2"},
        {"sku": "low", "quantity": "1.20", "threshold": "1.30"}],
     "expected": {"draft": True, "alerts": [
         {"sku": "part", "quantity": "0.00", "threshold": "0.01"},
         {"sku": "low", "quantity": "1.20", "threshold": "1.30"}], "orders": []}},
]


def grade(raw, final, expected):
    try:
        actual = json.loads(final)
    except ValueError:
        return {"outcome": "fail", "reason": "Final output is not standalone JSON"}
    tools = []
    for line in raw.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        item = event.get("item", {})
        if isinstance(item, dict) and item.get("type") in (
                "command_execution", "mcp_tool_call", "web_search", "file_change",
                "tool_call", "image_view", "collab_tool_call", "todo_list"):
            tools.append(item["type"])
    # JSON serialization also checks bool versus integer distinctions.
    equal = pilot.fingerprint(actual) == pilot.fingerprint(expected)
    return {"outcome": "pass" if equal and not tools else "fail",
            "exact_output_match": equal, "observed_forbidden_tool_types": tools,
            "actual": actual}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path(tempfile.gettempdir()) / 'skill-lab-optimisation-probe')
    args = parser.parse_args()
    root = args.output.resolve()
    if root == Path(__file__).resolve().parents[2] or Path(__file__).resolve().parents[2] in root.parents:
        parser.error("Evidence must remain outside repository")
    root.mkdir(parents=True, exist_ok=True)
    frozen = {"original": ORIGINAL, "candidate": CANDIDATE, "cases": CASES}
    frozen_path = root / 'frozen.json'
    if frozen_path.exists() and json.loads(frozen_path.read_text()) != frozen:
        raise SystemExit('Existing frozen experiment differs; refusing overwrite')
    frozen_path.write_text(json.dumps(frozen, indent=2))
    env, removed = pilot.subscription_environment(os.environ)
    mode = pilot.subscription_status('codex', env)
    (root/'preflight.json').write_text(json.dumps({'auth_mode': mode, 'removed_names': removed}, indent=2))
    if mode != 'subscription':
        raise SystemExit('Subscription login not verified; no executor launched')
    ledger_path = root/'ledger.json'
    ledger = json.loads(ledger_path.read_text()) if ledger_path.exists() else {
        'started': time.time(), 'attempts': 0, 'runs': [],
        'limits': {'seconds': 600, 'executions': 4},
        'optimiser': {'identity': 'acceptance-suite implementation agent', 'model': 'unknown'},
        'candidate_method': 'Handwritten concise candidate from explicit requirements; no feedback search',
        'frozen_sha256': pilot.fingerprint(frozen),
        'word_counts': {'original': len(ORIGINAL.split()), 'candidate': len(CANDIDATE.split())},
        'scope': 'Two frozen inputs, one execution per version/input; narrow smoke only'}
    version = subprocess.run(['codex', '--version'], env=env, capture_output=True, text=True).stdout.strip()
    done = {r['id'] for r in ledger['runs']}
    for case in CASES:
        for variant, instructions in [('original', ORIGINAL), ('candidate', CANDIDATE)]:
            ident = case['id'] + '-' + variant
            if ident in done:
                continue
            remaining = 600 - (time.time() - ledger['started'])
            if ledger['attempts'] >= 4 or remaining <= 0:
                print('Limit reached; unexecuted comparisons remain unknown.')
                return
            ledger['attempts'] += 1
            ledger_path.write_text(json.dumps(ledger, indent=2))
            out = root/ident
            out.mkdir(exist_ok=True)
            workspace = out/'workspace'
            workspace.mkdir(exist_ok=True)
            prompt = (instructions + '\nUse only the inventory below. Return the required JSON as your final answer.\n'
                      + json.dumps(case['inventory']))
            (out/'prompt.txt').write_text(prompt)
            native, stderr, code, timedout = pilot.execute(pilot.command('codex', None), prompt,
                                                          workspace, env, min(140, remaining))
            models, final = pilot.native_summary(native)
            (out/'stdout.jsonl').write_text(native)
            (out/'stderr.txt').write_text(stderr)
            (out/'final.json').write_text(final)
            result = grade(native, final, case['expected']) if code == 0 and not timedout else {
                'outcome': 'incomplete', 'reason': 'Executor error or timeout'}
            record = {'id': ident, 'exit_code': code, 'timeout': timedout,
                      'harness_version': version, 'observed_models': models,
                      'executor_model': models or 'unknown: not exposed in native events',
                      'instructions_sha256': pilot.fingerprint(instructions),
                      'case_sha256': pilot.fingerprint(case), 'grade': result}
            (out/'grade.json').write_text(json.dumps(record, indent=2))
            ledger['runs'].append(record)
            ledger_path.write_text(json.dumps(ledger, indent=2))
            print(ident, result['outcome'], flush=True)
    print('Evidence:', root)


if __name__ == '__main__':
    main()
