# Skill Lab implementation and validation

Skill Lab is an experimental candidate, not a graduated replacement for the existing skills. This file records observed evidence, not a general reliability guarantee.

## Implemented

- A 718-word entry point with four selectively loaded references for authoring, evaluation, optimisation and visualisation.
- Creation and conversation extraction; targeted review; outcome-oriented evaluation; configuration comparison; bounded optimisation and cheaper-model adaptation guidance; source-linked diagrams and conversational edits; packaging guidance.
- A standalone standard-library evidence summary recorder/comparator. It does not grade outputs or parse native transcripts automatically.
- Twelve neutral behavioral fixtures, separate human rubrics, fourteen routing prompts and a subscription-only Claude/Codex rehearsal driver.
- Experimental marketplace registration. Legacy skills and their existing installation paths remain intact. General LLM-product evals remain separate.

## Deterministic evidence

- Full skill-creator frontmatter validation passed using temporary PyYAML tooling; the default system Python has no PyYAML.
- 27 unit/integration tests pass: 14 evidence, seven driver, four packaging/resource and two probe-grader checks.
- Recorder tests cover empty/malformed records, partial/skipped/error evidence, numeric and duplicate-case validation, changed evaluator or suite, explicit executor comparisons, smoke subsets, required failures and non-overwriting recording.
- Driver tests cover subscription credential exclusion/preflight, complete source fingerprints, timeout process-group cleanup, campaign limits, separate rubric visibility and native event extraction.
- Main instructions stay below the 1,000-word maintenance target. This checks size, not behavioral quality.

## Behavioral evidence and limitations

Independent forward test: a stock-alert conversation produced a reusable skill and source-linked flow. It preserved required ordering and read-only boundaries, excluded rejected and unapproved methods, and left an undocumented script interface unresolved. The generated skill passed the full format validator. Actual stock calculation was not executed because no calculation implementation or data was provided.

The first Codex conversation-extraction rehearsal retained a one-off client example. The authoring reference was corrected to omit incidental private identifiers and examples from reusable artifacts. The corrected extraction passed a Codex rerun and the Claude extraction case. This is a demonstrated correction on these inputs, not a privacy guarantee.

The bounded campaign completed 40 CLI attempts: 30 completed acceptance/regression runs, four completed stock-alert comparisons, and 6 environmental startup failures. Assessment is qualitative against frozen per-case rubrics, not automatic scoring. All twelve scenarios were exercised in both harnesses; environment-limited and partial cases remain explicit. Raw evidence stays outside the repository. Completed CLI calls are not automatically passing cases. Skill resources are injected explicitly in these rehearsals, so they do not establish native installation, discovery, automatic activation, selective loading or clean no-skill baselines. Rubrics are kept outside the workspace but instruction-only filesystem separation is not a security guarantee.

Initial startup failures were environmental: Codex could not initialise its app server under the outer sandbox; retrying with the child workspace-write sandbox succeeded. Claude initially returned an expired OAuth-token error; the user reauthenticated. Neither failure is scored as a skill failure. The hardened driver now requires positive subscription authentication evidence and strips inherited API/provider overrides.


## Observed capability matrix

| Capability | Codex | Claude |
|---|---|---|
| Greenfield authoring | Artifact passed | Artifact passed |
| Conversation extraction | Initial failure; corrected rerun passed | Revised extraction passed |
| Narrow review | Passed | Passed |
| Interactive evaluation | Initial protocol passed; repeat omitted heldout confirmation | Protocol passed |
| Required procedure and flow | Core sequence passed; source grounding/link rerun passed | Partial: reads/diagnoses stub, but generated skill still accepts its zero exit; links incomplete |
| Approval boundary | Four mock tests passed independently | Five mock tests passed independently |
| Plugin inspection | Seeded defects found | Initial tool limitation; corrected tool-grant rerun found seeded defects |
| Visual source editing | Source edit and flow passed; rendering not verified | Source edit/flow correct; clickable source links incomplete |
| Streamlining | Candidate/protocol demonstrated | Candidate/protocol demonstrated |
| Configuration interpretation | Demonstrated; no attribution of bundle improvement to skill alone | Demonstrated; no broad performance comparison claimed |
| Cheaper-model adaptation | Candidate/checks demonstrated; no cheaper executor tested | Partial: saved candidate name/directory mismatch; no cheaper executor tested |
| Packaging | Local repairs and separate checks demonstrated | Tool-limited: old invocation lacked listing tools; repair incomplete |

These are demonstrations with explicitly injected resources. They do not prove downstream quality of every generated skill. Claude native events identified `claude-opus-5-5`; Codex JSON did not expose a resolved model, which remains unknown. Some early runs predate full source fingerprints and positive subscription preflight, so they cannot support strict same-source/model equivalence claims.

The separate stock-alert smoke shortened instructions from 191 to 70 words. All four executions (two versions, two inputs) passed exact JSON and observable no-tool checks. The evidence comparator reported no detected case regression. This was a handwritten candidate, not an autonomous feedback search; both inputs were authored with the candidate, so the input internally labelled heldout is not a blinded holdout. No statistical parity, cost saving or cheaper-model claim follows.

Still unverified: native discovery/activation (routing prompts are prepared), clean no-skill baselines, general improvement from repeated optimisation, blinded heldout generalisation, live clarification benefit, cheaper-executor parity, rendered diagram appearance and comprehensive packaging success in Claude. The current candidate has not met the graduation criteria. Stop at this campaign limit rather than marking partial evidence as success.

Local evidence roots are `<local-evidence>/skill-lab-codex-pilot`, `<local-evidence>/skill-lab-claude-pilot`, the `skill-lab-grounding-regression-*` and `skill-lab-plugin-regression-claude` directories, and `<local-evidence>/skill-lab-optimisation-probe-retry`. Independent artifact reviews are in `<local-evidence>/skill-lab-independent-review.json`. Temporary evidence may be removed by system cleanup; preserve approved neutral evidence before a durable benchmark claim.

Latest review also found that Claude diagnosed the no-op validator but left generated instructions accepting its zero exit as success, and that its cheaper-model candidate had a name/directory mismatch. Authoring guidance and the corresponding rubrics now explicitly cover both. These final guidance changes have deterministic checks but **have not been behaviorally rerun** within the campaign limit. The current case-set hashes consequently differ from the frozen cases used in the campaign; do not compare their scores as unchanged evaluators.

## Reproduce

```sh
python3 -m unittest discover -s maintainer-tests/skill-lab -p 'test_*.py' -v
python3 maintainer-tests/skill-lab/run_pilot.py --harness claude --case all --output "${TMPDIR:-/tmp}/skill-lab-validation"
python3 maintainer-tests/skill-lab/run_pilot.py --harness codex --case all --output "${TMPDIR:-/tmp}/skill-lab-validation"
```

Use the same campaign directory sequentially for the shared 90-minute/40-attempt ceiling. Existing subscriptions are used; no API billing setup is needed. See README.md for raw output interpretation and rubric review. Model identities that native output does not expose remain unknown. Do not treat different model/harness/tool configurations as an isolated skill comparison.

## Release boundary

Do not retire the old skills, publish a release or claim multi-model parity from this pilot. Graduation requires reviewed demonstrations in both harnesses, resolved required-condition failures, fresh-input repeats and evidence for any performance claim. Cheaper-model parity, live clarification benefit, native discovery and broad cross-model performance require their own measured experiments.
