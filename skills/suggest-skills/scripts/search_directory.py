#!/usr/bin/env python3
"""Search plugin and skill directories for candidates matching the user's needs.

Sources:
  plugins     `claude plugin list --available --json`: Anthropic's plugin directory, the
              official marketplace (with install counts) and every marketplace the user
              added, each pinned to a commit (sha) that `claude plugin install` installs.
  review      ~/.claude/plugins/plugin-directory-cache-v2.json, Claude Code's local copy
              of the directory, adds the review status (anthropic, partner, none).
              Undocumented: used only to enrich, never required.
  marketplace SKILL.md files inside marketplaces already added locally.
  skills.sh   with --skills-sh: https://skills.sh/api/search (undocumented, no auth);
              returns names and install counts only, so read the SKILL.md before judging.

Scores entries by query terms found in name and description, merges the same
repository path found in several sources, and prints the best per query.

Usage:
  python3 search_directory.py "pdf forms" "excel spreadsheet" --top 6
  python3 search_directory.py "writing style" --skills-sh --json
"""
import argparse
import glob
import json
import os
import re
import subprocess
import urllib.parse
import urllib.request

HOME = os.path.expanduser("~")
CACHE = os.path.join(HOME, ".claude/plugins/plugin-directory-cache-v2.json")


def norm_repo(url):
    url = (url or "").strip().lower().removesuffix(".git").rstrip("/")
    url = re.sub(r"^(https?://)?(www\.)?github\.com/", "", url)
    return url


def key_of(repo, path):
    return f"{norm_repo(repo)}/{(path or '').strip('/').lower()}".rstrip("/")


def terms(q):
    return [t for t in re.findall(r"[a-z0-9][a-z0-9+#.\-]*", q.lower()) if len(t) > 1]


def score(name, text, ts):
    s = 0
    for t in ts:
        if re.search(rf"\b{re.escape(t)}", text.lower()):
            s += 1
        if t in name.lower():
            s += 1
    return s


def review_index():
    try:
        with open(CACHE) as fh:
            listings = json.load(fh).get("listings", [])
    except (OSError, ValueError):
        return {}
    idx = {}
    for l in listings:
        repo = (l.get("source") or {}).get("repository") or {}
        rv = (l.get("checks") or {}).get("review") or {}
        idx[key_of(repo.get("url"), repo.get("path"))] = {
            "review": (rv.get("by") or {}).get("type", "none") if rv.get("state") == "done" else "none",
            "reviewed_commit": repo.get("reviewed_commit", ""),
            "surfaces": l.get("surfaces", []),
        }
    return idx


def plugin_entries(plugins_json):
    if plugins_json:
        with open(plugins_json) as fh:
            data = json.load(fh)
    else:
        out = subprocess.run(["claude", "plugin", "list", "--available", "--json"], capture_output=True, text=True)
        if out.returncode != 0:
            print("note: `claude plugin list --available --json` failed; plugin results skipped")
            return []
        data = json.loads(out.stdout)
    reviews = review_index()
    entries = []
    for p in data.get("available", []):
        src = p.get("source") if isinstance(p.get("source"), dict) else {}
        repo = src.get("url") or (f"https://github.com/{src['repo']}" if src.get("repo") else "")
        rv = reviews.get(key_of(repo, src.get("path")), {})
        entries.append({
            "kind": "plugin", "id": p.get("pluginId", ""), "name": p.get("name", ""),
            "description": p.get("description", "") or "", "marketplace": p.get("marketplaceName", ""),
            "repo": repo, "path": src.get("path", ""), "sha": src.get("sha", ""),
            "installs": p.get("installCount"), "review": rv.get("review", "unknown"),
            "reviewed_commit": rv.get("reviewed_commit", ""), "surfaces": rv.get("surfaces", []),
            "install": f"claude plugin install {p.get('pluginId', '')}",
        })
    return entries


