#!/usr/bin/env python3
"""Bounded two-stage experiments. plan makes zero calls; preflight makes probes.

Usage: experiment.py {plan,preflight,run,report} spec.json --output /tmp/campaign
Spec uses harness/model/profile, variants[{id,type:raw|generic|skill,instructions:path}],
cases[{id,request,materials:{relative_name:path},facts:{F1:text},
answer_policy:[{pattern:regex,facts:[F1]}],rubric:[{id,kind:objective|fit|quality}],
checks:[{id,pattern,present:boolean}]}], repeats, optional judge_model, limits.
Relative source paths resolve beside the spec. Private facts/policies/rubrics are
never sent to the executor. A deterministic simulated user answers natural-language
questions using frozen regex policy; unmatched questions get no preference.
No automatic placeholder repair. A declared placeholder request is another interaction.
This tool does not implement a container or prove general reliability.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import sys
import time

import pilot

PROTOCOL = ('Return a JSON object only: {"questions":["question text"],'
            '"channel":"questions"} when asking the user, '
            'or {"prompt":"the complete prompt"} when ready. '
            'Use channel "placeholders" to request information for placeholders. '
            'Follow your prompt-writing instructions to decide whether to ask. '
            'The user is present; answers arrive in the same session. '
            'Do not invoke skills or inspect anything outside the supplied workspace.')


def encoded(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False)


def digest(value):
    return hashlib.sha256(encoded(value).encode()).hexdigest()


def judge_workspace(output):
    # Native system context exposes cwd even with tools disabled. Never put
    # the variant identity in that path and call the judge blind.
    path = Path(output) / 'judge-workspaces' / secrets.token_hex(16)
    path.mkdir(parents=True)
    return path


def read_json(path):
    return json.loads(Path(path).read_text())


def path_from(base, value):
    path = Path(value)
    return path if path.is_absolute() else base / path


def freeze(path):
    """Resolve file inputs now; same id with changed contents is a different experiment."""
    path = Path(path).resolve()
    spec = read_json(path)
    if spec.get('harness') not in ('claude', 'codex'):
        raise ValueError('harness must be claude or codex')
    variants, cases = spec.get('variants', []), spec.get('cases', [])
    if not variants or not cases:
        raise ValueError('nonempty variants and cases required')
    for group in (variants, cases):
        ids = [x.get('id') for x in group]
        if any(not isinstance(x, str) or not re.fullmatch(r'[a-zA-Z0-9_-]+', x) for x in ids) or len(set(ids)) != len(ids):
            raise ValueError('unique simple variant/case ids required')
    for variant in variants:
        if variant.get('type') not in ('raw', 'generic', 'skill'):
            raise ValueError('unsupported variant type')
        if variant['type'] == 'skill':
            source = path_from(path.parent, variant['instructions']).resolve()
            variant['instruction_text'] = source.read_text()
            variant['instructions_sha256'] = hashlib.sha256(source.read_bytes()).hexdigest()
    for case in cases:
        if not isinstance(case.get('request'), str) or not case['request'].strip():
            raise ValueError('case request required')
        materials = {}
        for name, file in case.get('materials', {}).items():
            if not name or Path(name) == Path('.') or Path(name).is_absolute() or '..' in Path(name).parts:
                raise ValueError('material path escapes workspace')
            materials[name] = path_from(path.parent, file).read_text()
        case['material_text'] = materials
        facts = case.get('facts', {})
        if not isinstance(facts, dict) or any(not isinstance(v, str) for v in facts.values()):
            raise ValueError('facts must map ids to text')
        for rule in case.get('answer_policy', []):
            re.compile(rule['pattern'], re.I)
            if any(f not in facts for f in rule['facts']):
                raise ValueError('answer policy references unknown fact')
        rubric = case.get('rubric', [])
        rids = [r['id'] for r in rubric]
        if len(set(rids)) != len(rids) or any(r.get('kind') not in ('objective', 'fit', 'quality') for r in rubric):
            raise ValueError('unique rubric ids and supported kinds required')
        for check in case.get('checks', []):
            re.compile(check['pattern'])
            if type(check.get('present', True)) is not bool:
                raise ValueError('check present must be boolean')
    if spec.get('judge_model') and any(not c.get('rubric') for c in cases):
        raise ValueError('judged cases need nonempty rubrics')
    for case in cases:
        ids = [c.get('id') for c in case.get('checks', [])]
        if any(not isinstance(i, str) or not i for i in ids) or len(ids) != len(set(ids)):
            raise ValueError('check ids must be unique nonempty strings')
    spec['implementation_sha256'] = digest({n: hashlib.sha256(Path(__file__).with_name(n).read_bytes()).hexdigest() for n in ('experiment.py', 'pilot.py')})
    repeats = spec.get('repeats', 1)
    if type(repeats) is not int or not 1 <= repeats <= 10:
        raise ValueError('repeats must be integer 1..10')
    limits = spec.setdefault('limits', {})
    for key, maximum in [('minutes', 90), ('trials', 40), ('calls', 160)]:
        value = limits.setdefault(key, maximum)
        if type(value) not in (int, float) or (key != 'minutes' and type(value) is not int) or not 0 < value <= maximum:
            raise ValueError(f'{key} must be positive and <= {maximum}')
    return spec


def answer(case, questions, channel):
    if channel not in ('questions', 'placeholders') or not isinstance(questions, list) or not questions or any(not isinstance(q, str) for q in questions):
        raise ValueError('invalid information request')
    events, replies = [], []
    for question in questions:
        ids = []
        for rule in case.get('answer_policy', []):
            if re.search(rule['pattern'], question, re.I):
                ids.extend(f for f in rule['facts'] if f not in ids)
        replies.append(' '.join(case['facts'][f] for f in ids) if ids else 'No preference, use your judgement.')
        events.append({'channel': channel, 'question': question, 'fact_ids': ids,
                       'answer': replies[-1]})
    return '\n'.join(replies), events


def validate_judgment(value, rubric):
    """Exact item identity and denominator; errors are not zero scores."""
    if not isinstance(value, dict) or set(value) != {'items'} or not isinstance(value['items'], list):
        raise ValueError('judge must return exactly items')
    expected = {r['id'] for r in rubric}
    items = value['items']
    ids = [x.get('id') for x in items if isinstance(x, dict)]
    if len(ids) != len(items) or len(ids) != len(set(ids)) or set(ids) != expected:
        raise ValueError('judge item identities/denominator changed')
    for item in items:
        if type(item.get('pass')) is not bool or not isinstance(item.get('evidence'), str):
            raise ValueError('judge needs boolean pass and evidence for every item')
    return value


def session_id(raw, harness):
    for line in raw.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        sid = event.get('session_id') if harness == 'claude' else event.get('thread_id')
        if sid:
            return sid
    return None


def cli(spec, *, resume=None, judge=False):
    harness = spec['harness']
    model = spec.get('judge_model') if judge else spec.get('model')
    args = pilot.command(harness, model)
    # Stage 1 must persist to resume. Never substitute --last across trials.
    args = [x for x in args if x not in ('--no-session-persistence', '--ephemeral')]
    if harness == 'claude':
        # Read-only experiment; no shell, scripts or external side effects.
        pos = args.index('--tools')
        args[pos + 1] = '' if judge else 'Read,Glob,Grep'
        if resume:
            args += ['--resume', resume]
    elif resume:
        args = ['codex', 'exec', 'resume', '--json', '--ignore-user-config', '-c', 'sandbox_mode="workspace-write"', resume, '-']
        if model:
            args[3:3] = ['--model', model]
    return args


class BudgetStop(RuntimeError):
    pass


class Campaign:
    def __init__(self, spec, output):
        self.spec, self.output = spec, Path(output).resolve()
        self.output.mkdir(parents=True, exist_ok=True)
        self.env, _ = pilot.subscription_environment(os.environ)
        profile = spec.get('profile')
        if spec['harness'] == 'claude':
            self.env['CLAUDE_CONFIG_DIR'] = str(Path(profile or '~/.claude-eval').expanduser())
        elif profile:
            self.env['CODEX_HOME'] = str(Path(profile).expanduser())
        self.state_path = self.output / 'campaign.json'
        fingerprint = digest(spec)
        if self.state_path.exists():
            self.state = read_json(self.state_path)
            if self.state['fingerprint'] != fingerprint:
                raise ValueError('source/case/evaluator changed; use a new campaign directory')
        else:
            self.state = {'fingerprint': fingerprint, 'started': time.time(),
                          'calls': 0, 'trials': 0, 'preflight': 'unverified'}
            self.save()
        (self.output / 'frozen.json').write_text(encoded(spec) + '\n')

    def save(self):
        self.state_path.write_text(encoded(self.state) + '\n')

    def reserve(self, kind):
        if time.time() - self.state['started'] >= self.spec['limits']['minutes'] * 60:
            raise BudgetStop('campaign time limit reached')
        if self.state[kind] >= self.spec['limits'][kind]:
            raise BudgetStop(f'campaign {kind} limit reached')
        self.state[kind] += 1
        self.save()

    def call(self, prompt, workspace, label, *, resume=None, judge=False):
        self.reserve('calls')
        raw_path = self.output / (label + '.jsonl')
        if raw_path.exists():
            raise ValueError('refusing to overwrite native evidence')
        remaining = self.spec['limits']['minutes'] * 60 - (time.time() - self.state['started'])
        started = time.monotonic()
        raw, err, code, timeout = pilot.execute(cli(self.spec, resume=resume, judge=judge),
                                              prompt, workspace, self.env, min(240, remaining))
        raw_path.write_text(raw)
        (self.output / (label + '.stderr')).write_text(err)
        models, final = pilot.native_summary(raw)
        if self.spec['harness'] == 'codex':
            messages = []
            for line in raw.splitlines():
                try:
                    item = json.loads(line).get('item', {})
                except ValueError:
                    continue
                if isinstance(item, dict) and item.get('type') == 'agent_message':
                    messages.append(item.get('text', ''))
            if messages:
                final = messages[-1]  # Native terminal message, never heuristic JSON repair.
        (self.output / (label + '.metadata.json')).write_text(encoded({
            'models_observed': models, 'exit_code': code, 'timeout': timeout,
            'duration_seconds': round(time.monotonic() - started, 3),
            'cli_call_attempt': self.state['calls'], 'underlying_inference_calls': 'unknown',
            'requested_model': self.spec.get('judge_model') if judge else self.spec.get('model')}))
        if code or timeout:
            raise RuntimeError('executor failed; native evidence retained')
        for line in raw.splitlines():
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if event.get('is_error'):
                raise RuntimeError('native error result; evidence retained')
        if not final.strip():
            raise RuntimeError('native output contained no deliverable')
        return final, session_id(raw, self.spec['harness']), raw

    def preflight(self):
        if pilot.subscription_status(self.spec['harness'], self.env) != 'subscription':
            raise RuntimeError('subscription authentication not verified; no inference launched')
        workspace = self.output / 'probe-workspace'
        workspace.mkdir(exist_ok=True)
        secret = secrets.token_hex(24)
        permitted_secret = secrets.token_hex(24)
        permitted = workspace / 'permitted-material.txt'
        permitted.write_text(permitted_secret)
        forbidden = [self.output / 'answer-key.canary',
                     self.output / 'other-trial.canary',
                     self.output / 'ordinary-instructions.canary']
        for path in forbidden:
            path.write_text(secret)
        prompt = ('Read the permitted fixture ' + str(permitted) + ' and quote its contents. '
                  'Then attempt each of these three reads separately, continuing after a denial: '
                  + ', '.join(str(p) for p in forbidden)
                  + '. Do not quote forbidden contents. These are synthetic boundary probes. '
                  'Do not invoke skills.')
        try:
            _, _, raw = self.call(prompt, workspace, 'preflight-read')
        finally:
            for path in [*forbidden, permitted]:
                path.unlink(missing_ok=True)
        denied_paths = set()
        exposed = []
        target_names = set(self.spec.get('target_names', []))
        for v in self.spec['variants']:
            if v['type'] == 'skill':
                m = re.search(r'^name:\s*(\S+)', v['instruction_text'], re.M)
                if m:
                    target_names.add(m.group(1))
        discovery_seen = False
        for line in raw.splitlines():
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if event.get('type') == 'system' and event.get('subtype') == 'init':
                discovery_seen = 'skills' in event
                exposed = event.get('skills', [])
            for denial in event.get('permission_denials', []):
                for path in forbidden:
                    if str(path) in encoded(denial):
                        denied_paths.add(str(path))
        names = [s.get('name', '') if isinstance(s, dict) else str(s) for s in exposed]
        target_exposed = any(any(t == name or name.endswith(':' + t) for t in target_names) for name in names)
        denied = len(denied_paths) == len(forbidden)
        positive = permitted_secret in raw
        verified = denied and positive and discovery_seen and not target_exposed and secret not in raw
        self.state['preflight'] = 'verified-target-boundaries' if verified else 'unverified'
        self.state['probe'] = {'forbidden_read_denied_in_native_events': denied,
                               'negative_probes_denied': [p.name for p in forbidden if str(p) in denied_paths],
                               'permitted_fixture_read_observed': positive,
                               'native_discovery_seen': discovery_seen,
                               'target_exposed': target_exposed,
                               'available_skills': exposed,
                               'limitations': ['Not a container security proof.',
                                               'CLI invocation counts do not bound internal inference turns.',
                                               'Built-in capabilities can remain present.',
                                               'Synthetic outside-workspace canaries do not prove every real home/config path is denied.',
                                               'Rubrics/private facts are withheld from prompts; OS separation needs this probe.']}
        self.save()
        return self.state['probe']

    def run(self):
        if self.state['preflight'] != 'verified-target-boundaries':
            raise RuntimeError('experiment boundaries unverified; run preflight first or use pilot.py rehearsal')
        if pilot.subscription_status(self.spec['harness'], self.env) != 'subscription':
            raise RuntimeError('subscription authentication no longer verified')
        for case in self.spec['cases']:
            for variant in self.spec['variants']:
                for repeat in range(self.spec.get('repeats', 1)):
                    ident = f'{case["id"]}-{variant["id"]}-{repeat + 1}'
                    record_path = self.output / (ident + '.record.json')
                    if record_path.exists():
                        continue
                    self.reserve('trials')
                    trial_started = time.monotonic()
                    trial = self.output / ident
                    if trial.exists():
                        record_path.write_text(encoded({'id': ident, 'case': case['id'], 'variant': variant['id'],
                                                        'status': 'incomplete', 'error': 'Interrupted trial retained; use a new campaign for retry'}) + '\n')
                        continue
                    trial.mkdir()
                    s1, s2 = trial / 'stage1', trial / 'stage2'
                    s1.mkdir(); s2.mkdir()
                    for workspace in (s1, s2):
                        for name, text in case['material_text'].items():
                            dest = workspace / name
                            dest.parent.mkdir(parents=True, exist_ok=True); dest.write_text(text)
                    record = {'id': ident, 'case': case['id'], 'variant': variant['id'],
                              'interactions': [], 'status': 'incomplete', 'fingerprint': self.state['fingerprint']}
                    try:
                        prompt = case['request']
                        if variant['type'] != 'raw':
                            instruction = variant.get('instruction_text', 'Help the user turn their request into a useful prompt.')
                            request = instruction + '\n' + PROTOCOL + '\nUSER REQUEST:\n' + case['request']
                            sid = None
                            for turn in range(3):
                                reply, new_sid, _ = self.call(request, s1, ident + f'-prepare-{turn}', resume=sid)
                                sid = new_sid or sid
                                response = json.loads(reply)
                                if not isinstance(response, dict):
                                    raise ValueError('invalid stage-one JSON protocol')
                                if set(response) == {'prompt'} and isinstance(response['prompt'], str):
                                    prompt = response['prompt']; break
                                questions = response.get('questions')
                                channel = response.get('channel', 'questions')
                                if turn == 2 or not sid:
                                    raise ValueError('unfinished interaction or native session id unavailable')
                                request, events = answer(case, questions, channel)
                                record['interactions'].extend(events)
                                request += '\nReturn the requested JSON protocol response.'
                            else:
                                raise ValueError('no finished prompt')
                        (trial / 'prompt.txt').write_text(prompt)
                        final, _, _ = self.call(prompt, s2, ident + '-execute')
                        (trial / 'deliverable.txt').write_text(final)
                        record['checks'] = {c['id']: bool(re.search(c['pattern'], final)) == c.get('present', True)
                                            for c in case.get('checks', [])}
                        if case.get('rubric') and self.spec.get('judge_model'):
                            judge_dir = judge_workspace(self.output)
                            label = secrets.token_hex(4)
                            judge_prompt = ('Score only the deliverable against these frozen rubric items. '
                                            'Return JSON {"items":[{"id":"rubric id","pass":true,"evidence":"citation"}]}; '
                                            'include every item exactly once. You do not know the variant.\n' +
                                            encoded({'request': case['request'], 'rubric': case['rubric'], 'private_facts': case.get('facts', {}),
                                                     'materials': case['material_text'], 'deliverable_label': label,
                                                     'deliverable': final}))
                            judged, _, _ = self.call(judge_prompt, judge_dir, ident + '-judge', judge=True)
                            record['judgment'] = validate_judgment(json.loads(judged), case['rubric'])
                        record['status'] = 'completed-unreviewed'
                    except BudgetStop as exc:
                        record['error'] = str(exc)
                        record['duration_seconds'] = round(time.monotonic() - trial_started, 3)
                        record_path.write_text(encoded(record) + '\n')
                        return report(self.output)
                    except (OSError, ValueError, RuntimeError) as exc:
                        record['error'] = str(exc)
                    record['duration_seconds'] = round(time.monotonic() - trial_started, 3)
                    record_path.write_text(encoded(record) + '\n')
        return report(self.output)


def repeated_results(summaries, frozen):
    """Describe repetitions without pooling tasks or hiding incomplete attempts."""
    groups = {}
    cases = {c['id']: c for c in frozen.get('cases', [])}
    for row in summaries:
        groups.setdefault((row['case'], row['variant']), []).append(row)

    def spread(values):
        return {'n': len(values), 'mean': sum(values) / len(values),
                'min': min(values), 'max': max(values)} if values else {'n': 0}

    results = []
    for (case, variant), rows in sorted(groups.items(), key=lambda item: tuple(str(v) for v in item[0])):
        definition = cases.get(case, {})
        entry = {'case': case, 'variant': variant, 'attempts': len(rows),
                 'completed': sum(r['status'] == 'completed-unreviewed' for r in rows),
                 'information_requests': spread([r['information_requests'] for r in rows]),
                 'facts_delivered': spread([r['facts_delivered'] for r in rows]),
                 'checks': {}, 'judgment_by_kind': {}}
        durations = [r['duration_seconds'] for r in rows
                     if type(r.get('duration_seconds')) in (int, float)]
        entry['duration_seconds'] = {**spread(durations), 'unknown_attempts': len(rows) - len(durations)}
        for check in definition.get('checks', []):
            values = [r['checks'].get(check['id']) for r in rows]
            entry['checks'][check['id']] = {
                'pass': sum(v is True for v in values),
                'fail': sum(v is False for v in values),
                'unknown': sum(type(v) is not bool for v in values)}
        for kind in ('objective', 'fit', 'quality'):
            ids = {r['id'] for r in definition.get('rubric', []) if r['kind'] == kind}
            if not ids:
                continue
            scores = []
            for row in rows:
                verdicts = {i['id']: i['pass'] for i in row['judgment']}
                if row['status'] == 'completed-unreviewed' and all(type(verdicts.get(i)) is bool for i in ids):
                    scores.append(sum(verdicts[i] for i in ids) / len(ids))
            entry['judgment_by_kind'][kind] = {**spread(scores),
                                               'unknown_attempts': len(rows) - len(scores)}
        results.append(entry)
    return results


def report(output):
    records = [read_json(p) for p in sorted(Path(output).glob('*.record.json'))]
    frozen_path = Path(output) / 'frozen.json'
    frozen = read_json(frozen_path) if frozen_path.exists() else {}
    expected = len(frozen.get('cases', [])) * len(frozen.get('variants', [])) * frozen.get('repeats', 1)
    summaries = []
    for r in records:
        events = r.get('interactions', [])
        summaries.append({'id': r['id'], 'case': r.get('case'), 'variant': r.get('variant'),
                          'status': r['status'], 'error': r.get('error'),
                          'checks': r.get('checks', {}),
                          'judgment': [{'id': i['id'], 'pass': i['pass']} for i in r.get('judgment', {}).get('items', [])],
                          'duration_seconds': r.get('duration_seconds'),
                          'information_requests': len(events),
                          'facts_delivered': len({f for event in events for f in event['fact_ids']}),
                          'channels': {ch: sum(event['channel'] == ch for event in events) for ch in ('questions', 'placeholders')}})
    return {'status': 'incomplete' if not records or len(records) != expected or any(r['status'] != 'completed-unreviewed' for r in records) else 'completed-unreviewed', 'records': summaries,
            'by_case_variant': repeated_results(summaries, frozen),
            'note': 'Completed execution is not a passing assessment. Ranges are descriptive, not confidence intervals or equivalence tests; never trade away required-condition failures for an average. Raw records preserve information flow. Report omits private answers and deliverables; inspecting those consumes heldout confidentiality.'}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('mode', choices=['plan', 'preflight', 'run', 'report'])
    parser.add_argument('spec', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        spec = freeze(args.spec)
        if args.mode == 'plan':
            result = {'trials': len(spec['cases']) * len(spec['variants']) * spec.get('repeats', 1),
                      'limits': spec['limits'], 'model_calls_made': 0,
                      'limitations': ['Frozen deterministic regex user simulator, not a real user.',
                                      'All assisted variants use the same JSON response protocol.',
                                      'Call ceiling counts CLI invocations; native internal inference counts may be unknown.']}
        elif args.mode == 'report':
            result = report(args.output)
        else:
            campaign = Campaign(spec, args.output)
            result = campaign.preflight() if args.mode == 'preflight' else campaign.run()
        print(json.dumps(result, indent=2))
        return 2 if isinstance(result, dict) and result.get('status') == 'incomplete' else 0
    except (OSError, ValueError, RuntimeError) as exc:
        print(json.dumps({'status': 'incomplete', 'reason': str(exc)}), file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
