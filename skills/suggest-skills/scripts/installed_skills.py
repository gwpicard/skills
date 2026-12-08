#!/usr/bin/env python3
"""List the skills an agent session can load, with descriptions and usage.

Sources: ~/.claude/skills, ~/.agents/skills, <project>/.claude/skills, and the
skills of enabled Claude Code plugins. Descriptions load into every session, so
the report also estimates their total size. With --profile (from
profile_work.py) it marks which skills were used in the profiled period.

Usage: python3 installed_skills.py [--project DIR] [--profile profile.json] [--json]
"""
import argparse
import glob
import json
import os
import re

HOME = os.path.expanduser("~")


def frontmatter(path):
    try:
        with open(path, errors="ignore") as fh:
            text = fh.read(20000)
    except OSError:
        return {}
    m = re.match(r"^---\s*\n(.*?)\n---", text, re.S)
    if not m:
        return {}
    fm = {}
    key = None
    for line in m.group(1).splitlines():
        km = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
        if km:
            key, val = km.group(1), km.group(2).strip()
            fm[key] = val.strip("\"'") if val not in ("|", ">", "|-", ">-") else ""
        elif key and line.startswith((" ", "\t")):
            fm[key] = (fm[key] + " " + line.strip()).strip()
    return fm


def skills_in(folder, source):
    rows = []
    for skill_md in sorted(glob.glob(os.path.join(folder, "*", "SKILL.md"))):
        fm = frontmatter(skill_md)
        d = os.path.dirname(skill_md)
        rows.append({
            "name": fm.get("name") or os.path.basename(d),
            "description": fm.get("description", ""),
            "source": source,
            "path": d.replace(HOME, "~"),
            "symlink": os.path.islink(d),
            "user_invocable_only": fm.get("disable-model-invocation", "").lower() == "true",
        })
    return rows


def load(path):
    try:
        with open(path) as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=os.getcwd())
    ap.add_argument("--profile")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    rows = []
    rows += skills_in(os.path.join(HOME, ".claude/skills"), "user (~/.claude/skills)")
    rows += skills_in(os.path.join(HOME, ".agents/skills"), "user (~/.agents/skills)")
    for synced in glob.glob(os.path.join(HOME, ".claude/skills/synced/*")):
        rows += skills_in(synced, "synced from claude.ai")
    rows += skills_in(os.path.join(a.project, ".claude/skills"), "project")

    enabled = {}
    for f in (os.path.join(HOME, ".claude/settings.json"), os.path.join(a.project, ".claude/settings.json"),
              os.path.join(a.project, ".claude/settings.local.json")):
        enabled.update(load(f).get("enabledPlugins") or {})
    installed = load(os.path.join(HOME, ".claude/plugins/installed_plugins.json")).get("plugins", {})
    plugins = []
    for pid, on in enabled.items():
        for inst in installed.get(pid, [])[:1]:
            root = inst.get("installPath", "")
            found = skills_in(os.path.join(root, "skills"), f"plugin {pid}")
            for r in found:
                r["name"] = f"{pid.split('@')[0]}:{r['name']}"
            rows += found
            plugins.append({"plugin": pid, "enabled": bool(on), "skills": len(found), "version": inst.get("version")})

    used = {}
    if a.profile:
        prof = load(a.profile).get("counts", {})
        for k in ("skills_used", "skills_read"):
            for name, n in (prof.get(k) or {}).items():
                used[name.split(":")[-1]] = used.get(name.split(":")[-1], 0) + n
    for r in rows:
        r["uses_in_profile"] = used.get(r["name"].split(":")[-1], 0) if a.profile else None

    names = {}
    for r in rows:
        names.setdefault(r["name"].split(":")[-1], []).append(r["source"])
    duplicates = {n: s for n, s in names.items() if len(s) > 1}
    desc_chars = sum(len(r["description"]) for r in rows if not r["user_invocable_only"])
    summary = {"skills": len(rows), "plugins": plugins, "description_chars_loaded": desc_chars,
               "approx_tokens_per_session": desc_chars // 4, "same_name_in_several_places": duplicates}

    if a.json:
        print(json.dumps({"summary": summary, "skills": rows}, indent=1))
        return
    for r in rows:
        use = "" if r["uses_in_profile"] is None else f"  used {r['uses_in_profile']}x"
        print(f"- {r['name']}  [{r['source']}]{use}\n    {r['description'][:150]}")
    print(f"\n{len(rows)} skills; descriptions ≈ {desc_chars} characters (≈ {desc_chars // 4} tokens) in every session")
    if duplicates:
        print("Same name in several places:", duplicates)


if __name__ == "__main__":
    main()
