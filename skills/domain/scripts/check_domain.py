#!/usr/bin/env python3
"""Check domain.md without writing, or publish its stable anchors and derived Mermaid views."""
import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "swe-design-flow" / "scripts"))
from design_inventory import mermaid_label
from domain_records import STATUSES, VIEWS, parse_domain
from project_edits import ProjectEdits
from record_anchors import add_record_anchors
from design_markdown import content_lines


BEGIN = "<!-- domain-views:begin -->"
END = "<!-- domain-views:end -->"


def split_views(text):
    """A missing or repeated delimiter must never consume the rest of the document."""
    lines = text.splitlines(keepends=True)
    # Use visible stand-ins so the shared scanner skips quoted markers in fenced examples.
    visible = ["marker" if line.strip() in (BEGIN, END) else line for line in lines]
    marks = [(i, lines[i].strip()) for i, _ in content_lines(visible) if lines[i].strip() in (BEGIN, END)]
    if not marks:
        return text, ""
    if [m for _, m in marks] != [BEGIN, END]:
        raise ValueError("unpaired or repeated domain-views markers")
    return "".join(lines[:marks[0][0]]), "".join(lines[marks[1][0]+1:])


def render(records):
    russian = any(row.fields["status"].casefold() == STATUSES[row.status].casefold()
                  for row in records.values())

    def label(row, field):
        name = mermaid_label(row.fields[field])
        status = STATUSES[row.status] if russian else row.status
        return f"{row.id} {name} ({status})"

    out = [BEGIN, "", "## Проекции" if russian else "## Domain views", ""]
    for view, ru in VIEWS.items():
        edges = [r for r in records.values() if view in r.views]
        if not edges:
            continue
        concepts = dict.fromkeys(edge.fields[k] for edge in edges for k in ("from", "to"))
        out.extend([f"### {ru if russian else view}", "", "```mermaid", "flowchart LR"])
        for rid in concepts:
            row = records[rid]
            out.append(f'    {rid.replace("-", "")}["{label(row, "concept")}"]')
        for edge in edges:
            left, right = (edge.fields[k].replace("-", "") for k in ("from", "to"))
            arrow = "-->" if edge.status in ("Confirmed", "Derived") else "-.->"
            out.append(f'    {left} {arrow}|"{label(edge, "relation")}"| {right}')
        refs = [*concepts, *(edge.id for edge in edges)]
        out.extend(["```", "", " · ".join(f"[{rid}](#{rid})" for rid in refs), ""])
    return "\n".join([*out, END, ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--update", action="store_true", help="refresh only domain.md")
    args = parser.parse_args()
    path = args.project / "domain.md"
    if path.is_symlink() or not path.is_file():
        parser.exit(1, f"ERROR expected a regular file at {path}\n")
    try:
        edits = ProjectEdits(args.project)
        text = edits.read(path)
        before, after = split_views(text)
        records, errors = parse_domain(before + after)
        if errors:
            parser.exit(1, "".join(f"ERROR {e}\n" for e in errors))
        newline = "\r\n" if "\r\n" in text else "\n"
        if not before.endswith(newline * 2):
            before += newline if before.endswith(newline) else newline * 2
        expected = add_record_anchors("domain.md", before + render(records).replace("\n", newline) + after)
        if expected != text:
            if not args.update:
                parser.exit(1, "ERROR domain views or anchors are stale. Run check_domain.py with --update.\n")
            edits.stage(path, expected)
            edits.publish()
    except (ValueError, OSError) as exc:
        parser.exit(1, f"ERROR {exc}\n")
    views = {v for row in records.values() for v in row.views}
    print(f"domain: {len(records)} records, {len(views)} views")
    for status in STATUSES:
        if status in ("Confirmed", "Derived"):
            continue
        ids = [row.id for row in records.values() if row.status == status]
        if ids:
            print(f"{status}: {', '.join(ids)}")


if __name__ == "__main__":
    main()
