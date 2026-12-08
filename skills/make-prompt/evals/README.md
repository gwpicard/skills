# make-prompt evals

A sealed, two-stage eval that asks one question: does a prompt made with this skill lead to a better end result than what the person would have typed?

## How it works

1. **Stage 1.** Each version receives `Make a prompt from this: <raw_request>`. If it asks questions, a simulated person answers. The simulated person knows only the task's `answer_sheet.md` and answers only what is asked. Blanks in a template count as questions and follow the same rule. The facts the person gives are logged.
2. **Stage 2.** The finished prompt runs in a fresh folder that holds only the task's materials. For a system-prompt task, it answers four test messages as the system prompt.
3. **Scoring.** Each output is checked with regular expressions (`exact_checks` in `task.json`). One blind judge per task, on a different model, also scores every output against `rubric.md`. Rubric items are labelled A (careful work, no private facts needed) or B (needs a fact from the answer sheet).

**Versions:**

- `raw`: the one-line request, run as is. This is what the person would do without help.
- `noskill`: Claude asked to make a prompt, with nothing loaded.
- One entry per skill variant in `arms/<round>/arms.json`.

**Isolation.** Every model call uses a separate Claude profile (`CLAUDE_CONFIG_DIR`, default `~/.claude-eval`) with no skills, `CLAUDE.md`, memory or hooks of yours. Each call also has:

- a fresh temporary working folder;
- `--strict-mcp-config`;
- a fixed tool list;
- `--permission-prompts none`, so a read outside the folder is refused.

Skill variants load as single-skill plugins with `--plugin-dir`. Claude Code's built-in skills and skills synced from the claude.ai account remain in every version alike. The run records any skill call by name.

## Run it

One-time setup: create the profile and log in.

```
CLAUDE_CONFIG_DIR=~/.claude-eval claude auth login
```

Then run it. Run the practice task first, and use `--dry-run` to list the calls without making them:

```
python3 run_eval.py --tasks tasks/selftest --arms arms/round2/arms.json --out /tmp/mp-eval --runs 1 --only-arm P-current
python3 run_eval.py --tasks tasks/round2 --arms arms/round2/arms.json --out /tmp/mp-eval --runs 3 --workers 4
```

Environment variables:

- `EVAL_PROFILE`: profile folder (default `~/.claude-eval`).
- `EVAL_TASK_MODEL`: model for stage 1 and stage 2 (default `opus`).
- `EVAL_AUX_MODEL`: model for the simulated person, the classifier and the judge (default `sonnet`).
- `EVAL_TMP`: working folders (default the system temporary folder).

Runs already finished are skipped, so you can stop a run and start it again. The printed summary gives scores, question rounds and facts drawn out per version. Full transcripts are in `<out>/runs/`; judge scores are in `<out>/results/`.

**Cost:** about $0.15 to $0.70 per run at list price. A round of 4 versions × 3 tasks × 3 runs, plus a control at 2 runs, cost about $16.

## Tasks

- **`tasks/round1/`** and **`tasks/round2/`**: tasks written by a separate agent that never saw the skill:
  - a system prompt;
  - a writing brief or an agent brief;
  - a simple, fully described job.
- **`tasks/control/tickets-triage`**: the first task, which the skill was rewritten against. Keep it as a control, not as evidence.
- **`tasks/selftest/demo`**: a tiny practice task.

**These tasks are no longer held out.** They, the transcripts and the judge notes have all been read. To test a new version of the skill fairly, have an agent that has not seen the skill write new tasks.

## Results, 8 December 2026

Scores are the mean of 3 runs; ranges are in brackets. Higher is better.

**Round 1** (`results/round1-*`). Skill versions: C, the rewrite after the first test; V2, C without the six question categories; V3, V2 with permission to skip.

| Task (max) | raw | noskill | C | V2 | V3 |
|---|---|---|---|---|---|
| Letter brief (12) | 5.0 | 6.0 | 9.7 | 10.0 | 10.0 |
| System prompt (12) | 4.0 | 11.0* | 8.0 | 9.7 | 10.7 |
| Simple CSV job (11) | 10.0 | 11.0 | 10.3 | 10.0 | 10.3 |
| Control (14) | 8.0 | 6.0 | 13.5 | 13.0 | 13.5 |

\* Inflated by a harness bug: a placeholder-filling step handed `noskill` the whole answer sheet. See `results/round1-diagnosis-makerspace.md`. The bug is fixed.

**Round 2** (`results/round2-*`), with the fixed harness. Skill versions: P, V2 plus the step "ask what it is for first, stop if the task is small"; PT, P plus "name the topics in each question".

| Task (max) | raw | noskill | P | PT |
|---|---|---|---|---|
| Agent brief (12) | 3.3 | 8.0 (5–11) | **12.0 (12–12)** | 12.0 |
| System prompt (12) | 1.0 | 11.7 | 11.3 | 11.3 |
| Simple job (11) | 10.7 | 10.0 | 11.0 | 10.3 |
| Control (14) | 9.0 | 8.0 | **13.5** | 13.5 |

**What the results show:**

- The gain comes from facts only the person knows, not from prompt craft. The one-line request already gets the careful-work (A) items right.
- The skill asked in every run and drew out nearly the same facts each time. `noskill` varied from run to run.
- For system prompts, `noskill` writes a template with blanks. Filling the blanks supplies the same facts, so the two tie.
- On the simple task, P asked one question. The C version had asked 8 to 11 on a similar task.
- The six question categories (C against V2) and "name the topics" (P against PT) made no difference. Both were dropped. The shipped `SKILL.md` is version P.

## Pitfalls found while building this

- **The first comparison was unfair.** It compared Claude-with-skill against Claude-without-skill and judged the prompt text. The fair baseline is what a person would type, judged on the end result.
- **An installed skill can trigger in the baseline.** Run every version in an empty profile.
- **A headless agent assumes no one can answer** and guesses instead of asking. Stage 1 tells every version that the user is present.
- **Every channel that gives the agent the person's facts must follow the same rules and be counted:** questions, template blanks, anything else. An uncounted channel produced a false result in round 1.
- **A reply can deliver a prompt without a code block.** A classifier call decides whether the reply delivers a prompt or asks questions, so that a delivery is not counted as a question.
- **Writing the skill after seeing a test fits the skill to that test.** The six question categories matched the first answer sheet almost item for item and did nothing on new tasks.
