#!/usr/bin/env python3
"""Build a profile of the user's work from local agent sessions and project files.

Reads Claude Code sessions (~/.claude/projects/*/*.jsonl) and, with --codex,
Codex sessions (~/.codex/sessions/**/rollout-*.jsonl). Reports what the user
works on (topics, file types, stacks, tools, connected apps), which skills they
use, and instructions they repeat across sessions. Writes one JSON report of
counts and short, truncated examples; never copies whole messages.

Usage:
  python3 profile_work.py --days 60 --out profile.json
  python3 profile_work.py --days 90 --codex --project my-repo --out profile.json
"""
import argparse
import collections
import glob
import hashlib
import json
import os
import re
import sys
import time

HOME = os.path.expanduser("~")
SNIP = 160
AUTOMATED_CWD = re.compile(r"^(/private)?/(var/folders|tmp|var/tmp)/")
NOISE = re.compile(r"^\s*(<command-|<local-command|<system-reminder>|<task-notification>|<bash-|<agent-message|"
                   r"<environment_context>|<user_instructions>|# AGENTS\.md|Caveat:|\[Request interrupted|"
                   r"This session is being continued|The following is the Codex agent history|Work autonomously)", re.I)
TOOL_ECHO = re.compile(r"Wall time:|await tools\.exec|Process exited with code|Chunk ID:")
PASTED = re.compile(r"<pasted_content[^>]*>(.*?)</pasted_content", re.S)
CMD_PREFIX = re.compile(r"^\s*((cd\s+[^;&|]+|[A-Za-z_][A-Za-z0-9_]*=\S*)\s*(;|&&)\s*)+")

# Seed taxonomy for directory queries. Counts are prompts that mention the topic.
TOPICS = {
    "writing and editing": r"\b(rewrite|copy ?edit|proofread|tone|wording|prose|blog post|article|newsletter)\b",
    "documentation": r"\b(readme|docs?|documentation|changelog|guide|tutorial)\b",
    "slides and decks": r"\b(slides?|deck|presentation|keynote|powerpoint|pptx)\b",
    "spreadsheets": r"\b(spreadsheet|excel|xlsx|csv|google sheets?)\b",
    "pdf and word files": r"\b(pdf|docx|word document)\b",
    "ui and frontend design": r"\b(ui|ux|layout|css|tailwind|component|design system|figma|typography|frontend)\b",
    "brand and visual identity": r"\b(brand|logo|visual identity|palette|art direction)\b",
    "marketing and seo": r"\b(seo|marketing|landing page|conversion|campaign|copywriting|geo)\b",
    "video and animation": r"\b(video|animation|remotion|ffmpeg|motion|storyboard|shot ?list)\b",
    "images and illustration": r"\b(image generation|illustration|svg|icon|comfy ?ui|diffusion|midjourney)\b",
    "3d and graphics": r"\b(three\.?js|3d|webgl|shader|blender)\b",
    "research": r"\b(research|sources?|literature|deep dive|compare|benchmark)\b",
    "data analysis and charts": r"\b(data analysis|dataset|chart|graph|dashboard|pandas|sql query|metrics)\b",
    "testing": r"\b(tests?|testing|pytest|vitest|jest|playwright|e2e|tdd)\b",
    "debugging": r"\b(bug|debug|crash|error|stack trace|broken|regression)\b",
    "code review": r"\b(code review|review (the|this|my) (pr|diff|code)|pull request review)\b",
    "git and github workflow": r"\b(pr|pull request|merge|branch|rebase|issue|github|commit)\b",
    "deploy and hosting": r"\b(deploy|hosting|netlify|vercel|docker|server|tailscale|ci|pipeline)\b",
    "databases and backend": r"\b(database|postgres|supabase|sqlite|schema|migration|api endpoint|backend)\b",
    "performance": r"\b(performance|lcp|lighthouse|page ?speed|slow|optimi[sz]e)\b",
    "accessibility": r"\b(accessibility|a11y|wcag|screen reader|contrast)\b",
    "security": r"\b(security|vulnerabilit|secret|credential|auth|permission)\b",
    "mobile and apple platforms": r"\b(ios|macos|swift|swiftui|xcode|android|mobile app)\b",
    "ai agents and llm apps": r"\b(agent|llm|prompt|eval|claude|codex|mcp|skill|subagent|rag|model)\b",
    "product and planning": r"\b(prd|roadmap|spec|requirements|user stor|prioriti|backlog|vision)\b",
    "project management": r"\b(linear|jira|kanban|todo|tasks?|status update|standup)\b",
    "email and communication": r"\b(email|reply|slack|message|outreach|linkedin)\b",
    "meetings and calendar": r"\b(meetings?|calendar|agenda|meeting notes|call notes)\b",
    "finance and invoicing": r"\b(invoice|budget|pricing|finance|accounting|expenses?)\b",
    "legal and contracts": r"\b(contract|legal|terms of (service|use)|privacy policy|nda|gdpr)\b",
    "consulting and clients": r"\b(client|proposal|engagement|workshop|consulting)\b",
    "learning and languages": r"\b(translate|translation|language learning|vocabulary|grammar|lesson|flashcards?)\b",
    "files and organisation": r"\b(organi[sz]e|folder|rename|clean ?up|archive)\b",
}
TOPICS = {k: re.compile(v, re.I) for k, v in TOPICS.items()}
STOP = set("""a an the and or but if then so to of in on at for with from by as is are was were be been it its this that
these those i you we they he she me my your our their them us do does did done can could should would will just not no yes
please also some any all more most very really there here what which who how why when where get got make made use using need
want like one two let lets let's ok okay now still again into about out up down over than too same new other only each
file files code thing things way something see look check run add go going sure think know""".split())


