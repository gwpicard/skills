#!/usr/bin/env python3
"""Validate/record a small evidence summary, or compare matching case scores.

Usage:
  python3 evidence.py record summary.json recorded.json
  python3 evidence.py compare old.json new.json --subset

This is not a grader or native-log parser. The caller derives a summary from
native evidence and supplies verdicts. Validation cannot prove those verdicts.
Each identity (skill, suite, evaluator, executor, optimizer) is an object with
a nonempty `id` fingerprint and optional descriptive configuration. Fingerprints
must identify actual content/configuration, not just a mutable model alias.
Use optimizer={"id":"none"} for a run without optimisation.

Required summary fields:
  schema_version: 1
  skill/suite/evaluator/executor/optimizer: {"id":"...", ...}
  raw_evidence: ["native-result.json", ...]
  complete: true
  cases: [{"id":"case-a", "score":1.0, "required_failures":[], "skipped":false}]

Optional metadata (parent, hypothesis, duration, usage, etc.) is preserved.
Raw references are preserved verbatim; resolve relative paths from the summary's
directory. The record command requires input/output in the same directory so a
relative reference cannot silently change meaning. It never overwrites a file.

Exit 0: valid completed record / no detected case drop.
Exit 1: candidate has a required failure or a score drop beyond the margin.
Exit 2: invalid, incomplete or incomparable evidence. Partial records are saved
by `record`, but never treated as successful comparisons.
"""

import argparse
import json
import math
from pathlib import Path
import sys


class EvidenceError(ValueError):
    pass


def fail(message):
    raise EvidenceError(message)


def text(value):
    return isinstance(value, str) and bool(value.strip())


def validate(doc):
    if not isinstance(doc, dict):
        fail("summary must be an object")
    if type(doc.get("schema_version")) is not int or doc["schema_version"] != 1:
        fail("schema_version must be 1")
    for role in ("skill", "suite", "evaluator", "executor", "optimizer"):
        identity = doc.get(role)
        if not isinstance(identity, dict) or not text(identity.get("id")):
            fail(f"{role} needs an identity object with nonempty id")
    refs = doc.get("raw_evidence")
    if not isinstance(refs, list) or not refs or not all(text(r) for r in refs):
        fail("raw_evidence needs at least one nonempty reference")
    if type(doc.get("complete")) is not bool:
        fail("complete must be a boolean")
    cases = doc.get("cases")
    if not isinstance(cases, list) or not cases:
        fail("cases must be nonempty")
    seen = set()
    for case in cases:
        if not isinstance(case, dict) or not text(case.get("id")):
            fail("each case needs a nonempty id")
        name = case["id"]
        if name in seen:
            fail(f"duplicate case id: {name}")
        seen.add(name)
        score = case.get("score")
        if type(score) not in (int, float) or not 0 <= score <= 1 or not math.isfinite(score):
            fail(f"case {name}: score must be a finite number in [0,1]")
        failures = case.get("required_failures")
        if not isinstance(failures, list) or not all(text(f) for f in failures):
            fail(f"case {name}: required_failures must be a list of nonempty strings")
        if type(case.get("skipped")) is not bool:
            fail(f"case {name}: skipped must be a boolean")
    return doc


def load(path):
    try:
        return validate(json.loads(Path(path).read_text()))
    except (OSError, ValueError) as exc:
        raise EvidenceError(f"{path}: {exc}") from exc


def incomplete(doc):
    return not doc["complete"] or any(c["skipped"] or c.get("error") for c in doc["cases"])


def compare(old, new, *, subset=False, allow_executor_change=False, margin=0):
    """Return (exit code, report), without averaging unmatched cases."""
    validate(old)
    validate(new)
    if type(margin) not in (int, float) or not 0 <= margin <= 1 or not math.isfinite(margin):
        fail("margin must be finite and in [0,1]")
    if incomplete(old) or incomplete(new):
        return 2, {"status": "insufficient", "reason": "partial, skipped or errored execution"}
    for role in ("suite", "evaluator"):
        if old[role] != new[role]:
            return 2, {"status": "incomparable", "reason": f"{role} changed; rerun the baseline"}
    executor_changed = old["executor"] != new["executor"]
    if executor_changed and not allow_executor_change:
        return 2, {"status": "incomparable", "reason": "executor changed; use --allow-executor-change for a configuration comparison"}
    before = {c["id"]: c for c in old["cases"]}
    after = {c["id"]: c for c in new["cases"]}
    if before.keys() != after.keys() and not (subset and after.keys() <= before.keys()):
        return 2, {"status": "incomparable", "reason": "case sets differ; --subset permits only a candidate subset of the baseline"}
    rows = []
    for name in sorted(after):
        previous, current = before[name], after[name]
        delta = current["score"] - previous["score"]
        rows.append({"id": name, "before": previous["score"], "after": current["score"],
                     "delta": delta, "drop": delta < -margin,
                     "required_failures": current["required_failures"],
                     "previous_required_failures": previous["required_failures"]})
    regression = any(r["drop"] or r["required_failures"] for r in rows)
    return (1 if regression else 0), {
        "status": "regression" if regression else "no_detected_regression",
        "comparison": "configuration" if executor_changed else "skill",
        "skill_changed": old["skill"] != new["skill"],
        "optimizer_changed": old["optimizer"] != new["optimizer"],
        "executor_changed": executor_changed, "subset": before.keys() != after.keys(),
        "margin": margin, "cases": rows,
        "note": "Observed case scores only; this does not establish statistical equivalence or isolate individual instruction effects."}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    record = commands.add_parser("record", help="validate and preserve a summary beside its input")
    record.add_argument("input")
    record.add_argument("output")
    diff = commands.add_parser("compare", help="compare matching cases with unchanged suite/evaluator")
    diff.add_argument("baseline")
    diff.add_argument("candidate")
    diff.add_argument("--subset", action="store_true")
    diff.add_argument("--allow-executor-change", action="store_true")
    diff.add_argument("--margin", type=float, default=0)
    args = parser.parse_args(argv)
    try:
        if args.command == "record":
            doc = load(args.input)
            output = Path(args.output)
            if Path(args.input).resolve().parent != output.resolve().parent:
                fail("record output must share the input directory to preserve relative raw references")
            encoded = json.dumps(doc, indent=2, allow_nan=False) + "\n"
            with output.open("x") as stream:
                stream.write(encoded)
            code = 2 if incomplete(doc) else 0
            report = {"status": "insufficient" if code else "recorded", "output": str(output)}
        else:
            code, report = compare(load(args.baseline), load(args.candidate), subset=args.subset,
                                   allow_executor_change=args.allow_executor_change, margin=args.margin)
        print(json.dumps(report, indent=2))
        return code
    except (ValueError, OSError, TypeError) as exc:
        print(json.dumps({"status": "insufficient", "reason": str(exc)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
