#!/usr/bin/env python3
"""Prepare one isolated skill evaluation without calling a model.

Example from the plugin root:
    python3 -B tests/prepare_eval.py mechanics 2 /tmp/new-evaluation

Use the printed prompt with the named skill in the new directory. Give the
participant just that workspace and the skill. Compare its result separately
with expected_output and assertions in the original evals.json. Source files
are synthetic excerpts of earlier stages, not full projects or test answers.
"""

import argparse
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests/fixtures"


def prepare(case, target):
    """Populate only the requested inputs, keeping the project-relative paths."""
    inputs = []
    for name in case.get("files", []):
        path = (ROOT / name).resolve(strict=True)
        # Reuse the sensor design and its executable model without a second copy.
        if path.is_relative_to(FIXTURES / "sensor"):
            relative = path.relative_to(FIXTURES)
        else:
            relative = path.relative_to(FIXTURES / "evals")
        if not path.is_file() or len(relative.parts) < 2:
            raise ValueError(f"invalid project fixture: {name}")
        inputs.append((path, target / "docs/zkit" / relative))
    target.mkdir(mode=0o700)
    for path, dest in inputs:
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, dest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "skill", choices=sorted(f.parents[1].name for f in (ROOT / "skills").glob("*/evals/evals.json"))
    )
    parser.add_argument("case", type=int)
    parser.add_argument("new_workspace", type=Path)
    args = parser.parse_args()
    file = ROOT / "skills" / args.skill / "evals/evals.json"
    cases = json.loads(file.read_text(encoding="utf-8"))["evals"]
    found = [case for case in cases if case["id"] == args.case]
    if len(found) != 1:
        parser.error("expected a unique case ID in this skill")
    try:
        prepare(found[0], args.new_workspace)
    except (ValueError, OSError) as exc:
        parser.exit(1, f"ERROR {exc}\n")
    print(found[0]["prompt"])


if __name__ == "__main__":
    main()
