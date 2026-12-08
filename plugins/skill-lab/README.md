# Skill Lab

Experimental local plugin for creating, extracting, reviewing, visualising, testing and improving agent skills and plugins. One main skill chooses the relevant work; supporting references and scripts are loaded as needed. No server, API account or graphical editor is required.

## Use locally

From this repository, load it for a Claude session without changing your installed plugins:

```sh
claude --plugin-dir ./plugins/skill-lab
```

Or register this repository's local marketplace with your host, then install `skill-lab@gwpicard-skills`. Codex supports:

```sh
codex plugin marketplace add /absolute/path/to/this/repository
codex plugin add skill-lab@gwpicard-skills
```

Claude supports `claude plugin install skill-lab --marketplace /absolute/path/to/this/repository`. Check installed CLI help for current flags. Normal user installations are not changed by the maintainer's isolated installation tests.

Examples: “Turn this conversation into a skill”; “Review this skill's actual failure modes”; “Show its scripts and gates”; “Streamline it without losing required behavior”; “Compare execution setups”; “Adapt it for a cheaper model.” General LLM product evaluation remains the separate `evals` skill.

## Tools

- `scripts/pilot.py`: subscription rehearsal or native Claude discovery observation. Requires an explicit case file; completed execution is not a passing grade.
- `scripts/experiment.py`: `plan`, `preflight`, `run`, `report` for bounded interactive comparisons. Run `--help` for the JSON interface. Relative inputs resolve beside the specification. `plan` makes zero model calls. `preflight` makes declared probe calls; `run` requires verified target boundaries.
- `scripts/evidence.py`: `record` and `compare` compact scored summaries referencing native evidence; does not grade artifacts automatically.

The experiment simulator matches natural questions against a frozen answer policy. It logs both questions and placeholder requests and never supplies the whole private fact sheet to an executor. This is an auditable simulator, not a real user. All assisted variants receive the same JSON response protocol, which is an experimental intervention to disclose.

Reports group repetitions by case and variant, with sample counts, means and observed ranges for information requests, facts delivered and assessed rubric categories. Check failures and unknown assessments stay explicit. Future runs also record elapsed CLI-call and trial duration; trial duration includes preparation, execution and judging, not a measurement of human waiting time. Older records without timing remain unknown. These summaries are descriptive, not confidence intervals or proof of equivalence.

Use existing subscriptions. Profiles, target-skill exclusion, file restrictions and container isolation are different properties. Preflight results establish only the measured properties. Codex discovery telemetry may be insufficient for sealed experiments; it remains usable for explicitly labelled rehearsals. Do not silently relax the boundary or switch to API credentials.

Limits default to 90 minutes, 40 trial attempts and 160 managed CLI-call attempts. Simulator/judge stages count when they launch a model. Native internal inference calls may not be exposed; the call counter is not a guaranteed provider-level inference limit. Timeouts terminate child process groups. Keep private evidence outside the package.

## Evidence and migration

See [validation status](../../maintainer-tests/skill-lab/STATUS.md) and [maintainer checks](../../maintainer-tests/skill-lab/README.md). These repository links are maintainer documentation, not runtime dependencies of an installed package.

The previous `skill-authoring`, `eval-skill` and `skill-ops` guidance is consolidated here. Only the explicit authoring migration shortcut remains active for one release. Recoverable legacy sources are archived with the maintainer tests. `make-prompt` and `be-bitter` remain independent skills and experimental subjects; candidate generation does not edit their source.
