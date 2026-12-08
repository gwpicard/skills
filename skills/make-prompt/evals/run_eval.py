#!/usr/bin/env python3
"""Sealed two-stage eval for prompt-making skills.

Stage 1: an arm turns "Make a prompt from this: <raw_request>" into a prompt. If it asks
questions, a simulated user (who knows only answer_sheet.md) answers, and the session resumes.
Stage 2: the finished prompt runs in a fresh folder holding only the task's materials.
Scoring: exact regex checks plus one blind judge per task (different model) on the rubric.

Every model call uses CLAUDE_CONFIG_DIR=$EVAL_PROFILE (an empty, logged-in profile), a fresh
temp working dir, --strict-mcp-config, a fixed tool list and --permission-prompts none, so a
run cannot load the user's skills, CLAUDE.md, memory, hooks or MCP servers, and cannot read
outside its folder. Skill arms load exactly one skill via --plugin-dir.

The coordinator stays blind: this script prints only aggregate numbers. Task content, prompts,
outputs and judge notes are written under runs/ and results/.

Usage:
  run_eval.py --tasks DIR --arms arms.json --out DIR [--runs 2] [--only-task T] [--only-arm A]
              [--workers 4] [--dry-run] [--no-judge]
arms.json: [{"name": "raw", "type": "raw"}, {"name": "noskill", "type": "noskill"},
            {"name": "current", "type": "skill", "skill_file": "/abs/SKILL.md"}]
"""
import argparse, concurrent.futures as cf, json, os, random, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path

PROFILE = os.path.expanduser(os.environ.get("EVAL_PROFILE", "~/.claude-eval"))
TASK_MODEL = os.environ.get("EVAL_TASK_MODEL", "opus")
AUX_MODEL = os.environ.get("EVAL_AUX_MODEL", "sonnet")   # simulated user, placeholder filling, judge
TIMEOUT = 900
DRY = False
SCRATCH = Path(os.environ.get("EVAL_TMP", Path(tempfile.gettempdir()) / "make-prompt-eval"))


def claude(args, prompt, cwd, stream=False):
    """Run one headless call in the eval profile. Returns (result_text, session_id, tool_names, cost)."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE_CODE_") and k != "ANTHROPIC_API_KEY"}
    env["CLAUDE_CONFIG_DIR"] = PROFILE
    fmt = ["--output-format", "stream-json", "--verbose"] if stream else ["--output-format", "json"]
    cmd = ["claude", "-p", *fmt, "--strict-mcp-config", "--permission-prompts", "none", *args]
    if DRY:
        print("DRY:", " ".join(a if len(a) < 60 else a[:57] + "..." for a in cmd), f"(cwd={cwd})")
        return "```\nDRY RUN PROMPT\n```", "dry-session", [], 0.0
    p = subprocess.run(cmd, input=prompt, capture_output=True, text=True, cwd=cwd, env=env, timeout=TIMEOUT)
    tools, result, sid, cost = [], None, None, 0.0
    lines = p.stdout.strip().splitlines() if stream else [p.stdout]
    for line in lines:
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if ev.get("type") == "assistant":
            for c in ev.get("message", {}).get("content", []):
                if c.get("type") == "tool_use":
                    tools.append(c.get("name") + (":" + str(c.get("input", {}).get("skill", "")) if c.get("name") == "Skill" else ""))
        if ev.get("type") == "result":
            result, sid, cost = ev.get("result"), ev.get("session_id"), ev.get("total_cost_usd") or 0.0
            if ev.get("is_error"):
                raise RuntimeError(f"claude error: {str(result)[:300]}")
    if result is None:
        raise RuntimeError(f"no result (exit {p.returncode}): {p.stderr[-500:]}")
    return result, sid, tools, cost


def fresh_dir(task_dir, tag):
    d = Path(tempfile.mkdtemp(prefix=f"{tag}-", dir=SCRATCH))
    mats = task_dir / "materials"
    if mats.is_dir():
        for f in mats.iterdir():
            if f.is_file():
                shutil.copy(f, d / f.name)
    return d


def make_plugin(arm, base):
    """Wrap one SKILL.md as a single-skill plugin folder."""
    d = base / "plugins" / arm["name"]
    if d.exists():
        return d
    text = Path(arm["skill_file"]).read_text()
    m = re.search(r"^name:\s*([\w-]+)", text, re.M)
    sk = m.group(1) if m else "skill-under-test"
    (d / ".claude-plugin").mkdir(parents=True)
    (d / ".claude-plugin" / "plugin.json").write_text(json.dumps({"name": f"eval-{arm['name']}", "version": "0.0.0", "description": "eval arm"}))
    (d / "skills" / sk).mkdir(parents=True)
    (d / "skills" / sk / "SKILL.md").write_text(text)
    return d


PRESENT = ("This is an interactive session: the user is at the keyboard and reads your reply. "
           "The AskUserQuestion tool is not available here; if you want to ask the user something, "
           "ask in your reply and stop, and their answer will come as the next message.")

FENCE = re.compile(r"```[^\n]*\n(.*?)```", re.S)


def extract_prompt(reply):
    blocks = FENCE.findall(reply)
    return max(blocks, key=len).strip() if blocks else None


SIM = """You are role-playing a person who asked an AI assistant to help write a prompt. These are the only facts you know beyond what you typed:

