"""Read the two catalogs in an optional domain.md. Share valid rows with link publication."""
from dataclasses import dataclass
import re

from design_markdown import ID_HEADERS, cell_values, content_lines
from ids import rx


# The first spelling of a field is also its key in a parsed record.
FIELDS = {
    "concept": "понятие", "meaning": "значение", "identity and lifetime": "идентичность и срок жизни",
    "from": "от", "relation": "связь", "to": "к", "views": "проекции",
    "status": "статус", "basis": "основание",
}
COLUMNS = {label: key for key, ru in FIELDS.items() for label in (key, ru)}
STATUSES = {
    "Confirmed": "Подтверждено", "Derived": "Выведено", "Assumed": "Допущение",
    "Proposed": "Предложено", "Open": "Открыто", "Conflicting": "Противоречие",
}
VIEWS = {
    "Structural": "Структурная", "Organisational": "Организационная", "Economic": "Экономическая",
    "Temporal": "Временная", "Governance": "Управленческая", "Informational": "Информационная",
}
REQUIRED = {
    "DM": ("concept", "meaning", "identity and lifetime", "status", "basis"),
    "DL": ("from", "relation", "to", "views", "status", "basis"),
}


@dataclass
class DomainRecord:
    id: str
    line: int
    name_column: int
    fields: dict
    status: str
    views: tuple


def canonical(value, choices, field):
    if field == "view" and value.casefold() == "organizational":
        return "Organisational"
    for en, ru in choices.items():
        if value.casefold() in (en.casefold(), ru.casefold()):
            return en
    raise ValueError(f"unknown {field} {value!r}")


def parse_row(line, headers, cells):
    rid = cells[0]
    if not re.fullmatch(rx("DM", "DL"), rid):
        raise ValueError(f"invalid domain ID {rid!r}")
    if len(cells) != len(headers):
        raise ValueError(f"{rid} has {len(cells)} cells for {len(headers)} columns")
    kind = rid.partition("-")[0]
    for key in REQUIRED[kind]:
        if headers.count(key) != 1:
            raise ValueError(f"{rid} needs exactly one '{key}' column")
        if not cells[headers.index(key)].strip(" —-"):
            raise ValueError(f"{rid} has empty {key}")
    fields = dict(zip(headers, cells))
    status = canonical(fields["status"], STATUSES, "status")
    views = ()
    if kind == "DL":
        views = tuple(canonical(v.strip(), VIEWS, "view") for v in fields["views"].split(","))
        if len(set(views)) != len(views):
            raise ValueError(f"{rid} repeats a view")
    return DomainRecord(rid, line, headers.index("concept" if kind == "DM" else "relation"),
                        fields, status, views)


def parse_domain(text):
    """Return records and line-specific diagnostics, ignoring examples and cross-reference tables."""
    records, errors, seen = {}, [], set()
    headers = None
    previous = -2
    for index, line in content_lines(text.splitlines()):
        if not re.match(r"^ {0,3}\|", line):
            continue
        if index != previous + 1:
            headers = None
        previous = index
        cells = cell_values(line)
        if not cells:
            continue
        if headers is None:
            labels = [COLUMNS.get(h.casefold(), h.casefold()) for h in cells]
            if labels[0] in ID_HEADERS and any(
                key in labels for key in ("concept", "relation", "identity and lifetime", "views")
            ):
                headers = labels
                start = index
            continue
        if index == start + 1:
            if len(cells) != len(headers) or not all(re.fullmatch(r":?-+:?", c) for c in cells):
                errors.append(f"line {index+1}: invalid domain table separator")
                headers = None
            continue
        try:
            row = parse_row(index + 1, headers, cells)
        except ValueError as exc:
            errors.append(f"line {index+1}: {exc}")
            continue
        if row.id in seen:
            errors.append(f"line {row.line}: duplicate {row.id}")
            records.pop(row.id, None)
        else:
            seen.add(row.id)
            records[row.id] = row

    for row in records.values():
        if not row.views:
            continue
        for key in ("from", "to"):
            target = row.fields[key]
            if target not in records or not target.startswith("DM-"):
                errors.append(f"line {row.line}: {row.id} {key} needs a declared concept, got {target!r}")
    for kind in REQUIRED:
        if not any(rid.startswith(kind + "-") for rid in records):
            errors.append(f"missing {kind} catalog or no valid rows")
    return records, errors
