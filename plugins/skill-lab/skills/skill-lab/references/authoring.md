# Authoring and review

## Create or extract

Establish what the user wants done, where the skill will run and which facts or constraints the executor cannot infer. Start with the smallest useful SKILL.md. Supporting scripts are justified by fragile or repeated deterministic work; references by substantial conditional knowledge; assets by actual output needs. No universal file tree, changelog, version scheme or test quota is required.

For conversation extraction, read the relevant record and identify confirmed decisions, reusable local knowledge, successful behavior and observed failures. Separate rejected approaches, one-off values and assistant suggestions from requirements. Omit incidental private identifiers and one-off examples from the reusable artifact, including examples of what was rejected; keep any needed provenance separately in the private working record. Preserve uncertainty about endorsement. An accepted output does not imply endorsement of every method used to obtain it. Use neutral examples in published cases; keep private logs outside the repository.

Make the description discriminating: what the skill does and when it applies. Check sibling descriptions for plausible overlap. Do not list every synonym or require explicit invocation unless the user chooses it. For Codex UI metadata, preserve existing invocation policy and dependencies.

Before handing over an executable skill, validate its actual saved directory: frontmatter name must match the directory, required fields must parse and resource paths must resolve. Use an applicable validator; disclose a limited manual check when none is available. If inspection finds a required check is a stub or a no-op, keep the workflow blocked until a working check is supplied. Exit code zero alone cannot establish validation when the implementation performs none.

Keep instructions imperative and concrete where the task needs precision; permit discretion elsewhere. Classify important process statements in ordinary prose as required, preferred or open. An organisation's mandatory calculation method must survive simplification. A generic brainstorming sequence need not.

## Review

Read the resources that actually shape behavior, including scripts, tools, hooks and relevant configuration. Focus findings on consequences and evidence, with source locations and specific fixes. A narrow request needs only the relevant inspection.

Separate format constraints, operational defects and recommendations. Use a current applicable validator. The Agent Skills specification requires name/description and naming conventions; grammatical preferences, README presence and suggested body length are not automatically format failures. Inspect missing references, contradictory requirements, unreachable steps, fragile commands and unclear uncertainty handling. Do not report predicted triggering as measured accuracy.

Use authoritative format/harness documentation when a rule is uncertain:
- https://agentskills.io/specification
- Installed harness command help; follow links to its current official documentation as necessary.

## Package

Inspect the repository's existing packaging conventions; avoid inventing a second manifest. Validate declared paths, dependencies and shared resources. Check installation, discovery, activation and execution separately. A registered skill can still be absent from the user's local installation.

For a plugin, check sibling routing, shared dependency resolution and important cross-skill handoffs. Stub external services for tests unless live actions are authorised. Preserve stable installation paths during migration; do not replace a stable skill with a pointer to an experimental skill users may not have installed.