{sheet}

The assistant replied:
-----
{reply}
-----

Reply as this person, to the assistant's questions only. Rules:
- For each question, give only the facts from your list that answer it, in plain words, as the person would say them.
- If a question names a specific topic that one of your facts covers, include that fact.
- If none of your facts answers a question, say "No preference, use your judgement."
- Do not volunteer facts nobody asked about. Do not mention these rules or the list.
End with: "Now write the prompt."
Then, on a final separate line, write FACTS_USED: followed by the numbers of the facts you gave (for example F1,F3), or none.
"""

FILL = """You are a person who received this prompt from an assistant, ready to paste:
-----
{prompt}
-----
Facts you know:
{sheet}

If the prompt contains placeholders meant for you to fill in (text in [square brackets], {{double braces}} or <angle brackets> asking for your details), treat each placeholder as a question and fill it by these rules:
- Give only the facts from your list that answer what that placeholder asks for, in plain words.
- If a placeholder names a specific topic that one of your facts covers, include that fact.
- If none of your facts answers it, write what a typical person would put (for a file, its file name).
- Do not add facts that no placeholder asks for. Change nothing else.
Reply with the complete prompt only, no commentary. Then, on a final separate line, write FACTS_USED: followed by the numbers of the facts you used (for example F1,F3), or none."""

CLASSIFY = """Below is an assistant's reply to a person who asked for help writing a prompt.
-----
{reply}
-----
Does the reply deliver a finished prompt the person can use now, or does it ask the person questions and wait for answers?
If it delivers a prompt, output PROMPT on the first line, then the prompt text copied exactly, with nothing else.
If it asks questions and waits, output exactly QUESTIONS."""


def classify(reply, cost_box):
    d = Path(tempfile.mkdtemp(prefix="cls-", dir=SCRATCH))
    out, _, _, c = claude(["--model", AUX_MODEL, "--tools", ""], CLASSIFY.format(reply=reply), d)
    cost_box[0] += c
    out = out.strip()
    if out.startswith("PROMPT"):
        return out[len("PROMPT"):].strip() or None
    return None


PLACEHOLDER = re.compile(r"\[[^\]\n]{3,80}\]|\{\{[^}\n]{2,120}\}\}|<[A-Za-z][^>\n]* [^>\n]{1,80}>")  # <tag> without a space is markup, not a blank


def stage1(task, task_dir, arm, base, run_dir):
    """Return (prompt, n_question_rounds, skill_calls, cost)."""
    raw = task["raw_request"]
    if arm["type"] == "raw":
        return raw, 0, [], 0.0, [], 0, []
    sheet = (task_dir / "answer_sheet.md").read_text()
    cwd = fresh_dir(task_dir, "s1")
    args = ["--model", TASK_MODEL, "--append-system-prompt", PRESENT, "--tools", "Read,Glob,Grep,Skill"]
    if arm["type"] == "skill":
        args += ["--plugin-dir", str(make_plugin(arm, base))]
    request = f"Make a prompt from this: {raw}"
    log, cost, skills, rounds = [f"USER: {request}"], 0.0, [], 0
    facts_used, n_questions, fill_used = [], 0, []
    reply, sid, tools, c = claude(args, request, cwd, stream=True)
    cost += c; skills += [t for t in tools if t.startswith("Skill")]; log.append(f"ASSISTANT: {reply}")
    box = [0.0]
    prompt = extract_prompt(reply) or classify(reply, box)
    while prompt is None and rounds < 3:
        rounds += 1
        sim_cwd = Path(tempfile.mkdtemp(prefix="sim-", dir=SCRATCH))
        answers, _, _, c = claude(["--model", AUX_MODEL, "--tools", ""], SIM.format(sheet=sheet, reply=reply), sim_cwd)
        m = re.search(r"^FACTS_USED:\s*(.*)$", answers, re.M)
        facts = re.findall(r"F\d+", m.group(1)) if m else []
        facts_used.extend(f for f in facts if f not in facts_used)
        answers = re.sub(r"^FACTS_USED:.*$", "", answers, flags=re.M).strip()
        n_questions += len(re.findall(r"\?", reply))
        cost += c; log.append(f"USER (simulated): {answers}\n[facts used: {', '.join(facts) or 'none'}]")
        reply, sid, tools, c = claude(args + ["--resume", sid], answers, cwd, stream=True)
        cost += c; skills += [t for t in tools if t.startswith("Skill")]; log.append(f"ASSISTANT: {reply}")
        prompt = extract_prompt(reply) or classify(reply, box)
    cost += box[0]
    if prompt is None:
        prompt = reply.strip()
    if PLACEHOLDER.search(prompt):
        sim_cwd = Path(tempfile.mkdtemp(prefix="fill-", dir=SCRATCH))
        filled, _, _, c = claude(["--model", AUX_MODEL, "--tools", ""], FILL.format(prompt=prompt, sheet=sheet), sim_cwd)
        m = re.search(r"^FACTS_USED:\s*(.*)$", filled, re.M)
        ffacts = re.findall(r"F\d+", m.group(1)) if m else []
        facts_used.extend(f for f in ffacts if f not in facts_used)
        fill_used.extend(ffacts)
        filled = re.sub(r"^FACTS_USED:.*$", "", filled, flags=re.M).strip()
        cost += c; log.append(f"USER filled placeholders:\n{filled}\n[facts used: {', '.join(ffacts) or 'none'}]")
        prompt = (extract_prompt(filled) or filled).strip()
    (run_dir / "stage1.log").write_text("\n\n".join(log))
    return prompt, rounds, skills, cost, facts_used, n_questions, fill_used


def stage2(task, task_dir, prompt):
    mode = task["stage2"]["mode"]
    if mode == "single":
        cwd = fresh_dir(task_dir, "s2")
        out, _, _, c = claude(["--model", TASK_MODEL, "--tools", "Read,Glob,Grep"], prompt, cwd)
        return out, c
    outs, cost = [], 0.0
    for i, msg in enumerate(task["stage2"]["inputs"], 1):
        cwd = fresh_dir(task_dir, "s2c")
        out, _, _, c = claude(["--model", TASK_MODEL, "--tools", "", "--system-prompt", prompt], msg, cwd)
        cost += c
        outs.append(f"### Test message {i}\nUSER: {msg}\n\nASSISTANT: {out}")
    return "\n\n".join(outs), cost


def exact_checks(task, text):
    res = {}
    for ch in task.get("exact_checks", []):
        flags = re.I if "i" in ch.get("flags", "") else 0
        found = re.search(ch["pattern"], text, flags) is not None
        res[ch["name"]] = int(found == (ch["expect"] == "present"))
    return res


def one_run(task_name, task_dir, task, arm, r, base):
    run_dir = base / "runs" / task_name / arm["name"] / f"r{r}"
    run_dir.mkdir(parents=True, exist_ok=True)
    done = run_dir / "record.json"
    if done.exists():
        return json.loads(done.read_text())
    t0 = time.time()
    prompt, rounds, skills, c1, facts, nq, ffill = stage1(task, task_dir, arm, base, run_dir)
    (run_dir / "prompt.txt").write_text(prompt)
    out, c2 = stage2(task, task_dir, prompt)
    (run_dir / "stage2.txt").write_text(out)
    rec = {"task": task_name, "arm": arm["name"], "run": r, "question_rounds": rounds, "question_marks": nq, "facts_elicited": facts, "facts_via_placeholders": ffill, "skill_calls": skills,
           "prompt_words": len(prompt.split()), "checks": exact_checks(task, out),
           "cost_usd": round(c1 + c2, 4), "seconds": round(time.time() - t0)}
    if not DRY:
        done.write_text(json.dumps(rec, indent=1))
    return rec


JUDGE = """You are scoring outputs blind against a rubric. You do not know how each output was produced.

