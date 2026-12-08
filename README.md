# Skills

The skills I use with Claude every day. Each one is a folder in [`skills/`](skills/) with a `SKILL.md`, following the [Agent Skills](https://agentskills.io) format, so it works in Claude Code, on claude.ai and in other agents that read skills.

## Stable

| Skill | What it does |
|---|---|
| [analyze-repo](skills/analyze-repo) | Analyses a repository across architecture, features, security, code quality, data model, API and performance, with parallel agents and 9 presets. |
| [im-lost](skills/im-lost) | Re-explains confusing or overly complex content in simpler, clearer language. |
| [language-audit](skills/language-audit) | Reviews text for AI writing patterns, hollow language and structural problems. |
| [learning-from-videos](skills/learning-from-videos) | Pulls the transcript, on-screen content and useful links out of a video into a reusable notes file. |
| [prd](skills/prd) | Guides the writing of an in-depth Product Requirements Document. |
| [skill-authoring](skills/skill-authoring) | Temporary explicit migration shortcut; install the Skill Lab plugin for maintained authoring guidance. |
| [website-review](skills/website-review) | Reviews a website for marketing, SEO, GEO, messaging, conversion and UX. |

## Experimental

These work for me but still change often.

| Skill | What it does |
|---|---|
| [agent-instructions-review](skills/agent-instructions-review) | Reviews CLAUDE.md and AGENTS.md line by line: best practice, plus history, prohibitions with no alternative, and rules that belong in a hook, permission rule or linter. |
| [be-bitter](skills/be-bitter) | Reconsiders a project, skill or prompt through Sutton's *The Bitter Lesson*: keeps context, requirements, examples and evidence, challenges every method a more capable model would not need, and tests the target against what you would do without it. |
| [evals](skills/evals) | Designs evaluation strategies for LLM products. |
| [gauntlet-loop](skills/gauntlet-loop) | Runs a loop where builder agents improve an output and blind critics compare it against a real reference until it wins. |
| [handoff-session](skills/handoff-session) | Writes a handoff so work resumes later: a continuation prompt with live git, PR and CI state in a repo, or a standalone document for any other conversation. |
| [make-prompt](skills/make-prompt) | Turns a rough request into a ready-to-paste prompt by asking you for the facts only you know, starting with what the result is for. Worth it when the result depends on facts you have not typed (a brief, a report, a recurring task); not needed for a small, fully described task. |
| [organize-directory](skills/organize-directory) | Organises a folder in three steps (scan, propose, apply), reversibly and with an undo script. |
| [pageload-loop](skills/pageload-loop) | Speeds up web pages one measured change at a time, keeps only real gains and reports before, during and after. |
| [project-init](skills/project-init) | Sets up CLAUDE.md, `.claude/` and a development plan for a new or existing project. |
| [project-overview](skills/project-overview) | Reconstructs purpose, progress, recent activity, current work and next steps across selected folders or projects using documentation and agent sessions. |
| [Skill Lab](plugins/skill-lab) (plugin) | Creates, extracts, reviews, visualises, evaluates and optimises agent skills and plugins. [Validation status](maintainer-tests/skill-lab/STATUS.md). |
| [suggest-hooks](skills/suggest-hooks) | Reads your local Claude Code sessions, proposes hooks backed by what you actually do, each with its exact config, script and test result, and installs only the ones you approve. |
| [suggest-skills](skills/suggest-skills) | Profiles your work from local Claude Code and Codex sessions, searches skill and plugin directories, vets each candidate for security, quality and overlap, and installs only the ones you approve. |
| [what-do-you-need](skills/what-do-you-need) | Gives a short status when you've lost track: what is done, what Claude needs from you and what you must decide. |

## Install

**Claude Code (plugin)**

```
/plugin marketplace add gwpicard/skills
/plugin install gwp-skills@gwpicard-skills
/plugin install gwp-experimental@gwpicard-skills
```

Plugin skills are namespaced, for example `/gwp-skills:prd`. Turn on auto-update under `/plugin` → Marketplaces to receive new versions.

**Any agent (skills CLI)**

```
npx skills add gwpicard/skills            # pick skills interactively
npx skills add gwpicard/skills -g         # install for your user, not one project
```

**Manually**

Copy or symlink a folder from `skills/` into `~/.claude/skills/`.

**claude.ai or Claude Desktop**

Zip a skill folder (the folder itself at the zip root) and upload it under Customize → Skills.

## License

[MIT](LICENSE)
