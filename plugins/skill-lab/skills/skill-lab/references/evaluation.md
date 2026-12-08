# Evaluation

## Match evidence to the question

State the benefit under test before selecting comparisons. For a prompt-writing skill, raw human request versus assisted request measures the complete assistance experience. General-model prompt improvement versus skill-assisted improvement measures the skill's incremental benefit. Original versus simplified skill measures a different claim. None is a universal baseline.

Reuse realistic cases and known failures. Separate activation, outcome correctness, user-specific fit, mandatory procedure and subjective utility. Include relevant near misses for routing; do not invent a fixed number of cases. Test artifacts at their downstream use where that is the claimed benefit: run generated prompts, execute generated code and inspect rendered documents when visual quality matters.

Define the downstream adapter for the artifact's actual role. A system prompt needs representative messages with that prompt installed as system instructions; a workflow needs its actual outputs or effects checked. The bundled experiment runner currently executes prompts as user requests, not as system instructions: use a suitable runner for role-sensitive claims. Do not equate success on one adapter with another.

Define the rubric and available information before seeing outputs. Verify rubric consistency with the requirements (for example a 250-word maximum must not become 300). Do not require one exact answer where several decisions are defensible. Counts of citations or file presence are limited checks, not proof of correct analysis. Calibrate subjective judging on examples; blind labels where feasible and check decisive factual claims.

## Interaction and isolation

Account for every channel of information and user effort: questions, placeholder completion, retrieved files, review and manual edits. Placeholder filling is an explicit interaction under the same answering policy; never give a repair model the whole private answer sheet and then claim those facts were not supplied. Preserve prompts before and after transformations, with fact IDs and recipient stages. Questions alone undercount assistance.

Include simple tasks where asking or extra structure adds friction without benefit. Do not prescribe always asking based on one successful task. Compare versions that answer a specific question; fewer words, fewer user interactions and better results are separate measures.

Use real interaction or a frozen answer sheet that supplies only relevant facts when asked. Apply the same answering policy across candidates; log the facts each acquired. Different facts discovered through different questions can be the effect being measured. A fixed transcript tests a later stage, not the skill's ability to ask useful questions.

Specify how a run recognises a question, a finished artifact or a mixed reply. A missing code fence is not evidence that no prompt was delivered. Structured transport can change behavior; a classifier is an alternative, but must be checked on labelled examples including mixed/ambiguous replies, with uncertain decisions kept incomplete. Count classifier calls and audit any fact it adds or drops. Test native-format behavior separately before generalising from an adapted protocol. Simulated users can be more literal and patient than people; sample fact deliveries against the answering policy, rather than trusting self-reported fact IDs alone.

Use fresh workspaces and inspect what the baseline could see. Denying the Skill tool is not enough if the skill's description, conversation, memory or files still reveal the intervention. Do not claim a clean no-skill comparison without verified separation. Keep answers and rubrics outside executor-visible fixtures. Instructional separation is weaker than a sandbox boundary; label it honestly.

A separate profile, excluded target skill, restricted filesystem and actual container isolation are different properties. Probe permitted reads, forbidden answer-key and cross-trial reads, available skills and native tool events before using an experimental label. Built-in capabilities may remain; disclose them and keep them equivalent across variants. An unverified boundary makes this a rehearsal, not a sealed experiment.

## Use installed runners

For multistage prompt-assistance comparisons, the plugin supplies `../../scripts/experiment.py` (path relative to the skill root). Its `plan` subcommand calls no model; `preflight` performs explicit subscription and boundary probes; `run` requires verified target boundaries; `report` reads saved evidence. Inspect `--help` for the specification. This is a deterministic answering-policy simulator, not human interaction, and its shared response protocol can influence all assisted variants. Judge outputs must contain exactly the frozen rubric identities. Completed execution and a successful preflight do not automatically mean passing quality or container security.

For a simpler instruction-guided rehearsal use `../../scripts/pilot.py --help`, with explicit cases and the skill root. Native discovery is a separate observation mode; inspect actual skill calls. The tools work from installed plugin resources outside this repository. Do not copy a second harness into the target skill.

Claude: inspect `claude plugin eval --help`. Use its supported case format and native results when suitable. Native plugin eval and other skill-creator case formats are not interchangeable. Pin available model and judge identifiers, retain tool grants, keep reports local with `--no-publish`, and use existing subscription authentication. Do not use `--bare` for subscription validation: it excludes OAuth/keychain authentication. Setup scripts and real services require their own explicit grants; inspect their execution boundary first.

Codex: inspect `codex exec --help`. A fresh workspace with explicit skill context and `--json` produces observable execution evidence using normal authentication. Explicitly injected instructions test body behavior, not automatic discovery. Test actual discovery separately in a temporary skill installation using supported configuration; if isolation cannot be verified, report discovery or baseline comparison as unverified. Do not disable sandboxing for convenience.

Record exact reported model, harness version, relevant effort/settings, tool availability and case identity. If the CLI does not reveal the resolved model, record unknown rather than copying an assumed default. Rate limits, unavailable models or blocked tools are incomplete runs, not behavioral failures or evidence of success. Stop and report; never silently change providers.

## Record and compare

Native results and transcripts remain authoritative. `../../scripts/evidence.py --help` describes a small summary format referencing them. It is not a new eval runner or an automatic judge. Score cases against frozen criteria and cite evidence before recording the result. Keep required failures explicit. Include the relevant source snapshot, including scripts, not just SKILL.md.

Compare identical cases/evaluators/scoring conditions. An explicit subset comparison checks matching case results; never compare a smoke subset's mean with a full suite's mean. A model/harness change is an intentional configuration comparison, not proof of skill-only improvement. Leave partial runs and skipped graders out of claims about trends. Keep failed experiments for diagnosis without publishing private evidence.

One run is a pilot. Repeat variable results and important boundaries before relying on them. Report sample sizes and remaining uncertainty; a single success is not a universal guarantee.

Measure repeatability as well as mean quality: per-use-case results, observed failures, range across repetitions, variation in facts obtained and user effort. Reduced variance can be useful even when mean quality ties. A range from two or three trials is not a confidence interval; a difference exceeding that range is a screening heuristic, not statistical proof. Set practically meaningful acceptance criteria before running. A small-sample tie does not establish equivalence or non-inferiority.

Investigate surprises before adopting a version: inspect the information path, parser/classifier, role adapter and judge as well as the candidate. Keep affected results, document the defect and rerun affected baselines under the corrected evaluator. Different judge models from the same family still share biases. Preserve old cases as regression controls; use fresh confirmation to support generalisation after tuning.
