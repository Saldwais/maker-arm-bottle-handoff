#!/usr/bin/env python3
"""Validate and summarize recorded bottle-handoff trials. Does not control a robot."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import sys

FIELDS = ("trial_id", "task", "outcome", "unexpected_other_arm_motion",
          "returned_home", "prompt", "notes")
TASKS = ("pickup-place", "robot-to-person", "person-to-robot", "two-hand-transfer")
OUTCOMES = ("success", "failure", "stopped")
FLAGS = ("yes", "no", "unknown")


def load(path):
    trials = []
    seen = set()
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        if (reader.fieldnames is None or len(reader.fieldnames) != len(FIELDS)
                or set(reader.fieldnames) != set(FIELDS)):
            raise ValueError("CSV header must contain exactly: " + ",".join(FIELDS))
        for raw in reader:
            line = reader.line_num
            if None in raw or any(v is None for v in raw.values()):
                raise ValueError(f"line {line}: wrong number of columns")
            row = {k: v.strip() for k, v in raw.items()}
            for key in ("trial_id", "task"):
                if not row[key]:
                    raise ValueError(f"line {line}: {key} is required")
            if row["trial_id"] in seen:
                raise ValueError(f"line {line}: duplicate trial_id {row['trial_id']!r}")
            seen.add(row["trial_id"])
            if row["task"] not in TASKS:
                raise ValueError(f"line {line}: task must be one of {', '.join(TASKS)}")
            if row["outcome"] not in OUTCOMES:
                raise ValueError(f"line {line}: outcome must be one of {', '.join(OUTCOMES)}")
            for key in ("unexpected_other_arm_motion", "returned_home"):
                if row[key] not in FLAGS:
                    raise ValueError(f"line {line}: {key} must be yes, no, or unknown")
            trials.append(row)
    if not trials:
        raise ValueError("no trials recorded")
    return trials


def aggregate(rows):
    outcomes = Counter(r["outcome"] for r in rows)
    other = Counter(r["unexpected_other_arm_motion"] for r in rows)
    home = Counter(r["returned_home"] for r in rows)
    return {
        "trials": len(rows),
        "outcomes": {k: outcomes[k] for k in OUTCOMES},
        "success_rate": outcomes["success"] / len(rows),
        "unexpected_other_arm_motion": {k: other[k] for k in FLAGS},
        "returned_home": {k: home[k] for k in FLAGS},
        "missing_prompt_trial_ids": [r["trial_id"] for r in rows if not r["prompt"]],
        "unexpected_motion_trial_ids": [
            r["trial_id"] for r in rows if r["unexpected_other_arm_motion"] == "yes"],
    }


def summarize(rows):
    return {
        "schema_version": 1,
        "overall": aggregate(rows),
        "by_task": {task: aggregate([r for r in rows if r["task"] == task])
                    for task in TASKS if any(r["task"] == task for r in rows)},
        "note": "Descriptive results from recorded trials only. Stopped trials remain in the success-rate denominator. Unknown observations are not treated as successful.",
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path, help="write JSON to a new file")
    args = parser.parse_args(argv)
    try:
        report = summarize(load(args.input))
        text = json.dumps(report, indent=2, ensure_ascii=False) + chr(10)
        if args.output:
            with args.output.open("x", encoding="utf-8") as stream:
                stream.write(text)
        else:
            sys.stdout.write(text)
    except (OSError, UnicodeError, csv.Error, ValueError) as exc:
        print(f"trials: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
