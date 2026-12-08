---
name: suggest-skills
description: Reads the user's local Claude Code and Codex sessions and project files, profiles what they actually work on (topics, file types, stacks, tools, connected apps, repeated instructions), checks which skills they already have and use, searches skill and plugin directories, vets each candidate for security and quality, and proposes a short list with evidence. Installs only what the user approves; also points out unused skills to remove and repeated instructions worth turning into their own skill. Use when the user says "suggest skills", "what skills should I install", "find useful skills for my work", "audit my skills", "which plugins would help me", or "what am I missing". Do NOT use to find one skill for one named task (use find-skills) or to write a new skill (use skill-lab).
---

# Suggest skills

Find the few skills or plugins that would help this user's real work, prove each one is safe and not redundant, and install only what they approve.

Scripts are in `scripts/`; run them with `python3`. Keep every output in the session scratchpad, never in a repository: session logs are private.

## 1. Set the scope

Default: interactive sessions from the last 60 days, all projects, Claude Code plus Codex (`--codex`) if `~/.codex/sessions` exists. Add `--project <substring>` when the user names a project; recommend project-level installs then. Say plainly what is not covered: claude.ai and mobile chats are not stored locally.

## 2. Profile the work

```
python3 scripts/profile_work.py --days 60 --codex --out <scratchpad>/profile.json
```
It reports topic counts and spread across projects, edited file types, project stacks (dependencies and platform markers), command-line tools, MCP servers, skills used, frequent terms, prompts repeated across sessions and pasted blocks reused across sessions, with short examples.

Read it with judgment. Topic counts come from keyword patterns: confirm each topic from its examples before using it. Weight a topic by how many projects it spans, not only by count. List the five to eight needs that matter most, each with its evidence.

## 3. Take inventory

```
python3 scripts/installed_skills.py --project <dir> --profile <scratchpad>/profile.json
```
It lists every skill a session can load (user, `~/.agents`, synced from claude.ai, project, enabled plugins), whether each was used in the profiled period, duplicates, and the approximate tokens their descriptions add to every session. A need already covered by an installed skill is not a gap; a covered need whose skill was never used may mean the skill does not trigger.

## 4. Search

Turn each need into two or three short queries (tool names and task verbs, not adjectives). Search in this order; see `references/directories.md` for each source, its commands and its quality signals:

```
python3 scripts/search_directory.py "<query>" "<query>" ... --skills-sh
```
This covers Claude Code plugins (Anthropic's directory with its review status, the official marketplace with install counts, and the user's own marketplaces, each pinned to a commit) and the skills.sh registry. Then check Anthropic's own repositories, and only for needs still uncovered, the breadth sources in `references/directories.md`.

Collect at most three candidates per need. Merge the same skill found in several places, keeping the most trustworthy source.

## 5. Vet each candidate

For each one, follow `references/vetting.md`:
```
python3 scripts/vet_skill.py https://github.com/<owner>/<repo> --subdir <path> --commit <sha> --workdir <scratchpad>/vet
```
Then read every SKILL.md, reference, hook and script yourself. Drop REJECT candidates (mention them in one line, with the reason). Classify the rest against the inventory: duplicate, complement, replace or conflict. Drop duplicates.

## 6. Present for review

Propose at most six, best evidence first. For each:

```
### <n>. <name>  (<skill | plugin>, from <source>)
What it does: <one sentence>
Why you: <the need, with counts and one example from the profile>
Fits with: <installed skills it complements or replaces; overlap found>
Safety: <LOW RISK | WARN: quoted evidence>; reviewed commit <sha>; parts that run code: <none | list>
Quality: <description and size check, evals, maintainer, review status, last update>
Cost: <≈ tokens added to every session>
Install: <exact command, scope (user or project) and where files land>
Undo: <exact command>
```

Then add, when the profile supports them:
- **Remove or quiet:** installed skills never used in the period, with the tokens they cost each session, and the option to make them user-invoked instead of removing them.
- **Write your own:** repeated prompts or pasted blocks (for example the same review framework pasted into several sessions) that no directory skill covers. Offer to turn them into a skill with the Skill Lab plugin.

Ask which to install, by number. Install nothing without an explicit yes for that item.

## 7. Install the approved ones

Install each with its source's command from `references/directories.md`:
- a plugin: `claude plugin install <name>@<marketplace> --scope <user|project>`, which installs the pinned commit you vetted;
- a skill: `npx -y skills add <owner/repo> --skill <name> -g` (or without `-g` for the project), then `diff -r` the installed folder against the vetted copy, because this installer takes the latest commit; re-vet if they differ. Copying the vetted folder into `~/.claude/skills/` is the exact alternative.

For removals the user approved, prefer the reversible step (disable a plugin, set `disable-model-invocation: true`, or move the skill folder to a backup) over deleting.

Confirm each change loaded (`/plugin`, `/skills`, or the installed folder; `claude plugin details <name>` for a plugin's real token cost), then list what changed: installed, quieted, removed, declined, and the undo command for each.
