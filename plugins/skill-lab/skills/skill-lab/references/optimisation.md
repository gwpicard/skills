# Optimise, streamline and adapt

Choose the objective from the request: better quality, simpler instructions at equivalent quality, cheaper execution, lower latency or acceptable performance across selected environments. Establish protected requirements, use cases, editable scope, target configurations and a total time/attempt limit. Reuse existing authorization; do not launch an unlimited research loop.

## Small experimental loop

Measure the starting point. Inspect failures and propose a candidate with a hypothesis. Screen cheaply on development cases, then check promising candidates against essential regressions. Retain, reject or mark inconclusive. Confirm on unseen cases. Once confirmation cases influence edits they are development data; obtain new confirmation evidence before claiming generalisation.

Choose the suspected bottleneck from evidence. A skill may improve consistency of context gathering rather than the executor's underlying analysis; another may improve a calculation or tool interaction. Do not optimise an already saturated metric while missing the failure that matters. Clarifying purpose is one possible intervention when it changes the task, not a compulsory opening question for every skill.

For interpretable experiments, prefer a focused change per candidate when that can answer the question. A bundled rewrite can still be tested, but cannot identify which line helped. A component showing no benefit on the tested cases is a removal candidate, not proof it is universally useless; interactions between instructions may matter. Compare each version against the protected outcomes, not a preference for shorter text.

Keep the evaluator, protected requirements and hidden cases outside candidate edits. Scripts or checks inside the target skill can be changed when authorised, but the independent acceptance test must remain fixed. If a grading defect needs repair, disclose it and rerun affected baselines. A repaired benchmark is not an apparent candidate gain.

Maintain the best observed candidate and recoverable source changes. Stop on target reached, plateau, resource limit or a consequential unresolved choice. State the tested scope; do not claim the skill is optimal. Successful simplification preserves useful outcomes, not merely fewer words. Do not attribute effects to individual sentences without a controlled comparison.

Record user effort and information supplied through every channel, including placeholders. State decision criteria before running comparisons, and report variation rather than treating a one-point difference as established improvement. Count all model calls, including simulator, execution, repair and judge stages; a trial is not necessarily one call. A larger run is worthwhile only after a zero-inference dry run and one end-to-end practice trial validate the machinery.

## Compare configurations

First test the unchanged skill in selected environments. Adapt where observed failures justify it. Prefer one portable core; retain environment-specific examples or tool guidance only when measured benefit warrants the maintenance cost. If model, harness and skill all change, report the winning bundle rather than claiming the skill caused the gain.

Track skill version, executor model/harness/tools/settings, optimiser model, and evaluator/rubric/judge/cases separately. They are record identities, not mandatory agent roles. Report by use case and include required-condition violations; a pooled average must not conceal a serious failure. Quality floors come before speed/cost tradeoffs when requirements cannot be traded away.

## Adapt for a cheaper model

Use a stronger model on representative development tasks and verify successful outputs and observable tool evidence. The teacher is not ground truth. Run the cheaper executor, diagnose its actual gaps and add the smallest useful support: a verified example, explicit local fact, clearer tool contract, narrow script or check with useful feedback. Do not assume access to private reasoning or copy a long execution transcript into permanent instructions.

Test the adapted cheaper configuration on unseen cases against independent criteria and the verified reference. Count the whole execution: prompt length, checks, retries and any stronger-model fallback. Separate one-time optimisation effort from recurring usage; report break-even assumptions when relevant. If the target cannot meet the floor economically, say so. A larger optimiser writing a skill is not evidence that a smaller executor can run it.

Retest whether scaffolding remains needed as models improve. This is inference-time adaptation, not model-weight training. It does not imply that all intelligence can be transferred into instructions.

## Background patterns, not dependencies

- Autoresearch's narrow change/test/keep-or-discard experiment: https://github.com/karpathy/autoresearch
- GEPA's feedback-driven prompt improvement: https://arxiv.org/abs/2507.19457
- Teacher-assisted prompt examples: https://dspy.ai/current/api/optimizers/BootstrapFewShot/

Borrow the useful patterns; do not require these frameworks or copy an indefinite loop.
