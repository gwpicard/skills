# Directories

Checked on 17 November 2026. Endpoints marked "undocumented" can change without notice: use a timeout and fall back to the next source. Install counts and stars are popularity, not quality or safety (see `vetting.md`).

## Search order

1. **Claude Code plugins**, through `scripts/search_directory.py` (wraps `claude plugin list --available --json`). One list covers Anthropic's plugin directory (about 3,700 entries; the local cache adds `review: anthropic | partner | none` and the reviewed commit), the official marketplace `claude-plugins-official` (about 250 entries with `installCount`), and every marketplace the user added. Each entry is pinned to a commit `sha`; that is what gets installed, so vet that commit. `claude plugin` has no search command; the script filters client-side.
2. **skills.sh**, through `search_directory.py --skills-sh` (undocumented `GET https://skills.sh/api/search?q=<query>&limit=<n>`, no auth, at least 2 characters; returns `id`, `source`, `skillId`, `name`, `installs`, no description). Fallback: `npx -y skills find <query>` (text output with ANSI colours and abbreviated counts; strip colours before parsing; `--owner <github-owner>` narrows to one vendor). Read each SKILL.md before judging: the search returns no description.
3. **Anthropic's repositories**: https://github.com/anthropics/skills (document skills pdf, docx, pptx, xlsx and examples) and the `knowledge-work-plugins` marketplace (design, legal, finance, marketing and other non-coding plugins). Prefer these when they cover the need.
4. **Breadth, only for needs still uncovered:**
   - claudemarketplaces.com: undocumented `GET /api/skills` returns all skills (about 18 MB) with descriptions, stars, installs and install commands; mostly a mirror of skills.sh, useful to add descriptions. Download once per run.
   - aitmpl.com (davila7/claude-code-templates): documented static catalog `https://www.aitmpl.com/api/v1/catalog.json` with skills, agents, commands, hooks and MCP servers.
   - hesreallyhim/awesome-claude-code: hand-curated list with a machine-readable CSV (`THE_RESOURCES_TABLE_NEW.csv`, columns include Active and Last Checked).
   - SkillsMP: search API needs a registered key; skip unless the user has one.
   - GitHub code search (`gh search code --filename SKILL.md <terms>`): last resort; hundreds of thousands of results, no curation.

Deduplicate on `owner/repo` plus the skill folder (lowercase). The same skill often appears in several places; keep the entry with the strongest provenance (Anthropic review, then partner review, then official marketplace, then the vendor's own repository).

## Installing

Plugins (Claude Code):
- `claude plugin install <name>@<marketplace> --scope user|project|local` (default `user`). Marketplace-declared install commands are shown and need confirmation (`-y` when not interactive).
- Undo: `claude plugin uninstall <name>@<marketplace>`; keep it but stop loading it: `claude plugin disable <name>@<marketplace>`.
- After installing: `claude plugin details <name>` shows its components and projected token cost (installed plugins only).

Skills (skills.sh CLI; works for Claude Code, Codex and other agents):
- `npx -y skills add <owner/repo> --skill <name> -g` for the user's global skills (`~/.claude/skills`); without `-g` it installs into the current project (`.claude/skills`). By default it keeps a canonical copy under `.agents/skills` and symlinks it; `--copy` copies instead. `-a codex` targets Codex.
- The CLI installs the current default branch, not a pinned commit. After installing, compare the installed folder with the vetted copy (`diff -r <vetted folder> <installed folder>`); if they differ, re-vet before keeping it.
- Telemetry is anonymous and on by default; `DISABLE_TELEMETRY=1` turns it off.
- Undo: `npx -y skills remove <name> -g` (or delete the folder and its symlink).

Manual install (any source): copy the vetted folder to `~/.claude/skills/<name>/` (user) or `<project>/.claude/skills/<name>/` (project), or `~/.agents/skills/<name>/` to share it with Codex. This installs exactly what was vetted.

## Codex

Codex reads the same SKILL.md format from `~/.agents/skills` and `<project>/.agents/skills`. Claude-specific frontmatter (`allowed-tools`, hooks) and tool names may not carry over; say so when proposing a skill for a user who also works in Codex.
