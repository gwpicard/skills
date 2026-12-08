#!/usr/bin/env python3
"""Repository convenience entry point for the packaged subscription rehearsal."""
import importlib.util
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("skill_lab_pilot", ROOT / "plugins/skill-lab/scripts/pilot.py")
pilot = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(pilot)
# Preserve helpers used by the neutral optimisation probe.
for name in dir(pilot):
    if not name.startswith("_"):
        globals()[name] = getattr(pilot, name)
REPO = ROOT

def main():
    args = sys.argv[1:]
    if "--cases" not in args:
        args = ["--cases", str(ROOT / "maintainer-tests/skill-lab/cases.json"), *args]
    return pilot.main(args)

if __name__ == "__main__":
    main()
