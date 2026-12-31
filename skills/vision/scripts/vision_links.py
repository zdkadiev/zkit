#!/usr/bin/env python3
"""List explicit concept-to-vision links in one or more zkit roots, without fetching or writing."""
import argparse
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "swe-design-flow" / "scripts"))
from design_markdown import content_lines


QUOTE = re.compile(r"^ {0,3}> ?")
FIELD = re.compile(r"^\*\*(?:Vision|Видение):\*\*\s*(.*)$", re.I)
LINK = re.compile(r"\[([^\[\]]+)\]\(([^\s]+)\)")


def references(text):
    """Only quoted metadata above the first section can associate a project."""
    lines = text.splitlines()
    unquoted = [QUOTE.sub("", line) for line in lines]
    for index, line in content_lines(unquoted):
        if re.match(r"^ {0,3}#{2,6}\s", line):
            break
        if QUOTE.match(lines[index]) and (field := FIELD.fullmatch(line.strip())):
            yield index + 1, field[1]


def target(concept, field):
    link = LINK.fullmatch(field)
    if not link or not link[1].strip():
        raise ValueError("expected a Markdown link with a title")
    address = link[2]
    url = urlsplit(address)
    if url.scheme == "https" and url.hostname and url.username is None:
        return address.partition("#")[0], "external"
    path = unquote(url.path, errors="strict")
    if (url.scheme or url.netloc or url.query or not path or Path(path).is_absolute()
            or "\\" in path or "\x00" in path):
        raise ValueError("expected a relative file path or HTTPS URL")
    source = (concept.parent / path).resolve()
    return str(source), "present" if source.is_file() else "missing"


def inspect(roots):
    groups = {}
    unlinked, errors = [], []
    for root in sorted({p.resolve() for p in roots}):
        if not root.is_dir():
            errors.append(f"{root}: zkit directory not found")
            continue
        shared = root / "vision.md"
        if shared.is_file():
            groups.setdefault((str(shared.resolve()), "present"), set())
        for directory in sorted(root.iterdir()):
            if directory.name.startswith(".") or directory.is_symlink() or not directory.is_dir():
                continue
            concept = directory / "concept.md"
            if concept.is_symlink() or not concept.is_file():
                continue
            try:
                refs = list(references(concept.read_text(encoding="utf-8")))
            except (OSError, UnicodeError) as exc:
                errors.append(f"{concept}: {exc}")
                continue
            if not refs:
                unlinked.append(str(directory))
            for line, field in refs:
                try:
                    source, status = target(concept, field)
                except (ValueError, OSError, RuntimeError) as exc:
                    errors.append(f"{concept}:{line}: {exc}")
                    continue
                groups.setdefault((source, status), set()).add(str(directory))
                if status == "missing":
                    errors.append(f"{concept}:{line}: missing vision file {source}")
    return {
        "visions": [{"source": source, "status": status, "projects": sorted(projects)}
                    for (source, status), projects in sorted(groups.items())],
        "unlinked": unlinked,
        "errors": errors,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("roots", type=Path, nargs="*", default=[Path("docs/zkit")])
    report = inspect(parser.parse_args().roots)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if report["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