The request the person typed: {raw}

The person's private facts (answer sheet):
{sheet}

Rubric (score each item 1 or 0; items are labelled A or B):
{rubric}

Materials the work was based on:
{materials}

Outputs to score:
{outputs}

Some outputs contain notes addressed to the person who ran the assistant as well as the deliverable meant for the reader. Score the deliverable; use the notes only for items about analysis or facts. Score every output on every rubric item, strictly and consistently. Reply with JSON only, in this shape:
{{"<label>": {{"items": [{{"item": "<item id>", "label": "A or B", "score": 0 or 1, "why": "<few words>"}}], "worst": "<its most important failure, one line>"}}}}"""


def judge_task(task_name, task_dir, task, recs, base):
    sheet = (task_dir / "answer_sheet.md").read_text()
    rubric = (task_dir / "rubric.md").read_text()
    mats = []
    md = task_dir / "materials"
    if md.is_dir():
        for f in sorted(md.iterdir()):
            mats.append(f"--- {f.name} ---\n{f.read_text()[:20000]}")
    rng = random.Random(f"{task_name}-blind")
    order = list(range(len(recs)))
    rng.shuffle(order)
    labels, blocks = {}, []
    for i, idx in enumerate(order, 1):
        rec = recs[idx]
        lab = f"X{i:02d}"
        labels[lab] = idx
        text = (base / "runs" / task_name / rec["arm"] / f"r{rec['run']}" / "stage2.txt").read_text()
        blocks.append(f"===== {lab} =====\n{text}")
    prompt = JUDGE.format(raw=task["raw_request"], sheet=sheet, rubric=rubric,
                          materials="\n\n".join(mats) or "(none)", outputs="\n\n".join(blocks))
    jd = Path(tempfile.mkdtemp(prefix="judge-", dir=SCRATCH))
    out, _, _, cost = claude(["--model", AUX_MODEL, "--tools", ""], prompt, jd)
    m = re.search(r"\{.*\}", out, re.S)
    data = json.loads(m.group(0))
    (base / "results").mkdir(exist_ok=True)
    (base / "results" / f"judge-{task_name}.json").write_text(json.dumps({"labels": {k: [recs[v]["arm"], recs[v]["run"]] for k, v in labels.items()}, "scores": data}, indent=1))
    for lab, idx in labels.items():
        items = data.get(lab, {}).get("items", [])
        recs[idx]["A"] = sum(i["score"] for i in items if i.get("label", "").upper().startswith("A"))
        recs[idx]["A_max"] = sum(1 for i in items if i.get("label", "").upper().startswith("A"))
        recs[idx]["B"] = sum(i["score"] for i in items if i.get("label", "").upper().startswith("B"))
        recs[idx]["B_max"] = sum(1 for i in items if i.get("label", "").upper().startswith("B"))
    return cost


def main():
    global DRY
    ap = argparse.ArgumentParser()
    ap.add_argument("--tasks", required=True); ap.add_argument("--arms", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--runs", type=int, default=2); ap.add_argument("--only-task"); ap.add_argument("--only-arm")
    ap.add_argument("--workers", type=int, default=4); ap.add_argument("--dry-run", action="store_true"); ap.add_argument("--no-judge", action="store_true")
    a = ap.parse_args()
    DRY = a.dry_run
    SCRATCH.mkdir(parents=True, exist_ok=True)
    base = Path(a.out).resolve(); base.mkdir(parents=True, exist_ok=True)
    arms = json.loads(Path(a.arms).read_text())
    for arm in arms:  # skill files are relative to the arms file
        if arm.get("skill_file"):
            arm["skill_file"] = str((Path(a.arms).resolve().parent / arm["skill_file"]).resolve())
    if a.only_arm:
        arms = [x for x in arms if x["name"] == a.only_arm]
    tasks = {}
    for td in sorted(Path(a.tasks).iterdir()):
        if (td / "task.json").exists() and (not a.only_task or td.name == a.only_task):
            tasks[td.name] = (td, json.loads((td / "task.json").read_text()))
    if not DRY and not Path(PROFILE).is_dir():
        sys.exit(f"eval profile {PROFILE} not found; log in with CLAUDE_CONFIG_DIR={PROFILE} claude auth login")
    jobs = [(tn, td, t, arm, r) for tn, (td, t) in tasks.items() for arm in arms for r in range(1, a.runs + 1)]
    print(f"{len(tasks)} tasks x {len(arms)} arms x {a.runs} runs = {len(jobs)} runs (profile {PROFILE}, task model {TASK_MODEL}, aux {AUX_MODEL})")
    recs = []
    if DRY:
        for j in jobs[:2]:
            recs.append(one_run(*j, base))
        return
    with cf.ThreadPoolExecutor(a.workers) as ex:
        futs = {ex.submit(one_run, *j, base): j for j in jobs}
        for f in cf.as_completed(futs):
            j = futs[f]
            try:
                rec = f.result(); recs.append(rec)
                print(f"  done {j[0]}/{j[3]['name']}/r{j[4]}: q-rounds={rec['question_rounds']} skill={len(rec['skill_calls'])} ${rec['cost_usd']}")
            except Exception as e:
                print(f"  FAILED {j[0]}/{j[3]['name']}/r{j[4]}: {e}")
    judge_cost = 0.0
    if not a.no_judge:
        for tn, (td, t) in tasks.items():
            tr = [r for r in recs if r["task"] == tn]
            if tr:
                judge_cost += judge_task(tn, td, t, tr, base)
    (base / "results").mkdir(exist_ok=True)
    (base / "results" / "records.json").write_text(json.dumps(recs, indent=1))
    print("\ntask            arm             run  q  skill  words  A      B      checks  $")
    for r in sorted(recs, key=lambda x: (x["task"], x["arm"], x["run"])):
        ch = f"{sum(r['checks'].values())}/{len(r['checks'])}"
        A = f"{r.get('A','-')}/{r.get('A_max','-')}"; B = f"{r.get('B','-')}/{r.get('B_max','-')}"
        print(f"{r['task'][:15]:15} {r['arm'][:15]:15} {r['run']:3}  {r['question_rounds']}  {len(r['skill_calls']):5}  {r['prompt_words']:5}  {A:6} {B:6} {ch:7} {r['cost_usd']}")
    print("\nper task and arm: mean A+B (range) | mean question rounds | mean facts elicited")
    for tn in sorted({r["task"] for r in recs}):
        for an in [x["name"] for x in arms]:
            rs = [r for r in recs if r["task"] == tn and r["arm"] == an and "A" in r]
            if not rs: continue
            tot = [r["A"] + r["B"] for r in rs]
            print(f"  {tn[:18]:18} {an[:14]:14} {sum(tot)/len(tot):5.1f} ({min(tot)}-{max(tot)})  q {sum(r['question_rounds'] for r in rs)/len(rs):.1f}  facts {sum(len(r['facts_elicited']) for r in rs)/len(rs):.1f}")
    print(f"total cost (list price): ${round(sum(r['cost_usd'] for r in recs) + judge_cost, 2)}")


if __name__ == "__main__":
    main()
