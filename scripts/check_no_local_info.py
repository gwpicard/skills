#!/usr/bin/env python3
"""Block local information from entering the repository.

Finds machine paths (home folders, macOS temp folders), credentials, email addresses
outside reserved example domains, and any private term listed in an untracked
`.local-deny` file (one term per line: usernames, private folder or client names).

Usage:
  check_no_local_info.py --staged     files staged for commit (pre-commit hook)
  check_no_local_info.py --all        every tracked file (CI)
  check_no_local_info.py --tree DIR   every file under DIR, without git

Known false positives go in `.local-info-allowlist`, one per line:
  <path>::<text>   a hit in <path> is allowed when its line contains <text>
Exit status 1 when anything is found.
"""
import argparse, re, subprocess, sys
from pathlib import Path

PATTERNS = [
    ("home path", r"/Users/[A-Za-z0-9._-]+|/home/[a-z][A-Za-z0-9._-]*|[A-Za-z]:\\Users\\"),
    ("macOS temp path", r"/private/(?:tmp|var)/|/var/folders/"),
    ("Anthropic key", r"sk-ant-[A-Za-z0-9_-]{8,}"),
    ("GitHub token", r"gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}"),
    ("Slack token", r"xox[abprs]-[A-Za-z0-9-]{10,}"),
    ("AWS key", r"AKIA[0-9A-Z]{16}"),
    ("private key", r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
]
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@([A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,})")
EMAIL_OK = re.compile(r"(?:^|\.)(?:example\.(?:com|org|net)|example|test|invalid|localhost)$|^users\.noreply\.github\.com$", re.I)
SKIP_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".pdf", ".gz", ".zip", ".woff", ".woff2", ".ttf", ".otf", ".ico"}


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def files_and_text(mode, tree):
    if mode == "staged":
        for path in git("diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z").split("\0"):
            if path:
                yield path, subprocess.run(["git", "show", f":{path}"], capture_output=True).stdout
    elif mode == "all":
        for path in git("ls-files", "-z").split("\0"):
            if path and Path(path).is_file():
                yield path, Path(path).read_bytes()
    else:
        root = Path(tree)
        for p in sorted(root.rglob("*")):
            if p.is_file() and ".git" not in p.parts:
                yield str(p.relative_to(root)), p.read_bytes()


def load_list(path):
    p = Path(path)
    if not p.is_file():
        return []
    return [l.strip() for l in p.read_text().splitlines() if l.strip() and not l.startswith("#")]


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--staged", action="store_true"); g.add_argument("--all", action="store_true"); g.add_argument("--tree")
    a = ap.parse_args()
    base = Path(a.tree) if a.tree else Path(git("rev-parse", "--show-toplevel").strip())
    allow = [tuple(x.split("::", 1)) for x in load_list(base / ".local-info-allowlist") if "::" in x]
    deny = load_list(base / ".local-deny")
    patterns = [(n, re.compile(p)) for n, p in PATTERNS] + [("private term", re.compile(re.escape(t), re.I)) for t in deny]
    mode = "staged" if a.staged else "all" if a.all else "tree"
    found = 0
    for path, data in files_and_text(mode, a.tree):
        if Path(path).suffix.lower() in SKIP_SUFFIXES or path in {".local-info-allowlist", ".local-deny"}:
            continue
        text = data.decode("utf-8", errors="ignore")
        for n, line in enumerate(text.splitlines(), 1):
            hits = [name for name, rx in patterns if rx.search(line)]
            hits += ["email" for m in EMAIL.finditer(line) if not EMAIL_OK.search(m.group(1))]
            if hits and not any(path == ap_ and txt in line for ap_, txt in allow):
                found += 1
                print(f"{path}:{n}: {', '.join(sorted(set(hits)))}: {line.strip()[:140]}")
    if found:
        print(f"\n{found} line(s) with local information. Remove them, or add a known false positive to .local-info-allowlist.", file=sys.stderr)
        return 1
    print("no local information found")
    return 0


if __name__ == "__main__":
    sys.exit(main())
