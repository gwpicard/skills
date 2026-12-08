# Skill Lab acceptance rehearsals

`<local-evidence>` stands for a folder on the maintainer's machine. Run outputs and evidence stay there and are not committed.

These are neutral maintainer fixtures, not a required layout for skills made by Skill Lab. `cases.json` contains realistic requests, files and separate human rubrics. Raw private session material is not included.

## Run using existing subscriptions

```sh
python3 maintainer-tests/skill-lab/run_pilot.py --harness claude --case narrow-review --dry-run
python3 maintainer-tests/skill-lab/run_pilot.py --harness claude --case all --output "${TMPDIR:-/tmp}/skill-lab-validation"
python3 maintainer-tests/skill-lab/run_pilot.py --harness codex --case all --output "${TMPDIR:-/tmp}/skill-lab-validation"
```

Use the same output directory sequentially to share the 90-minute/40-attempt campaign ceiling. Do not run simultaneous processes against the same directory. `--case` can be repeated; `--model` requests a model supported by your existing account. A completed command is **not a passing evaluation**. No API billing setup or permission bypass is used. Subscription rate limits, authentication errors and unavailable models remain failed or incomplete evidence; never switch providers silently.

Before launching, the driver removes inherited API keys, alternative provider settings and environment token overrides, then checks the normal stored login using `claude auth status --json` or `codex login status`. Only positive Claude.ai/first-party or ChatGPT login evidence permits execution. API/provider, unknown or unauthenticated modes stop without launching a model. Preflight records the mode and removed variable **names**, never values or raw auth output. Normal stored subscription authentication is preserved.

Each attempt has a fresh `workspace/` with case files, the exact submitted prompt, native stdout JSONL, stderr, extracted final text and an unreviewed metadata record. Rubrics are outside the execution workspace and are never included in the submitted prompt. Prompts explicitly prohibit inspecting parent folders, other skills, accounts or services. This instruction is not an OS isolation guarantee. The CLI process group is terminated on timeout to avoid orphan children.

The runner injects the entry point and supporting references as context. This tests instruction-guided task behavior, **not installation, implicit activation or selective reference loading**. Claude disables skills/commands and uses restricted file tools; Codex disables user configuration but may still expose inherited harness context. `--without-skill` omits injection; inspect native exposure before treating it as a valid baseline. If a candidate skill, its description or desired answer leaked into baseline context, mark that comparison invalid.

Model identities are extracted only when native events expose them. An explicitly requested model is recorded separately from an observed identity; absent observation stays unknown. Raw evidence is authoritative. Tool access can differ between harnesses, so an outcome difference alone is not attributable to the skill.

Run metadata fingerprints the whole supplied skill directory, including scripts, and records the relative source-file hashes. It separately fingerprints the frozen suite, case input and rubric. Source identity therefore changes when a script changes even though scripts are not injected as prose. Hashes establish identity, not proof that the script was executed.

`routing.json` supplies positive and neighboring negative requests for a separate native-discovery rehearsal. The injected pilot intentionally disables Skill calls, so it cannot produce routing evidence. Run those requests in a discovery-enabled environment and inspect actual tool invocation and the installed description list, including competing legacy skills.

## Review results

Read `rubric.json`, final output, generated artifacts and relevant native tool events. For each criterion, record pass, fail or unknown with an evidence path or quotation. Check actual files rather than trusting claims that an edit/test happened. Treat a plan for testing as a plan, not completed execution. Do not grade using heading matches or keyword counts.

Keep hard requirements separate from subjective quality. Where output merely proposes a mock approval check, inspect or execute its negative cases before claiming enforcement. The interactive fixture tests evaluation design; it does not by itself prove a live clarification conversation or downstream reporting gain. Repeat critical tasks with fresh inputs, including a held-out task, before broad reliability claims.

The capability matrix must distinguish implemented guidance, a successful observed demonstration and unverified behavior. Optimisation, adaptation and activation need their own experiments; prose describing those capabilities is insufficient proof.

## Development checks

`optimisation_probe.py --output "${TMPDIR:-/tmp}/skill-lab-streamline-probe"` runs a separate four-execution stock-alert comparison through the Codex subscription. It has a ten-minute/four-attempt ceiling, checks exact JSON and observable forbidden tool use, and saves source and raw evidence. The concise candidate is handwritten, not the result of feedback search. Both inputs were authored with the candidate: the input internally labelled `heldout` is a frozen confirmation input, not a blinded holdout. This smoke cannot establish statistical equivalence, general optimisation quality or cheaper-model parity.

```sh
python3 -m unittest discover -s maintainer-tests/skill-lab -p 'test_*.py' -v
uv run --with pyyaml python "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-creator/scripts/quick_validate.py" plugins/skill-lab/skills/skill-lab
```

Keep raw pilot evidence outside the repository. Commit only neutral fixtures and a concise, accurate assessment with limitations. Do not commit authentication data, private transcripts or copied client examples.