def snip(t, n=SNIP):
    t = re.sub(r"\s+", " ", str(t)).strip()
    return t if len(t) <= n else t[: n - 1] + "…"


def text_of(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(c.get("text", "") for c in content
                         if isinstance(c, dict) and c.get("type") in ("text", "input_text"))
    return ""


def first_line(cmd):
    return CMD_PREFIX.sub("", str(cmd).strip().split("\n", 1)[0]).strip()


class Profile:
    def __init__(self):
        self.c = collections.defaultdict(collections.Counter)
        self.ex = collections.defaultdict(list)
        self.topic_projects = collections.defaultdict(set)
        self.prefix_sessions = collections.defaultdict(set)
        self.pasted_sessions = collections.defaultdict(set)
        self.pasted_text = {}
        self.cwds = collections.Counter()

    def example(self, key, value, limit=4):
        if len(self.ex[key]) < limit and value not in self.ex[key]:
            self.ex[key].append(value)

    def prompt(self, text, session, project):
        for m in PASTED.finditer(text):
            block = m.group(1).strip()
            if len(block) > 200:
                h = hashlib.sha1(block[:400].encode()).hexdigest()[:12]
                self.pasted_sessions[h].add(session)
                self.pasted_text.setdefault(h, snip(block, 200))
        body = PASTED.sub(" ", text).strip()
        if not body or NOISE.match(body) or TOOL_ECHO.search(body) or len(body) > 6000:
            return
        self.c["prompts"][project] += 1
        for topic, rx in TOPICS.items():
            if rx.search(body):
                self.c["topics"][topic] += 1
                self.topic_projects[topic].add(project)
                self.example(f"topic:{topic}", snip(body))
        words = [w for w in re.findall(r"[a-z][a-z0-9+#.\-]{2,}", body.lower()) if w not in STOP]
        self.c["terms"].update(words)
        self.c["bigrams"].update(f"{a} {b}" for a, b in zip(words, words[1:]))
        if len(body) > 80:
            key = re.sub(r"[^a-z0-9 ]", "", body.lower())[:90]
            self.prefix_sessions[key].add(session)


def project_of(cwd):
    cwd = cwd or ""
    m = re.search(r"/PROJECTS/([^/]+)", cwd) or re.search(r"/worktrees/([^/]+)", cwd)
    return m.group(1) if m else (os.path.basename(cwd.rstrip("/")) or "~")


def scan_claude(path, prof, include_automated):
    kind = None
    session = os.path.basename(path)[:-6]
    project = "?"
    try:
        fh = open(path, encoding="utf-8", errors="replace")
    except OSError:
        return
    with fh:
        for line in fh:
            if '"type":"assistant"' not in line and '"type":"user"' not in line:
                continue
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if kind is None and d.get("type") == "user":
                cwd = d.get("cwd") or ""
                automated = d.get("entrypoint") == "sdk-cli" or bool(AUTOMATED_CWD.match(cwd))
                kind = "automated" if automated else "interactive"
                if automated and not include_automated:
                    prof.c["sessions"]["claude skipped (automated)"] += 1
                    return
                prof.c["sessions"][f"claude {kind}"] += 1
                project = project_of(cwd)
                prof.c["projects"][project] += 1
                if os.path.isdir(cwd):
                    prof.cwds[cwd] += 1
            if kind is None:
                continue
            msg = d.get("message") or {}
            content = msg.get("content") if isinstance(msg, dict) else None
            if d.get("type") == "assistant" and isinstance(content, list):
                for c in content:
                    if not isinstance(c, dict) or c.get("type") != "tool_use":
                        continue
                    name, inp = c.get("name", "?"), c.get("input") or {}
                    if name.startswith("mcp__"):
                        prof.c["mcp_servers"][name.split("__")[1]] += 1
                    elif name == "Skill":
                        prof.c["skills_used"][str(inp.get("skill") or "?")[:60]] += 1
                    elif name == "Bash":
                        head = first_line(inp.get("command", "")).split()
                        if head:
                            tool = head[0] if head[0] not in ("npx", "uv", "uvx", "bunx") or len(head) < 2 else f"{head[0]} {head[1]}"
                            prof.c["cli_tools"][tool[:40]] += 1
                    elif name in ("Read",) and str(inp.get("file_path", "")).endswith("SKILL.md"):
                        prof.c["skills_read"][os.path.basename(os.path.dirname(inp["file_path"]))] += 1
                    if name in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
                        fp = str(inp.get("file_path") or inp.get("notebook_path") or "")
                        prof.c["file_types"][os.path.splitext(fp)[1].lower() or "(none)"] += 1
                    prof.c["tools"][name if not name.startswith("mcp__") else "mcp"] += 1
            elif d.get("type") == "user" and not d.get("isMeta") and not d.get("isSidechain"):
                if isinstance(content, list) and any(isinstance(c, dict) and c.get("type") == "tool_result" for c in content):
                    continue
                text = text_of(content)
                if text.strip():
                    prof.prompt(text, session, project)


def scan_codex(path, prof, cutoff):
    try:
        with open(path, errors="ignore") as fh:
            meta = json.loads(fh.readline())
    except (ValueError, OSError):
        return
    cwd = (meta.get("payload") or {}).get("cwd", "")
    if AUTOMATED_CWD.match(cwd):
        prof.c["sessions"]["codex skipped (automated)"] += 1
        return
    project = project_of(cwd)
    prof.c["sessions"]["codex"] += 1
    prof.c["projects"][project] += 1
    if os.path.isdir(cwd):
        prof.cwds[cwd] += 1
    session = os.path.basename(path)
    for line in open(path, errors="ignore"):
        try:
            e = json.loads(line)
        except ValueError:
            continue
        p = e.get("payload") or {}
        if e.get("type") == "response_item" and p.get("type") == "message" and p.get("role") == "user":
            prof.prompt(text_of(p.get("content")), session, project)


def stack_of(root):
    """Dependencies and platform markers from a project's manifest files."""
    found = collections.Counter()

    def read(p):
        try:
            with open(os.path.join(root, p), errors="ignore") as fh:
                return fh.read(200_000)
        except OSError:
            return ""
    pkg = read("package.json")
    if pkg:
        try:
            j = json.loads(pkg)
            for sec in ("dependencies", "devDependencies"):
                for dep in (j.get(sec) or {}):
                    found[f"npm:{dep}"] += 1
        except ValueError:
            pass
    py_deps = re.findall(r"^\s*([A-Za-z][A-Za-z0-9_.\-]+)", read("requirements.txt"), re.M)
    for block in re.findall(r"dependencies\s*=\s*\[(.*?)\]", read("pyproject.toml"), re.S):
        py_deps += re.findall(r'"\s*([A-Za-z][A-Za-z0-9_.\-]+)', block)
    for dep in py_deps:
        found[f"py:{dep.lower()}"] += 1
    markers = {"Package.swift": "swift package", "Cargo.toml": "rust", "go.mod": "go", "Gemfile": "ruby",
               "Dockerfile": "docker", "netlify.toml": "netlify", "vercel.json": "vercel", "supabase": "supabase",
               ".github/workflows": "github actions", "AGENTS.md": "agents.md", "CLAUDE.md": "claude.md",
               ".claude/skills": "project skills", ".claude-plugin": "claude plugin"}
    for f, label in markers.items():
        if os.path.exists(os.path.join(root, f)):
            found[label] += 1
    if glob.glob(os.path.join(root, "*.xcodeproj")):
        found["xcode project"] += 1
    return found


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--days", type=int, default=60)
    ap.add_argument("--project", action="append", default=[], help="substring of the project path; repeatable")
    ap.add_argument("--codex", action="store_true", help="also read Codex sessions")
    ap.add_argument("--include-automated", action="store_true")
    ap.add_argument("--max-sessions", type=int, default=3000)
    ap.add_argument("--top", type=int, default=30)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    cutoff = time.time() - a.days * 86400
    prof = Profile()
    started = time.time()

    files = [f for f in glob.glob(os.path.join(HOME, ".claude/projects/*/*.jsonl"))
             if (not a.project or any(p in f for p in a.project)) and os.path.getmtime(f) >= cutoff]
    files.sort(key=os.path.getmtime, reverse=True)
    for f in files:
        scan_claude(f, prof, a.include_automated)
        if prof.c["sessions"]["claude interactive"] + prof.c["sessions"]["claude automated"] >= a.max_sessions:
            break
    if a.codex:
        for f in glob.glob(os.path.join(HOME, ".codex/sessions/**/rollout-*.jsonl"), recursive=True):
            if os.path.getmtime(f) >= cutoff and (not a.project or any(p in f or p in open(f, errors="ignore").readline() for p in a.project)):
                scan_codex(f, prof, cutoff)

    stack = collections.Counter()
    for cwd, _ in prof.cwds.most_common(40):
        stack.update(stack_of(cwd))

    repeated = [{"sessions": len(s), "prompt_start": k[:90]} for k, s in prof.prefix_sessions.items() if len(s) >= 3]
    repeated.sort(key=lambda r: -r["sessions"])
    pasted = [{"sessions": len(s), "block_start": prof.pasted_text[h]} for h, s in prof.pasted_sessions.items() if len(s) >= 2]
    pasted.sort(key=lambda r: -r["sessions"])

    report = {
        "scope": {"days": a.days, "projects_filter": a.project, "codex": a.codex,
                  "include_automated": a.include_automated, "seconds": round(time.time() - started, 1)},
        "sessions": dict(prof.c.pop("sessions", {})),
        "counts": {k: dict(v.most_common(a.top)) for k, v in sorted(prof.c.items()) if k not in ("terms", "bigrams")},
        "topic_project_spread": {t: len(p) for t, p in sorted(prof.topic_projects.items(), key=lambda x: -len(x[1]))},
        "frequent_terms": [w for w, _ in prof.c["terms"].most_common(80)],
        "frequent_bigrams": [w for w, n in prof.c["bigrams"].most_common(60) if n >= 3],
        "stack": dict(stack.most_common(60)),
        "repeated_prompts": repeated[:20],
        "repeated_pasted_blocks": pasted[:15],
        "examples": dict(prof.ex),
    }
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w") as fh:
        json.dump(report, fh, indent=1, ensure_ascii=False)
    print(f"wrote {a.out}: {report['sessions']} in {report['scope']['seconds']}s", file=sys.stderr)


if __name__ == "__main__":
    main()
