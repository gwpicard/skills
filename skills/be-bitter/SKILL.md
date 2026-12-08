---
name: be-bitter
description: Reconsiders a project, skill, plugin, prompt or agent setup through Richard Sutton's "The Bitter Lesson". Keeps what a far more capable model would still need (private context, requirements, examples, checks, evidence) and challenges every method, rule, step and abstraction that encodes intelligence instead of using it. Tests the target against what the user would do without it, measures end results, and reports what to remove, retain, add, consolidate, redesign or leave undefined, with the intelligence-native version and the tests still needed. Changes nothing until the user approves. Use when the user says "be bitter", "bitter lesson", "apply the bitter lesson", "simplify this radically", "is this over-engineered", "strip this down", or "what would a smarter model not need".
argument-hint: "[project, skill, prompt or path to reconsider]"
---

# Be bitter

Fundamentally reconsider the target through Richard Sutton's *The Bitter Lesson*: general methods that use more computation win over methods that encode human knowledge.

The target is what the user names. If they name nothing, use the current project or the artifact under discussion, and say which.

## The lens

Assume that general-purpose AI will keep becoming more capable, cheaper and more autonomous, and that much of what is currently engineered around models will become redundant or actively restrictive.

If you were designing the target from scratch today, to benefit from increasing intelligence rather than compensate for its limits, how would you approach it? Critically examine its architecture, harnesses, prompts, workflows, skills, abstractions, memory systems and underlying assumptions.

**Preserve what a substantially more intelligent model would still need:**

- Information it cannot know on its own: proprietary context, policies, preferences, conventions and tool contracts.
- Requirements it must respect: intended outcomes, deliverables, permissions, mandatory procedures and genuine failure conditions.
- Examples and checks: realistic inputs, evaluation criteria and observable definitions of success and failure.
- Evidence: source provenance, execution history, configurations, decisions and observed results.

Distinguish requirements from methods. A requirement defines what must be true. A method is one possible way of making it true. Preserve the former; let intelligence reconsider the latter.

**Challenge everything else:**

- What is engineered that intelligence could discover, infer or decide for itself?
- Where are human mental models imposed without need?
- Where would more looseness, autonomy or optionality improve outcomes?
- What complexity exists only because of temporary model limits, and would become obsolete with a substantially more capable model?
- What should be provided as accessible context, tools, resources and feedback rather than prescribed instructions?
- Where might removing structure improve performance?
- What is missing that a capable model still cannot supply, such as private knowledge the target fails to obtain?

Do not assume existing complexity is justified because it works. Equally, do not assume simplicity is better. Keep complexity where it demonstrably improves effectiveness, reliability, safety, speed or cost. Prefer systems that scale with intelligence over systems that try to encode it.

Be radical in what you question, and follow the evidence in what you recommend. Do not defend the current design because of sunk cost, and do not replace one elaborate framework with another.

## Ground it

- Read the whole target first: every file that shapes behaviour (instructions, prompts, skills, scripts, config, hooks, memory, harness code). Read its neighbours only where they share a boundary with it.
- Read the record of why things exist: tests, evals, changelogs, learnings files, commit messages. A rule added after a real failure is evidence, but still ask whether that failure came from a model limit that has since passed. If the target has no history, build realistic inputs from the user's own work.
- Treat safety, honesty and permission boundaries as requirements, not methods.

## Test it

Compare the target with two baselines: what the user would actually do without it (for a prompt-writing skill, the prompt as the user would type it; for a workflow, the plain request), and a capable model asked plainly with nothing loaded. The first shows whether the target helps the user; the second shows whether it adds anything to the model's default. Add variants that keep only the preserve list. When a gain could come from more than one part, change one part per variant so the results show which part earns it.

- **Measure the end result** the target exists to improve, not an intermediate output: run the prompt a skill writes, and score what that prompt produces.
- **Give every version the same private knowledge.** If the target is meant to draw facts out of the user, write down what the user knows and give it only when asked.
- **Test on inputs that did not shape the target.** A target written or revised after seeing a test will look good on that test. Use held-out inputs written by someone who has not seen the target, and keep earlier tests as controls.
- **Build inputs with known answers** where you can, so scoring checks facts rather than taste. Add a blind judge for what facts cannot settle.
- **Keep runs clean:** tell subagents not to load skills, because the target may be installed and trigger on its own.
- **Count the user's cost too:** questions asked, round trips and waiting, not only tokens and time.
- Run each version at least twice. Before running, write which results would change your recommendation, and count a difference only if it is larger than the spread between runs of the same version.
- A simulated user who answers only what is asked rewards specific questions more than a real user would, and never gets tired of questions. Say so when it matters.

When a test costs more than the decision is worth, list it under tests to run instead.

## Report

1. **Verdict** in two or three sentences.
2. **Remove, retain, add, consolidate, redesign, leave undefined.** "Leave undefined" means deliberately handed to the model, with the risk noted. One line per item: the location (`file:line` or section), what to do, why, and the basis: *measured (n=runs)*, *history* (a recorded incident) or *judgement*.
3. **The intelligence-native version.** For a prompt or skill, write it out in full. For a larger project, describe its shape and what it keeps.
4. **Test design and results.** The versions compared and why, the results with their spread, and for each open question: what to compare, on which inputs, and which result would change the decision.
5. **Risks.** What could get worse, and how you would notice.

If the rewrite is not shorter than the original, say why the added length earns its place.

Change nothing until the user approves. When applying changes, keep the original recoverable (git or an archive copy).
