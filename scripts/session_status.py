#!/usr/bin/env python3
"""SessionStart hint. Count agreement separately from the next document's position."""

from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/swe-design-flow/scripts"))
from project_records import STAGES, is_agreed, parse_decisions


def stale_inputs(headers):
    """Compare only explicitly recorded input dates. Do not infer approval from a timestamp."""
    dates = {}
    for stage, header in headers.items():
        date = re.search(r"\b(?:Date|Дата):\*{0,2}\s*(\d{4}-\d{2}-\d{2})", header, re.I)
        if date:
            dates[stage] = date[1]
    stale = {}
    for stage, header in headers.items():
        for dependencies in re.findall(r"(?:Based on|Основа):\*{0,2}([^\n]*)", header, re.I):
            for source, date in re.findall(
                r"\b([a-z-]+)\.md(?:\]\([^)\n]+\))?\s*\((\d{4}-\d{2}-\d{2})\)", dependencies
            ):
                if dates.get(source, "") > date:
                    stale.setdefault(stage, []).append(source)
    return stale


def status(project):
    agreed = []
    headers = {}
    validate_first = False
    for stage in STAGES:
        path = project / f"{stage}.md"
        if path.is_file():
            with path.open(encoding="utf-8") as file:
                header = file.read(3000).split("\n## ", 1)[0]
            headers[stage] = header
            if is_agreed(header):
                agreed.append(stage)
                if stage == "concept":
                    validate_first = bool(
                        re.search(r"\b(?:Verdict|Вердикт):\*{0,2}[ \t]*Validate first\b", header, re.I)
                    )
        elif stage == "ux":
            log = project / "decisions.md"
            if log.is_file():
                records = parse_decisions(log.read_text(encoding="utf-8"))
                if any(record.skips_ux for record in records.values()):
                    agreed.append(stage)
    stale = stale_inputs(headers)
    prefix = f"zkit: project '{project.name}' - "
    for index, stage in enumerate(STAGES, start=1):
        if stage not in agreed or stage in stale:
            skill = "concepting" if stage == "concept" else stage
            hint = (
                " Concept verdict: Validate first. Explore assumptions with /zkit:think."
                if validate_first
                else ""
            )
            if stale:
                detail = "; ".join(
                    f"{key} based on older {', '.join(values)}" for key, values in stale.items()
                )
                hint = f" Stale: {detail}." + hint
            return (
                f"{prefix}{len(agreed)}/{len(STAGES)} agreed: {', '.join(agreed) or 'none'}; "
                f"next document: {skill}. Step {index}/{len(STAGES)}.{hint} Run /zkit:swe-design-flow to continue."
            )
    return prefix + "all steps agreed."


if __name__ == "__main__":
    for directory in sorted(Path("docs/zkit").glob("*")):
        if directory.is_dir() and not directory.name.startswith(".") and not directory.is_symlink():
            try:
                print(status(directory))
            except (OSError, ValueError) as error:
                print(f"zkit: project '{directory.name}' - cannot read status: {error}")
