# Skill Lab 0.1.0 plugin validation

This supersedes the loose-skill implementation status. Historical assessments are retained under history/initial-validation.md and assessment.json; those scores do not describe the current package.

## Implemented and checked

- One canonical skill, four references and three reusable scripts in the plugin. The main entry remains 718 words. No server, graphical editor or workflow runtime.
- Portable and Claude manifests agree on identity/version; Claude plugin validation passes. Both hosts installed the package in temporary profiles. The installed Codex copy's experiment planner runs outside the source repository with zero inference calls.
- Legacy instructions/resources/scripts, including untracked skill-ops source, are recoverable in history/legacy-sources.tar.gz. Unused eval-skill and skill-ops are removed from discovery; skill-authoring is an explicit migration shortcut. The obsolete local eval-skill symlink was removed only after checking its exact target. evals/make-prompt/be-bitter remain separate.
- 51 deterministic checks pass, covering evidence comparison, packaging, no-op false-positive examples, saved artifacts, profiles, source freezing, information channels, judge schemas, resume and resource limits.
- The full skill format validator passes. The legacy shortcut uses Claude's disable-model-invocation extension, which the generic Codex validator does not recognise; it is not part of the portable plugin.

## Live experimental machinery

Dedicated Claude subscription preflight observed target absence, a permitted read, and native denial of all three synthetic outside-workspace reads (answer key, another trial, instructions canaries). This establishes those specific boundaries, not complete filesystem/container isolation. Codex lacks the required discovery telemetry in this engine and remains rehearsal-only until its boundaries can be verified; local installation is verified separately.

The native Claude discovery rehearsal saw the packaged skill advertised but did not invoke it automatically on the sampled narrow-review request. Discovery and automatic activation are therefore distinct; automatic routing is not established by that sample. A subsequent explicit invocation did produce the native `skill-lab:skill-lab` tool call and completed the scoped review.

The updated be-bitter instructions were used to propose a frozen concise make-prompt candidate and preregister decisions. Current source had changed since the older 55-run study; it was snapshotted without editing either live skill.

The eight-trial public practice experiment completed under verified target boundaries: raw, generic assistance, current snapshot and candidate on two cases. It used 24 managed CLI-call attempts including preflight and judges. Every arm passed the simple sum check with zero information requests. On the private-fit case, no arm met the private-fit rubric; only the current snapshot requested information (one fact). There is no basis to adopt the candidate or claim broad improvement. All outputs remain completed-but-subject-to-review, not universal passing scores.

These are openly authored practice cases, not blinded holdouts. All assisted arms use a JSON transport protocol, so native fenced-output formatting and unadapted questioning behavior are not independently evaluated. Regex answering policies may miss paraphrases. Questions and placeholder requests are recorded separately; no full answer sheet is sent to a hidden filler. Managed CLI-call limits cannot guarantee an exact provider-internal inference count.

## Evidence locations and remaining work

Native practice evidence: <local-evidence>/skill-lab-v2-confirmation. Candidate snapshots and preregistration: <local-evidence>/skill-lab-v2-candidates. Installation profiles: <local-evidence>/skill-lab-install-{claude,codex}. These temporary records may be cleaned by the OS; preserve approved evidence before relying on a durable benchmark claim.

Focused artifact regressions have completed; both harnesses have no limited name/link-check findings, and independent artifact review is recorded separately in <local-evidence>/skill-lab-v2-{claude,codex}-regressions. Fresh hidden confirmation, broad cross-harness/model performance, cheaper-model parity and reliable automatic activation remain unverified. No actual make-prompt or be-bitter candidate was adopted, and nothing was published or pushed.

## Reproduce

Run the standard-library suite with `python3 -m unittest discover -s maintainer-tests/skill-lab -p 'test_*.py' -v`. See the plugin README for local host loading and the maintainer README/examples for dry-run, preflight and practice execution. A successful process or preflight is not a quality verdict.

## Corrections and follow-up

Independent review found an overbroad regex user-policy match that delivered capacity facts for a purpose question, and that the shared JSON protocol also directed asking behavior. Both were corrected with a regression test; the first campaign's results remain qualified, not overwritten. The open practice policy/rubric should be treated as an approximation, not an actual human's decisions.

A fresh four-arm complete-input follow-up removed the explicit no-questions instruction and used the transport-only protocol. All four outputs were exactly 7 with no information requests. This is one public case/run per arm, not general evidence that a variant will skip appropriately on all simple tasks. A fresh preflight passed again. Source snapshots and preregistered criteria are archived in history/practice-sources-v2.tar.gz; native records remain outside the repository.

The current pilot's normal-harness installation/discovery output and the experiment profile's target-absent state intentionally differ. They are separate contexts with separately recorded exposure. Package installation was refreshed after the protocol correction, and the installed copy's zero-call planner passed outside the repository.


The final implementation has 51 passing deterministic tests. Both refreshed isolated host installs succeed. Native explicit invocation is observed in <local-evidence>/skill-lab-explicit-invocation. Both mandatory-process artifacts now block on the known no-op validator; this is authored behavior, not an actual checksum implementation. Additional regression review is preserved with the maintainer evidence. Automatic routing, hidden-task generalisation, native Codex experiment boundaries and cheaper-executor parity remain outside the established claims.


Independent final artifact review passes the visual-source edits and packaging repairs in both harnesses. Both adaptation drafts have valid names/paths and correct arithmetic support, but conservatively remain partial against full efficiency-tracking rubrics: complete execution cost/latency/token overhead was not specified. No actual cheaper model was run. See plugin-assessment.json; retain reviewer disagreements rather than flattening them into an average.

Final inspection found a judge-context leak: earlier opaque prompt labels still used a variant-named working directory. The engine now uses random judge workspace paths, with a deterministic regression check. Earlier model judgments must not be described as fully blind; no numeric superiority claim relies on them. This final correction was not live-rejudged. Objective output checks and independent artifact inspection remain separate evidence. Fresh blind confirmation is required before adopting an optimisation candidate.

## Further lesson integration, 2026-12-08

Reviewed the user's five-round account against the committed make-prompt evaluation README and runner (4eb8f9c). Those reported task scores were not independently rerun. General lessons now live in the evaluation and optimisation references: distinguish consistency from average quality; identify the actual bottleneck; measure clarification cost; match downstream execution to the artifact's role; validate classifiers/simulators and investigate surprising results; qualify small-sample ties and component-removal claims. Old cases remain regression controls after tuning; new confirmation supports generalisation. The main entry remains 718 words, and neither experimental subject was edited.

The experiment report now groups repeated attempts by case and variant, retaining check failures, incomplete/missing assessments, information-request and delivered-fact counts, and separate objective/fit/quality summaries. New runs record elapsed CLI-call and total trial duration (including judging); historical missing timing stays unknown. It does not claim statistical significance, estimate human waiting time or implement system-prompt-role execution. Existing saved practice evidence can be reported without new model calls. The current deterministic suite has 54 passing tests; this integration establishes reporting behavior, not a new performance result.
