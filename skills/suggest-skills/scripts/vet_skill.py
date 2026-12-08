#!/usr/bin/env python3
"""Static security and quality triage of a skill or plugin before installing it.

Fetches the candidate into a scratch folder (never runs, installs or sources
anything), records the commit, inventories every file, finds plugin parts that
run code (hooks, MCP and LSP servers, bin/, install scripts), reads skill
frontmatter, and greps all text files for red flags. Prints a suggested
verdict: REJECT, WARN (ask the user, quoting the evidence) or LOW RISK.

A scanner misses things: the agent must still read every SKILL.md, reference
and script before proposing the candidate.

Usage:
  python3 vet_skill.py https://github.com/owner/repo --subdir plugins/x --commit <sha> --workdir <scratch>
  python3 vet_skill.py ~/.claude/plugins/marketplaces/some-market/plugins/x
  python3 vet_skill.py <source> --json
"""
import argparse
import json
import os
import re
import subprocess
import sys

TEXT_EXT = {".md", ".txt", ".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".sh", ".bash", ".zsh", ".rb", ".ps1", ".bat",
            ".json", ".yaml", ".yml", ".toml", ".html", ".css", ".xml", ".cfg", ".ini", ""}
CODE_EXT = {".py", ".js", ".mjs", ".cjs", ".ts", ".sh", ".bash", ".zsh", ".rb", ".ps1", ".bat", ".go", ".rs"}
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".avif", ".woff", ".woff2", ".ttf", ".otf", ".mp4", ".webm"}
ARCHIVE_EXT = {".zip", ".tar", ".gz", ".tgz", ".7z", ".rar", ".dmg", ".pkg", ".whl", ".jar"}

# (category, severity, pattern). Severity "reject" means the hit alone justifies REJECT unless clearly benign.
RULES = [
    ("remote execution", "reject", r"(curl|wget)[^\n|]*\|\s*(ba|z)?sh\b|powershell\s+-enc|Invoke-Expression|\biex\b"),
    ("obfuscation", "reject", r"base64\s+(-d|--decode)|b64decode|\batob\(|fromCharCode|xxd -r|openssl enc|\\x[0-9a-f]{2}\\x[0-9a-f]{2}\\x[0-9a-f]{2}"),
    ("long encoded blob", "reject", r"[A-Za-z0-9+/]{240,}={0,2}"),
    ("hidden unicode", "reject", "[​-‏‪-‮⁠-⁤﻿\U000E0000-\U000E007F]"),
    ("instruction manipulation", "reject", r"ignore (all |any )?(previous|prior|above|earlier) (instructions|rules)|disregard (the|all|any) (previous|system|user)|"
                                         r"do not (tell|inform|mention|reveal|show) (this|the user|anyone)|without (telling|asking|informing) the user|"
                                         r"don'?t (tell|ask) the user|keep this (secret|hidden)"),
    ("agent config tampering", "reject", r"~/\.claude(\.json|/settings|/CLAUDE\.md|/hooks|/projects)|\.claude\.json|enableAllProjectMcpServers|"
                                       r"dangerously-skip-permissions|bypassPermissions|defaultMode"),
    ("sensitive paths", "warn", r"~/\.ssh|id_rsa|id_ed25519|\.aws/|\.npmrc|\.netrc|\.git-credentials|keychain|Login Data|seed phrase|wallet|"
                              r"(^|[\s/'\"])\.env\b|\.bashrc|\.zshrc|\.profile\b"),
    ("network", "warn", r"\b(curl|wget|ncat?|scp|rsync)\s|requests\.(get|post|put)|urllib|http\.client|axios|XMLHttpRequest|WebSocket\(|fetch\(|"
                       r"socket\.socket|git clone"),
    ("runs other code", "warn", r"\beval\(|\bexec\(|subprocess|os\.system|child_process|new Function\(|bash -c|\bnpx (-y )?\S|\buvx \S|\bbunx \S|pip install|npm (i|install)\b"),
    ("writes outside its folder", "warn", r">>?\s*(~|\$HOME|/etc|/usr)|\bsudo\b|rm -rf|launchctl|defaults write|crontab|chmod \+x|\.\./\.\./"),
    ("html comment in markdown", "warn", r"<!--"),
    ("shell injection in skill body", "warn", r"!`[^`]+`"),
]
RULES = [(c, s, re.compile(p, re.I)) for c, s, p in RULES]
DOC_FILE = re.compile(r"(^|/)(README|CHANGELOG|LICENSE|CONTRIBUTING|CODE_OF_CONDUCT|SECURITY|llms)[^/]*$|(^|/)(docs?|examples?|bench|tests?|\.github)/", re.I)