def marketplace_skill_entries():
    entries = []
    for skill_md in glob.glob(os.path.join(HOME, ".claude/plugins/marketplaces/*/**/SKILL.md"), recursive=True):
        try:
            head = open(skill_md, errors="ignore").read(4000)
        except OSError:
            continue
        name = re.search(r"^name:\s*(.+)$", head, re.M)
        desc = re.search(r"^description:\s*(.+)$", head, re.M)
        market = skill_md.split("/marketplaces/")[1].split("/")[0]
        entries.append({"kind": "skill in added marketplace", "id": "", "marketplace": market,
                        "name": (name.group(1) if name else os.path.basename(os.path.dirname(skill_md))).strip(),
                        "description": (desc.group(1) if desc else "").strip().strip("\"'")[:500],
                        "repo": "", "path": os.path.dirname(skill_md).replace(HOME, "~"), "sha": "",
                        "installs": None, "review": "n/a", "install": "install the plugin that contains it"})
    return entries


def skills_sh(query, limit):
    url = "https://skills.sh/api/search?" + urllib.parse.urlencode({"q": query, "limit": limit})
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "suggest-skills"}), timeout=20) as r:
            data = json.load(r)
    except Exception as e:  # network or format change: report and continue
        print(f"note: skills.sh search failed for {query!r}: {e}")
        return []
    out = []
    for s in data.get("skills", []):
        out.append({"kind": "skill (skills.sh)", "id": s.get("id", ""), "name": s.get("name", ""),
                    "description": "(none returned: read the SKILL.md)", "marketplace": "skills.sh",
                    "repo": f"https://github.com/{s.get('source', '')}", "path": s.get("skillId", ""), "sha": "",
                    "installs": s.get("installs"), "review": "none",
                    "install": f"npx skills add {s.get('source', '')} --skill {s.get('skillId', '')} -g",
                    "page": f"https://skills.sh/{s.get('source', '')}/{s.get('skillId', '')}"})
    return out


def link(e):
    if e.get("page"):
        return e["page"]
    if not e.get("repo"):
        return e.get("path", "")
    ref = e.get("sha") or e.get("reviewed_commit") or "HEAD"
    base = e["repo"].removesuffix(".git").rstrip("/")
    return f"{base}/tree/{ref}/{e['path']}".rstrip("/") if e.get("path") and e["kind"] == "plugin" else base


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("queries", nargs="+")
    ap.add_argument("--top", type=int, default=6)
    ap.add_argument("--plugins-json", help="saved output of `claude plugin list --available --json`")
    ap.add_argument("--skills-sh", action="store_true", help="also query skills.sh (network)")
    ap.add_argument("--reviewed-only", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    local = plugin_entries(a.plugins_json) + marketplace_skill_entries()
    results = {}
    for q in a.queries:
        ts = terms(q)
        need = max(1, (len(ts) + 1) // 2)
        merged = {}
        pool = [e for e in local if score(e["name"], e["name"] + " " + e["description"], ts) >= need]
        if a.skills_sh:
            pool += skills_sh(q, a.top)
        for e in pool:
            if a.reviewed_only and e["review"] not in ("anthropic", "partner"):
                continue
            k = key_of(e["repo"], e["path"]) if e["repo"] else e["path"]
            s = score(e["name"], e["name"] + " " + e["description"], ts) + {"anthropic": 0.6, "partner": 0.3}.get(e["review"], 0)
            if e["kind"].startswith("skill (skills.sh)"):
                s += 1  # matched by skills.sh's own search
            prev = merged.get(k)
            if prev is None or s > prev[0] or (s == prev[0] and (e.get("installs") or 0) > (prev[1].get("installs") or 0)):
                if prev:
                    e = dict(e, also_in=sorted(set(prev[1].get("also_in", []) + [prev[1]["marketplace"]])))
                merged[k] = (s, e)
            else:
                prev[1].setdefault("also_in", []).append(e["marketplace"])
        ranked = sorted(merged.values(), key=lambda x: (-x[0], -(x[1].get("installs") or 0)))
        results[q] = [dict(e, link=link(e)) for _, e in ranked[: a.top]]

    if a.json:
        print(json.dumps(results, indent=1))
        return
    for q, hits in results.items():
        print(f"\n## {q}")
        for e in hits:
            inst = f", {e['installs']:,} installs" if e.get("installs") else ""
            print(f"- {e['name']}  [{e['kind']}, {e['marketplace']}, review: {e['review']}{inst}]\n"
                  f"    {e['description'][:150]}\n    {e['link']}\n    install: {e['install']}")
        if not hits:
            print("  (no matches)")


if __name__ == "__main__":
    main()
