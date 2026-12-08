# Learnings

Each entry records a lesson, the evidence for it, and where it now lives. Evidence is anonymised: "the project" means the source project, not a named client or brand.

Format:

```
## L<number>. <Lesson as an instruction>
Source: <project type, date range, log or record>
Evidence: <what happened, with counts or the user's words>
Lives in: <skill/file>
```

## Source: an agent-instruction review of an agent toolkit's maintainer repository, Nov 2026

Harvested on 17 November 2026 from a draft run of agent-instructions-review and a follow-up session that checked its findings against the repository.

## L1. Verify each instruction-review finding against the repository before reporting it

Check the quote, the facts, every snippet's settings keys, existing CI and required checks, and whether the route the fix guards is ever used.
Evidence: of 10 findings, 4 did not survive the check. Two proposed git hooks duplicated required CI (one check took 1.2 s; the other suite took 10 to 20 minutes, too slow for a hook). One guarded a release command nobody runs locally. One marked lines as derivable that carried a judgement and a pointer to a file an agent would not find. A first draft also offered two settings keys that had not been confirmed.
Lives in: agent-instructions-review/SKILL.md (Verify before reporting).
Status: applied, 17 November 2026.

## L2. Collect the remote's protection state before judging enforcement findings

Query rulesets and `security_and_analysis`, not only classic branch protection.
Evidence: the classic protection endpoint answered "Branch not protected" while rulesets required pull requests and checks and blocked force-pushes on main. The review missed the most serious finding, a gap in the repository's own server-side security settings.
Lives in: agent-instructions-review/SKILL.md (Collect); references/enforcement.md (Checking server-side controls).
Status: applied, 17 November 2026.

## L3. Name the exact way a nested instruction file loads, and reproduce it

Reading one file in the folder shows what the harness loads.
Evidence: the review blamed a template AGENTS.md. Reproduction showed the template CLAUDE.md loaded it through `@AGENTS.md`, so the rename touched different files than estimated. The template also shipped to users, which the review missed.
Lives in: agent-instructions-review/references/checks.md (A14); SKILL.md (Verify before reporting).
Status: applied, 17 November 2026.

## L4. Group review findings into Act, Decide and Drop, and take decisions one at a time

Evidence: the follow-up session's table (new status, act / decide / drop, what the review got wrong) let the owner work through ten findings in order. Decisions that depended on intent, such as a personal setting that allowed unattended merges, were asked one at a time with a recommended option.
Lives in: agent-instructions-review/SKILL.md (Report, Apply on request).
Status: applied, 17 November 2026.

## Source: building and testing make-prompt and be-bitter, 8 December 2026

Four rounds of tests on a prompt-making skill, the last two in a sealed harness: an empty Claude profile, tasks written by an agent that never saw the skill, a simulated user and blind judges. Evidence and transcripts: skills/make-prompt/evals/.

## L5. Test a skill against what the user would do without it, and score the end result

Evidence: the first test compared Claude with the skill against Claude without it, and judged the prompt text. It found no gain. The owner objected: "how is that 'skillless' prompt created? think about how a human would just 'prompt' something". Rerun with the person's one-line request as the baseline, and with each prompt run on data and scored, the skill doubled the score on tasks that needed the person's facts: 12 against 3.3 on an agent brief, 13.5 against 8–9 on the control. The analysis items were already near maximum from the one-liner.
Lives in: be-bitter/SKILL.md (Test it); make-prompt/evals/README.md.
Status: applied, 8 December 2026.

## L6. Judge a revised skill only on tasks that did not shape it

Evidence: after the first test, the skill gained six question categories that matched that test's answer sheet almost item for item. On held-out tasks written by an agent that never saw the skill, the version without the categories scored the same (10.0 against 9.7, 9.7 against 8.0, 10.0 against 10.3). The earlier test had credited the categories with the gain.
Lives in: be-bitter/SKILL.md (Test it: inputs that did not shape the target); make-prompt/evals/README.md (Tasks).
Status: applied, 8 December 2026.

## L7. In a simulated-user eval, give every channel that carries the user's facts the same rules, and count it

Evidence: a step that filled a prompt's placeholders could see the whole answer sheet, followed no "answer only what is asked" rule, and was not counted. The no-skill version wrote templates, received the facts through that step, and appeared to beat the skill on a system-prompt task (11 against 8). Once the step followed the same rules, the two tied. Two related traps from the same harness: a headless agent assumed no one could answer and guessed instead of asking, and a prompt delivered without a code block was counted as a question.
Lives in: make-prompt/evals/run_eval.py; make-prompt/evals/README.md (Pitfalls).
Status: applied, 8 December 2026.

## L8. A prompt-making skill earns its place by asking, consistently, starting with what the result is for

Evidence: across 33 skill runs in the first sealed round, the skill asked every time and drew out nearly the same facts. Claude without it asked rarely, and drew out different facts each time (an agent brief scored 5, 8 and 11 over three runs). Asking what the result is for first cut a simple task to one question, down from 8–11, and kept the top score.
Lives in: make-prompt/SKILL.md.
Status: applied, 8 December 2026.