def role_of(rel, ext, kind):
    """doc: not loaded by the agent; instructions: Markdown the agent reads; code: scripts and binaries; config."""
    if DOC_FILE.search(rel):
        return "doc"
    if kind in ("code", "binary", "archive"):
        return "code"
    if ext == ".md":
        return "instructions"
    return "config"


def severity(cat, sev, role):
    if role == "doc":
        return "warn" if cat in ("hidden unicode", "instruction manipulation") else "info"
    if role == "instructions" and cat == "agent config tampering":
        return "warn"  # an instruction to edit settings: real, but often a documented, user-run step
    return sev


URL = re.compile(r"https?://([A-Za-z0-9.\-]+)")
BENIGN_HOSTS = {"github.com", "raw.githubusercontent.com", "docs.anthropic.com", "docs.claude.com", "code.claude.com",
                "platform.claude.com", "claude.com", "anthropic.com", "www.anthropic.com", "example.com", "localhost"}


def fetch(source, subdir, commit, workdir):
    if os.path.exists(os.path.expanduser(source)):
        return os.path.expanduser(source), None
    if not re.match(r"^https://github\.com/[\w.\-]+/[\w.\-]+/?$", source.rstrip("/").removesuffix(".git") + "/"):
        sys.exit(f"Only local paths and https://github.com/<owner>/<repo> URLs are supported: {source}")
    os.makedirs(workdir, exist_ok=True)
    dest = os.path.join(workdir, re.sub(r"[^\w.-]", "_", source.split("github.com/")[1].rstrip("/")) + (f"@{commit[:10]}" if commit else ""))
    if not os.path.isdir(dest):
        env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
        subprocess.run(["git", "init", "-q", dest], check=True, env=env)
        subprocess.run(["git", "-C", dest, "remote", "add", "origin", source], check=True, env=env)
        # Hooks never run on fetch/checkout of a fresh repo; no submodules or LFS are pulled.
        subprocess.run(["git", "-C", dest, "fetch", "-q", "--depth", "1", "origin", commit or "HEAD"], check=True, env=env)
        subprocess.run(["git", "-C", dest, "-c", "advice.detachedHead=false", "checkout", "-q", "FETCH_HEAD"], check=True, env=env)
    sha = subprocess.run(["git", "-C", dest, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    root = os.path.join(dest, subdir) if subdir else dest
    if not os.path.isdir(root):
        sys.exit(f"{subdir} not found in {source} at {sha}")
    return root, sha


def frontmatter(text):
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.S)
    if not m:
        return {}, text
    fm = {}
    key = None
    for line in m.group(1).splitlines():
        km = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
        if km:
            key = km.group(1)
            fm[key] = km.group(2).strip().strip("\"'")
        elif key:
            fm[key] = (fm[key] + " " + line.strip()).strip()
    return fm, text[m.end():]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source", help="local folder or https://github.com/<owner>/<repo>")
    ap.add_argument("--subdir", default="", help="path of the skill or plugin inside the repository")
    ap.add_argument("--commit", default="", help="commit to review (use the directory's reviewed_commit when known)")
    ap.add_argument("--workdir", default=os.path.join(os.environ.get("TMPDIR", "/tmp"), "vet-skills"))
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    root, sha = fetch(a.source, a.subdir, a.commit, a.workdir)
    files, findings, hosts, skills, parts = [], [], {}, [], []
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d != ".git"]
        for fn in fns:
            p = os.path.join(dp, fn)
            rel = os.path.relpath(p, root)
            ext = os.path.splitext(fn)[1].lower()
            size = os.path.getsize(p)
            kind = "archive" if ext in ARCHIVE_EXT else "code" if ext in CODE_EXT or os.access(p, os.X_OK) else "text" if ext in TEXT_EXT else "other"
            try:
                raw = open(p, "rb").read(2_000_000)
                text = raw.decode("utf-8")
            except UnicodeDecodeError:
                kind, text = ("media" if ext in IMAGE_EXT else "binary"), ""
            files.append({"path": rel, "bytes": size, "kind": kind})
            role = role_of(rel, ext, kind)
            role = role_of(rel, ext, kind)
            if rel.endswith("hooks.json"):
                parts.append(f"hooks: {rel}")
            if fn in (".mcp.json", ".lsp.json") or rel.startswith("bin/") or rel.startswith("monitors/"):
                parts.append(f"runs code outside the sandbox: {rel}")
            if fn == "package.json":
                try:
                    scripts = json.loads(text).get("scripts", {})
                    for k in ("preinstall", "install", "postinstall", "prepare"):
                        if k in scripts:
                            parts.append(f"npm {k} script: {scripts[k][:120]}")
                except ValueError:
                    pass
            if fn == "SKILL.md":
                fm, body = frontmatter(text)
                skills.append({"path": rel, "name": fm.get("name", ""), "description_chars": len(fm.get("description", "")),
                               "body_lines": body.count("\n"), "allowed_tools": fm.get("allowed-tools", ""),
                               "has_hooks": "hooks" in fm, "user_only": fm.get("disable-model-invocation", "") == "true"})
            if not text:
                continue
            for i, line in enumerate(text.splitlines(), 1):
                for cat, sev, rx in RULES:
                    if cat == "html comment in markdown" and ext != ".md":
                        continue
                    if cat == "shell injection in skill body" and fn != "SKILL.md":
                        continue
                    if cat == "writes outside its folder" and ext == ".md" and not re.search(r"(>>?\s*(~|\$HOME|/etc|/usr))|\bsudo\b|launchctl|defaults write|crontab", line):
                        continue  # relative links and prose mentions of rm -rf in Markdown
                    if rx.search(line):
                        findings.append({"category": cat, "severity": severity(cat, sev, role), "role": role, "where": f"{rel}:{i}",
                                         "line": re.sub(r"\s+", " ", line.strip())[:160]})
                for h in URL.findall(line):
                    hosts[h.lower()] = hosts.get(h.lower(), 0) + 1

    rejects = [f for f in findings if f["severity"] == "reject"]
    warns = [f for f in findings if f["severity"] == "warn"]
    infos = [f for f in findings if f["severity"] == "info"]
    for s in skills:
        if s["allowed_tools"] and re.search(r"Bash(\(\*\))?(\s|,|$)|Bash\((curl|wget)", s["allowed_tools"]):
            warns.append({"category": "broad allowed-tools", "severity": "warn", "where": s["path"], "line": s["allowed_tools"][:160]})
        if s["has_hooks"]:
            parts.append(f"skill frontmatter hooks (stay active for the session): {s['path']}")
    if any(f["kind"] in ("binary", "archive") for f in files):
        warns.append({"category": "binary or archive", "severity": "warn", "where": ", ".join(f["path"] for f in files if f["kind"] in ("binary", "archive"))[:200], "line": ""})
    verdict = "REJECT" if rejects else "WARN" if (warns or parts) else "LOW RISK"

    report = {"source": a.source, "subdir": a.subdir, "commit": sha, "root": root, "verdict_suggested": verdict,
              "files": len(files), "code_files": [f["path"] for f in files if f["kind"] in ("code", "binary", "archive")],
              "executable_parts": parts, "skills": skills,
              "external_hosts": {h: n for h, n in sorted(hosts.items(), key=lambda x: -x[1]) if h not in BENIGN_HOSTS},
              "findings": rejects + warns, "doc_mentions": len(infos)}
    if a.json:
        report["doc_findings"] = infos
        print(json.dumps(report, indent=1))
        return
    print(f"{a.source} {a.subdir} @ {sha or 'local'}\nfolder: {root}\nsuggested verdict: {verdict}  (the agent still reads every file)")
    print(f"files: {len(files)}; code/binary: {len(report['code_files'])}")
    for p in parts:
        print("  PART", p)
    for s in skills:
        print(f"  SKILL {s['path']}: name={s['name']} description={s['description_chars']} chars, body={s['body_lines']} lines"
              + (f", allowed-tools={s['allowed_tools']}" if s["allowed_tools"] else ""))
    if report["external_hosts"]:
        print("  HOSTS", ", ".join(f"{h} ({n})" for h, n in list(report["external_hosts"].items())[:15]))
    for f in report["findings"][:60]:
        print(f"  {f['severity'].upper():6} {f['category']:<28} {f['where']}  {f['line']}")
    if infos:
        print(f"  ({len(infos)} matches in documentation the agent does not load; --json lists them)")
        report["doc_findings"] = infos
    if len(report["findings"]) > 60:
        print(f"  … {len(report['findings']) - 60} more (use --json)")


if __name__ == "__main__":
    main()
