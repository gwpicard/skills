---
name: skill-lab
description: Creates, extracts, reviews, tests, benchmarks, visualises and optimises agent skills and plugins. Use when turning an idea or conversation into a skill, checking skill behavior, comparing skill versions or execution models, adapting a skill for cheaper execution, or inspecting its flow. General prompt writing and evaluation of an LLM product that is not a skill are separate tasks.
---

# Skill Lab

Help the user get an effective, dependable skill with the least necessary instructions and infrastructure.

## Establish the task

Read the target and relevant resources, or establish the desired outcome for a new skill. Reuse supplied context; clarify only consequential gaps. Identify the goal, target, context, requirements, evidence of success and resource limits. Do not turn these into a compulsory interview.

Creation, review, evaluation, comparison, visualisation, optimisation and packaging are capabilities, not mandatory stages. Choose the work the request needs and stop when that outcome is achieved. A narrow review does not require infrastructure or a live benchmark.

For plugins, consider sibling skills, shared dependencies and handoffs where relevant. Do not assume another skill is installed or force a handoff when the requested work can be completed here.

## Preserve what matters

- **Local knowledge:** private context, policies, preferences, conventions and tool contracts.
- **Requirements:** outcomes, deliverables, permissions, mandatory procedures and genuine failure conditions.
- **Examples and checks:** realistic inputs and observable definitions of success and failure.
- **Evidence:** source provenance, tested configurations and observed results.

These are things to preserve where relevant, not mandatory files. Distinguish required procedures, preferred approaches and open choices. Preserve explicit requirements even when another method seems better. Let the model choose ordinary reasoning and implementation methods.

Do not treat an assistant's suggestion, an incidental success or a past workaround as a permanent user requirement. Keep domain-specific instructions that supply knowledge or protect a real requirement; remove generic advice and unsupported ceremony.

## Choose supporting guidance

Read only the references needed for this task:

- [Authoring](references/authoring.md): greenfield creation, conversation extraction, review, packaging and plugin boundaries.
- [Evaluation](references/evaluation.md): experimental questions, activation, interactions, downstream outcomes, configurations and results.
- [Optimisation](references/optimisation.md): bounded iteration, streamlining, cross-model comparisons and cheaper-model adaptation.
- [Visualisation](references/visualisation.md): source-linked diagrams and conversational editing.

Use the available harness, validators and existing cases before adding tools. Keep detailed runtime documentation in its authoritative source; check the installed command's help before relying on its flags.

## Evidence before conclusions

State the claim being tested and choose evidence that can answer it. A format check does not establish behavior; a good-looking intermediate artifact does not establish downstream success. Exercise consequential user interaction, or disclose what a simulation omits.

For comparisons, establish the baseline, expectations, answering policy, editable scope and limits before interpreting results. Verify the intended separation held: a baseline exposed to the target skill or hidden answers is contaminated. Disclose partial runs and unavailable tools.

Keep the skill snapshot, executor model/harness/settings, optimiser model and evaluator/case set distinct. A changed bundle can improve without showing which component caused it. Small samples are preliminary; changing a whole prompt does not establish individual sentence contributions.

Prefer executable checks for objective properties and evidence-backed human or blind model judgment for subjective quality. Keep required-condition failures separate from aggregate quality. Do not silently relax the requirements or edit the evaluator to make a candidate pass.

After changes, rerun affected checks and essential regressions. Reserve unseen cases for confirming repeatedly optimised candidates. If a grader is wrong, correct it explicitly and rerun affected baselines. Stop at the agreed outcome, plateau or resource limit; report best observed performance, not global optimality.

## Act and deliver

Work within existing authorization. Do not ask again for already-authorised edits or ordinary reversible checks. Resolve limits before launching expensive or unattended work; subscriptions still have usage limits. Do not switch to paid API credentials, publish results or mutate external systems implicitly.

Provide the requested artifact or findings, material changes, supporting evidence, limitations and repeat instructions. Verify claims about file contents or availability against the actual files. Record results with their actual configuration; mark unknowns as unknown. Use native evidence files, with the optional [recorder/comparator](../../scripts/evidence.py) for compact cross-run summaries; do not duplicate transcripts or manufacture measurements.

For new skills and meaningful workflow changes, offer a source-linked flow view; generate one when requested. A diagram describes intended behavior, not a guarantee of execution.
