"""Refresh generated portions of journals and reports without rebuilding authored text."""

import re

from design_markdown import content_lines
from project_records import parse_decisions, decision_references

LINKS = "<!-- links -->"
END_LINKS = "<!-- /links -->"
REPORT_MARKER = "<!-- собирается link_docs.py, не править вручную -->"
REPORT_END = "<!-- /zkit:used-in -->"
SUMMARY_HEADER = ("| # | Решение | Статус |", "|---|---|---|")


def newline(text):
    return "\r\n" if "\r\n" in text else "\n"


def marker_lines(lines, markers):
    """Recognise whole-line generated markers outside Markdown examples."""
    visible = ["marker" if line.strip() in markers else line for line in lines]
    return [i for i, _ in content_lines(visible) if lines[i].strip() in markers]


def append_block(lines, block, nl):
    if lines and not lines[-1].endswith("\n"):
        lines.append(nl)
    if lines and lines[-1].strip():
        lines.append(nl)
    lines.append(block)


def update_summary(prefix, rows, nl):
    lines = prefix.splitlines(keepends=True)
    visible = dict(content_lines(lines))
    table = nl.join((*SUMMARY_HEADER, *rows)) + nl
    starts = [
        i
        for i in visible
        if lines[i].strip() == SUMMARY_HEADER[0]
        and i + 1 in visible
        and lines[i + 1].strip() == SUMMARY_HEADER[1]
    ]
    if len(starts) > 1:
        raise ValueError("decisions.md: multiple decision summary tables")
    if starts:
        start = starts[0]
        end = start + 2
        while end in visible and lines[end].lstrip().startswith("|"):
            if not re.match(r"^\| \[(D-\d+)\]\(#\1\) \| .+ \| .* \|\s*$", lines[end]):
                raise ValueError(f"decisions.md:{end+1}: unexpected summary row, review manually")
            end += 1
        lines[start:end] = [table]
    else:
        has_heading = any(line.strip() == "## Сводка" for line in visible.values())
        intro = "" if has_heading else f"## Сводка{nl}{nl}"
        index = next((i for i, line in visible.items() if line.strip() == "## Решения"), len(lines))
        front = lines[:index]
        append_block(front, intro + table + nl, nl)
        if index == len(lines):
            front.append(f"## Решения{nl}{nl}")
        lines = front + lines[index:]
    return "".join(lines)


def backlink_range(lines, record):
    markers = marker_lines(lines[record.start : record.end], (LINKS, END_LINKS))
    if not markers:
        return None
    start = record.start + markers[0]
    if (
        markers != [markers[0], markers[0] + 2]
        or lines[start].strip() != LINKS
        or lines[start + 2].strip() != END_LINKS
        or not lines[start + 1].startswith("**Связи:**")
    ):
        raise ValueError(f"decisions.md:{start+1}: malformed backlinks for {record.id}")
    return start, start + 3


def render_decisions(source, decisions, references):
    if not decisions:
        return source
    nl = newline(source)
    lines = source.splitlines(keepends=True)
    rows, blocks, backlinks = [], [], {}
    for key, record in decisions.items():
        span = backlink_range(lines, record)
        body = lines[record.start + 1 : record.end]
        if span:
            body = lines[record.start + 1 : span[0]] + lines[span[1] : record.end]
        cited = decision_references("\n".join(line for _, line in content_lines(body)))
        for target in cited:
            if target != key:
                backlinks.setdefault(target, []).append(f"[{key}](#{key}): упоминает")
        title = re.sub(r"(?<!\\)\|", r"\\|", record.title)
        status = record.status or "не указан"
        rows.append(f"| [{key}](#{key}) | {title} | {status} |")
        blocks.append((record, span))

    # Slice around the records. Never drop the space between neighbouring headings.
    first = blocks[0][0]
    prefix = lines[: first.start]
    while prefix and not prefix[-1].strip():
        if first.anchored:
            prefix.pop()
        else:
            break
    if prefix and re.fullmatch(r"""<a\s+id=['"]D-\d+['"]\s*></a>""", prefix[-1].strip(), re.I):
        prefix.pop()
    result = [update_summary("".join(prefix), rows, nl)]
    cursor = len(prefix)
    for record, span in blocks:
        result.extend(lines[cursor : record.start])
        if not record.anchored:
            result.append(f'<a id="{record.id}"></a>{nl}')
        refs = references(record.id) + backlinks.get(record.id, [])
        label = "; ".join(refs) or "пока нигде не используется"
        block = nl.join((LINKS, f"**Связи:** {label}", END_LINKS)) + nl
        if span:
            result.extend(lines[record.start : span[0]])
            result.append(block)
            result.extend(lines[span[1] : record.end])
        else:
            body = lines[record.start : record.end]
            # Do not place a new backlink after a later, unrelated section.
            split = next(
                (i for i, line in content_lines(body) if re.match(r"^ {0,3}#{1,2}\s", line)), len(body)
            )
            result.extend(body[:split])
            append_block(result, block, nl)
            if split < len(body) or record.end < len(lines):
                result.append(nl)
            result.extend(body[split:])
        cursor = record.end
    result.extend(lines[cursor:])
    text = "".join(result)
    if list(parse_decisions(text)) != list(decisions):
        raise ValueError("decisions.md: decision IDs changed while rebuilding links")
    return text


def render_report(source, refs, name):
    nl = newline(source)
    lines = source.splitlines(keepends=True)
    markers = marker_lines(lines, (REPORT_MARKER, REPORT_END))
    rows = ["- " + ref for ref in refs] or ["- пока нигде не используется"]
    block = nl.join((REPORT_MARKER, *rows, REPORT_END)) + nl
    if not markers:
        headings = [
            i
            for i, line in content_lines(lines)
            if line.strip().casefold() in {"## used in", "## используется в"}
        ]
        if headings:
            i = headings[0] + 1
            if not lines[i - 1].endswith("\n"):
                lines[i - 1] += nl
            lines.insert(i, block)
        else:
            append_block(lines, "## Используется в" + nl + block, nl)
        return "".join(lines)

    start = markers[0]
    if len(markers) > 2 or lines[start].strip() != REPORT_MARKER:
        raise ValueError(f"{name}:{start+1}: malformed research backlinks")
    end = start + 1
    while end < len(lines) and re.match(
        r"^- (?:пока нигде не используется\s*$|\[[\w.-]+\.md\]\(\.\./[\w.-]+\.md\): )", lines[end]
    ):
        end += 1
    if len(markers) == 2:
        if markers[1] != end or lines[end].strip() != REPORT_END:
            raise ValueError(f"{name}:{start+1}: unexpected text in generated research links")
        end += 1
    lines[start:end] = [block]
    return "".join(lines)
