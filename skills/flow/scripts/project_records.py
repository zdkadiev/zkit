"""Read the same stage and decision state in the session hook, linker and checkers."""

from dataclasses import dataclass
from pathlib import Path
import re

from design_markdown import ANCHOR, content_lines

STAGES = (
    "concept",
    "requirements",
    "resource-math",
    "ux",
    "contracts",
    "data",
    "architecture",
    "mechanics",
    "resilience",
    "roadmap",
)

STATUS = re.compile(r"^(?:>\s*)?(?:\*\*)?(?:Status|Статус)\s*:(?:\*\*)?\s*([^·\n]+)", re.I)
DECISION = re.compile(r"^ {0,3}###\s+(D-\d+)\s*(?:\(([^)]*)\))?\s*[:–—-]\s*(\S.*)$")
EXPLICIT_ID = re.compile(r"\s*\{#(D-\d+)\}\s*$")
RETIRED = re.compile(r"\b(?:superseded|withdrawn|revoked|replaced|заменено|отозвано|отменено)\b", re.I)
PROVISIONAL = re.compile(
    r"\b(?:draft|pending|proposed|conditional\w*|tentative\w*|unconfirmed|not approved|"
    r"черновик|ожидает|условно|предварительно|не подтверждено)\b",
    re.I,
)
EVIDENCE = re.compile(r"(?:known|measured|assumed|известно|измерено|допущение|допущено)", re.I)
APPROVED = re.compile(r"^(?:accepted|approved|agreed|принято|согласовано|утверждено)\b", re.I)


def is_agreed(text):
    """Only a status in the document header can close a stage."""
    for _, line in content_lines(text.splitlines()):
        if re.match(r"^ {0,3}#{2,6}\s", line):
            break
        match = STATUS.match(line.strip())
        if match:
            return match[1].strip().casefold() in {"agreed", "согласовано"}
    return False


@dataclass(frozen=True)
class Decision:
    id: str
    title: str
    status: str
    note: str
    start: int  # zero-based line of the heading, excluding an optional anchor
    end: int  # first line outside this entry
    anchored: bool
    scope: str

    @property
    def retired(self):
        return bool(RETIRED.search(self.status) or RETIRED.search(self.note))

    @property
    def approved(self):
        return bool(APPROVED.match(self.status) and not PROVISIONAL.search(self.status) and not self.retired)

    @property
    def skips_ux(self):
        # The original UX skill also emits a standalone heading without a status.
        return (
            not self.retired
            and (not self.status or self.approved)
            and bool(re.match(r"ux:\s*not applicable\b", self.title, re.I))
        )


def parse_decisions(text):
    """Index real headings, keeping original line boundaries for lossless edits."""
    lines = text.splitlines()
    headings = []
    anchors = {}
    seen = set()
    for i, line in content_lines(lines):
        anchor = ANCHOR.fullmatch(line.strip())
        if anchor and re.fullmatch(r"D-\d+", anchor["anchor_id"]):
            key = anchor["anchor_id"]
            if key in anchors:
                raise ValueError(f"decisions.md:{i+1}: duplicate anchor {key}")
            anchors[key] = i
        if not re.match(r"^ {0,3}###\s*D-", line):
            continue
        match = DECISION.fullmatch(line.rstrip())
        if not match:
            raise ValueError(f"decisions.md:{i+1}: expected '### D-n: title' or '### D-n — title'")
        key, note, title = match.groups()
        if key in seen:
            raise ValueError(f"decisions.md:{i+1}: duplicate decision {key}")
        seen.add(key)
        explicit_id = EXPLICIT_ID.search(title)
        if explicit_id:
            if explicit_id[1] != key or not title[: explicit_id.start()].strip():
                raise ValueError(f"decisions.md:{i+1}: inconsistent heading for {key}")
            title = title[: explicit_id.start()].strip()
        headings.append((i, key, title, note or "", bool(explicit_id)))
    previous = -1
    records = {}
    for position, (start, key, title, note, explicit) in enumerate(headings):
        anchor = anchors.get(key)
        if anchor is not None and (
            not previous < anchor < start or any(line.strip() for line in lines[anchor + 1 : start])
        ):
            raise ValueError(f"decisions.md:{anchor+1}: misplaced anchor {key}")
        end = len(lines)
        if position + 1 < len(headings):
            next_line, next_key, *_ = headings[position + 1]
            end = anchors.get(next_key, next_line)
        status = None
        for offset, raw in content_lines(lines[start + 1 : end]):
            line = raw.strip().removeprefix(">").strip()
            if not line:
                continue
            fields = [part.strip() for part in line.split("·")]
            matches = [STATUS.match(part) for part in fields if STATUS.match(part)]
            if matches:
                if status or len(matches) > 1:
                    raise ValueError(f"decisions.md:{start+offset+2}: multiple statuses for {key}")
                status = matches[0]
            elif not re.match(r"^(?:\*\*)?(?:date|дата):", line, re.I):
                break
        # Automatic backlinks and examples must not grant an exception.
        scope = [title]
        for _, line in content_lines(lines[start + 1 : end]):
            if re.match(r"^ {0,3}#{1,2}\s", line):
                break
            if not line.startswith("**Связи:**") and not STATUS.match(line.strip()):
                scope.append(line)
        records[key] = Decision(
            key,
            title,
            status[1].strip() if status else note,
            note,
            start,
            end,
            explicit or anchor is not None,
            "\n".join(scope),
        )
        previous = start
    for key in anchors.keys() - seen:
        raise ValueError(f"decisions.md:{anchors[key]+1}: missing heading for {key}")
    return records


def checked_decisions(text, error):
    """Report malformed records through a checker's existing error collector."""
    try:
        return parse_decisions(text or "")
    except ValueError as exc:
        error(str(exc))
        return {}


def project_decisions(directory, error):
    path = Path(directory, "decisions.md")
    return checked_decisions(path.read_text(encoding="utf-8") if path.is_file() else "", error)


def decision_references(text):
    """Keep distinct IDs in document order."""
    return list(dict.fromkeys(re.findall(r"(?<![\w-])D-\d+\b", text)))


def approved_exception(records, value, subject, pattern, error):
    """Tie an exception to its authorising decision, independently of generated backlinks."""
    match = re.fullmatch(r"(D-\d+)|\[(D-\d+)\]\((?:\./)?decisions\.md#\2\)", value.strip())
    if not match:
        if decision_references(value):
            error(f"{subject}: expected one explicit accepting decision, got {value!r}")
        return False
    key = match[1] or match[2]
    record = records.get(key)
    if not record or not record.approved:
        error(f"{subject}: {key} is missing, superseded or not approved")
        return False
    if not re.search(pattern, record.scope, re.I):
        error(f"{subject}: {key} does not name this exception")
        return False
    return True


def accepts_limit(records, accepted_by, limit_id, error):
    return approved_exception(
        records, accepted_by, limit_id, rf"(?<![\w-]){re.escape(limit_id)}(?![\w-])", error
    )
