#!/usr/bin/env python3
"""Search index and page for the local design preview. Stdlib only.

Collects the design records and documents of the preview snapshot, gives the
records that the snapshot does not anchor yet a stable target, and writes an
offline search page with type-ahead suggestions and linked tables.
"""

from html import escape
import json
from pathlib import Path
import re
from urllib.parse import quote

from design_markdown import cell_matches, content_lines
from ids import IDS
from record_anchors import RECORD_HEADING, table_rows

# Record kinds defined outside the design documents that the inventory parses.
EXTRA_KINDS = {
    "requirements.md": ("FR", "NFR", "C", "P", "Q"),
    "ux.md": ("U", "J"),
    "resilience.md": ("F", "T", "O", "DR", "RA", "RL"),
    "roadmap.md": ("PH", "G", "EP", "TK"),
    "decisions.md": ("D",),
}
LIST_KINDS = ("P", "Q")
TITLE_COLUMNS = {
    "FR": r"requirement\b|требовани",
    "NFR": r"requirement\b|требовани",
    "C": r"constraint\b|ограничени",
    "U": r"surface\b|поверхност",
    "J": r"journey\b|сценарий|путь",
    "F": r"failure\b|отказ",
    "T": r"threat\b|угроз",
    "O": r"signal\b|сигнал",
    "DR": r"drill\b|how\b|как\b|проверк",
    "RA": r"assumption\b|допущени|предположени",
    "RL": r"limit\b|лимит|предел",
    "PH": r"phase\b|фаза|этап",
    "G": r"criteria\b|критери",
    "EP": r"epic\b|эпик",
    "TK": r"task\b|задача",
}
LIST_ITEM = re.compile(r"^(\s*(?:[-*]|\d+\.)\s*)\*\*([PQ]-\d+)\b[^*]*\*\*\s*(.*)$")
LINK = re.compile(r"\[([^\[\]]+)\]\([^()\s]+\)")
HEADING = re.compile(r"^ {0,3}#\s+(.+?)\s*#*\s*$")
ORDER = {prefix: index for index, prefix in enumerate(IDS)}


def plain(text):
    text = LINK.sub(r"\1", text).replace("**", "").replace("`", "")
    return re.sub(r"\s+", " ", text).strip(" —–-·")


def document_url(relative, anchor=""):
    url = "/docs/" + quote(Path(relative).as_posix(), safe="/")
    return url + ("#" + quote(anchor, safe="-._~") if anchor else "")


def _definitions(relative, text):
    """Records defined by one extra document: table rows, P/Q list items, D headings."""
    kinds = EXTRA_KINDS.get(relative.name, ())
    found = []
    for number, headers, values in table_rows(text):
        if not values:
            continue
        rid = values[0].strip()
        kind = rid.partition("-")[0]
        if kind not in kinds or not re.fullmatch(r"%s-\d+" % re.escape(kind), rid):
            continue
        pattern = TITLE_COLUMNS.get(kind)
        column = next((i for i, h in enumerate(headers) if pattern and re.search(pattern, h, re.I)), None)
        title = values[column] if column is not None and column < len(values) and values[column].strip() else (
            values[1] if len(values) > 1 else "")
        found.append({"id": rid, "kind": kind, "title": plain(title), "line": number - 1, "where": "table"})
    for index, line in content_lines(text.splitlines(), skip_references=True, skip_model=True):
        item = LIST_ITEM.match(line)
        if item and item[2].partition("-")[0] in kinds:
            rid = item[2]
            found.append({"id": rid, "kind": rid.partition("-")[0], "title": plain(item[3]),
                          "line": index, "where": "list"})
        heading = RECORD_HEADING.match(line)
        if heading:
            rid, title = heading.groups()
            kind = rid.partition("-")[0]
            if kind in kinds and kind not in LIST_KINDS:
                found.append({"id": rid, "kind": kind, "title": plain(title), "line": index, "where": "heading"})
    found.sort(key=lambda item: item["line"])
    unique = {}
    for item in found:
        unique.setdefault(item["id"], item)
    return list(unique.values())


def _add_anchors(text, items):
    """Give each record one stable target without disturbing the rendered tables."""
    lines = text.splitlines(keepends=True)
    newline = "\r\n" if "\r\n" in text else "\n"
    for item in sorted(items, key=lambda entry: entry["line"], reverse=True):
        rid = item["id"]
        anchor = '<a id="%s"></a>' % rid
        index = item["line"]
        line = lines[index]
        if anchor.casefold() in line.casefold():
            continue
        if item["where"] == "table":
            cells = cell_matches(line)
            if not cells:
                continue
            cell = cells[0]
            offset = cell.start(1) + len(cell[1]) - len(cell[1].lstrip())
            lines[index] = line[:offset] + anchor + line[offset:]
        elif item["where"] == "list":
            match = LIST_ITEM.match(line)
            if not match:
                continue
            offset = match.end(1)
            lines[index] = line[:offset] + anchor + line[offset:]
        else:
            if index and anchor.casefold() in lines[index - 1].casefold():
                continue
            lines.insert(index, anchor + newline)
    return "".join(lines)


def _title(text, fallback):
    for line in text.splitlines():
        heading = HEADING.match(line)
        if heading:
            return plain(heading[1]) or fallback
    return fallback


def _report(report, anchor):
    for line in report.splitlines()[:4]:
        if anchor.casefold() in line.casefold():
            return report
    return anchor + "\n" + report


def build_search_index(sources, records):
    """Index the snapshot's records and documents; anchors unpublished records in the snapshot."""
    sources = Path(sources)
    entries = {}
    for rid, rec in records.records.items():
        anchor = rec.anchor or ""
        entries[rid] = {"id": rid, "kind": rec.kind, "kindLabel": IDS.get(rec.kind, ("", rec.kind))[1],
                        "title": plain(rec.name), "doc": rec.document, "anchor": anchor,
                        "url": document_url(rec.document, anchor), "docUrl": document_url(rec.document)}
    for name in EXTRA_KINDS:
        path = sources / name
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        items = _definitions(Path(name), text)
        if items:
            path.write_text(_add_anchors(text, items), encoding="utf-8")
        for item in items:
            if item["id"] in entries:
                continue
            entries[item["id"]] = {"id": item["id"], "kind": item["kind"],
                                   "kindLabel": IDS.get(item["kind"], ("", item["kind"]))[1],
                                   "title": item["title"], "doc": name, "anchor": item["id"],
                                   "url": document_url(name, item["id"]), "docUrl": document_url(name)}
    research = sources / "research"
    if research.is_dir():
        for path in sorted(research.glob("R-*.md")):
            match = re.fullmatch(r"(R-\d+)-.+\.md", path.name)
            if not match or not path.is_file() or match[1] in entries:
                continue
            relative = path.relative_to(sources).as_posix()
            text = path.read_text(encoding="utf-8")
            updated = _report(text, '<a id="%s"></a>' % match[1])
            if updated != text:
                path.write_text(updated, encoding="utf-8")
            entries[match[1]] = {"id": match[1], "kind": "R", "kindLabel": IDS["R"][1],
                                 "title": _title(text, relative), "doc": relative, "anchor": match[1],
                                 "url": document_url(relative, match[1]), "docUrl": document_url(relative)}

    def key(entry):
        prefix, _, number = entry["id"].partition("-")
        return (ORDER.get(prefix, len(ORDER)), int(number) if number.isdigit() else 0, entry["id"])

    documents = []
    for path in sorted(sources.rglob("*.md")):
        relative = path.relative_to(sources).as_posix()
        documents.append({"path": relative, "title": _title(path.read_text(encoding="utf-8"), relative),
                          "url": document_url(relative)})
    return {"project": sources.name, "records": sorted(entries.values(), key=key), "documents": documents}


SEARCH_STYLE = """body{max-width:78rem;margin:2rem auto;padding:0 1.5rem;font:16px/1.55 system-ui,sans-serif}
h1,h2,h3{line-height:1.22}table{border-collapse:collapse;display:block;overflow-x:auto}
td,th{padding:.4rem .65rem;border:1px solid #bbb;text-align:left}code{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
nav{margin-bottom:2rem}.hint{max-width:60rem;color:#333}.search{position:relative;max-width:46rem}
.search label{display:block;font-weight:600;margin-bottom:.4rem}
#q{width:100%;box-sizing:border-box;font:inherit;padding:.55rem .7rem;border:1px solid #888;border-radius:.35rem}
#suggestions{list-style:none;margin:.3rem 0 0;padding:0;border:1px solid #bbb;border-radius:.35rem;background:#fff;max-height:22rem;overflow:auto}
#suggestions li{display:flex;gap:.6rem;align-items:baseline;padding:.45rem .7rem;cursor:pointer}
#suggestions li[aria-selected="true"],#suggestions li:hover{background:#eef4ff}
.sid{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-weight:600;white-space:nowrap}
.stitle{flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;color:#222}
.sdoc{color:#666;font-size:.85em;white-space:nowrap}.count{font-weight:400;color:#666;font-size:.8em;margin-left:.4rem}
.empty,.status{color:#666}kbd{font:inherit;border:1px solid #bbb;border-radius:.25rem;padding:0 .3rem;background:#f6f6f6}
[hidden]{display:none!important}"""

SEARCH_JS = r"""(function () {
  "use strict";
  var data = JSON.parse(document.getElementById("search-index").textContent);
  var input = document.getElementById("q");
  var list = document.getElementById("suggestions");
  var recBody = document.querySelector("#records tbody");
  var docBody = document.querySelector("#docs tbody");
  var recCount = document.getElementById("records-count");
  var docCount = document.getElementById("docs-count");
  var recEmpty = document.getElementById("records-empty");
  var docEmpty = document.getElementById("docs-empty");
  var status = document.getElementById("status");
  var active = -1;
  var options = [];

  function norm(value) { return String(value).toLowerCase().replace(/ё/g, "е"); }

  var records = data.records.map(function (r, i) {
    r.order = i;
    r.hay = norm([r.id, r.title, r.kindLabel, r.doc].join(" "));
    return r;
  });
  var documents = data.documents.map(function (d, i) {
    d.order = i;
    d.hay = norm(d.path + " " + d.title);
    return d;
  });

  function terms(value) { return norm(value).split(/\s+/).filter(Boolean); }

  function hasAll(hay, wanted) {
    for (var i = 0; i < wanted.length; i++) if (hay.indexOf(wanted[i]) === -1) return false;
    return true;
  }

  function recordScore(r, q, wanted) {
    if (!hasAll(r.hay, wanted)) return 0;
    var id = norm(r.id);
    var s = 1;
    if (q && id === q) s += 1000;
    else if (q && id.indexOf(q) === 0) s += 500 - Math.min(id.length, 100);
    else if (q && id.indexOf(q) !== -1) s += 300;
    if (q && norm(r.title).indexOf(q) !== -1) s += 120;
    if (q && norm(r.kindLabel).indexOf(q) !== -1) s += 60;
    if (q && norm(r.doc).indexOf(q) !== -1) s += 40;
    return s;
  }

  function documentScore(d, q, wanted) {
    if (!hasAll(d.hay, wanted)) return 0;
    var path = norm(d.path);
    var s = 1;
    if (q && path === q) s += 500;
    else if (q && path.indexOf(q) === 0) s += 300;
    else if (q && path.indexOf(q) !== -1) s += 150;
    if (q && norm(d.title).indexOf(q) !== -1) s += 100;
    return s;
  }

  function ranked(items, scorer, q, wanted) {
    var scored = [];
    for (var i = 0; i < items.length; i++) {
      var score = scorer(items[i], q, wanted);
      if (score) scored.push({ item: items[i], score: score });
    }
    scored.sort(function (a, b) { return b.score - a.score || a.item.order - b.item.order; });
    return scored.map(function (entry) { return entry.item; });
  }

  function link(href, text) {
    var a = document.createElement("a");
    a.href = href;
    a.textContent = text;
    return a;
  }

  function cell(row, content) {
    var td = document.createElement("td");
    if (typeof content === "string") td.textContent = content;
    else { td.className = "sid"; td.appendChild(content); }
    row.appendChild(td);
  }

  function clear(node) { while (node.firstChild) node.removeChild(node.firstChild); }

  function renderRecords(found) {
    clear(recBody);
    found.forEach(function (r) {
      var row = document.createElement("tr");
      cell(row, link(r.url, r.id));
      cell(row, r.kindLabel);
      cell(row, r.title);
      cell(row, link(r.docUrl, r.doc));
      recBody.appendChild(row);
    });
    recCount.textContent = found.length === records.length ? "" : found.length + " of " + records.length;
    recEmpty.hidden = found.length !== 0;
  }

  function renderDocuments(found) {
    clear(docBody);
    found.forEach(function (d) {
      var row = document.createElement("tr");
      cell(row, link(d.url, d.path));
      cell(row, d.title);
      docBody.appendChild(row);
    });
    docCount.textContent = found.length === documents.length ? "" : found.length + " of " + documents.length;
    docEmpty.hidden = found.length !== 0;
  }

  function hide() {
    list.hidden = true;
    clear(list);
    options = [];
    active = -1;
    input.setAttribute("aria-expanded", "false");
    input.removeAttribute("aria-activedescendant");
  }

  function select(index) {
    active = index;
    var items = list.querySelectorAll("li");
    for (var i = 0; i < items.length; i++) {
      items[i].setAttribute("aria-selected", i === active ? "true" : "false");
      if (i === active) items[i].scrollIntoView({ block: "nearest" });
    }
    if (active >= 0) input.setAttribute("aria-activedescendant", "suggestion-" + active);
    else input.removeAttribute("aria-activedescendant");
  }

  function renderSuggestions(foundRecords, foundDocuments) {
    clear(list);
    options = [];
    if (!input.value.trim()) { hide(); return; }
    var i;
    for (i = 0; i < foundRecords.length && options.length < 5; i++) options.push({ type: "record", item: foundRecords[i] });
    for (i = 0; i < foundDocuments.length && options.length < 8; i++) options.push({ type: "document", item: foundDocuments[i] });
    if (!options.length) { hide(); return; }
    options.forEach(function (option, index) {
      var li = document.createElement("li");
      li.id = "suggestion-" + index;
      li.setAttribute("role", "option");
      li.setAttribute("aria-selected", "false");
      var id = document.createElement("span");
      id.className = "sid";
      id.textContent = option.type === "record" ? option.item.id : option.item.path;
      var title = document.createElement("span");
      title.className = "stitle";
      title.textContent = option.item.title;
      var doc = document.createElement("span");
      doc.className = "sdoc";
      doc.textContent = option.type === "record" ? option.item.doc : "document";
      li.appendChild(id); li.appendChild(title); li.appendChild(doc);
      li.addEventListener("mousedown", function (event) {
        event.preventDefault();
        window.location.href = option.item.url;
      });
      list.appendChild(li);
    });
    list.hidden = false;
    input.setAttribute("aria-expanded", "true");
    active = -1;
    input.removeAttribute("aria-activedescendant");
  }

  function update() {
    var value = input.value;
    var q = norm(value.trim());
    var wanted = terms(value);
    var foundRecords = ranked(records, recordScore, q, wanted);
    var foundDocuments = ranked(documents, documentScore, q, wanted);
    renderRecords(foundRecords);
    renderDocuments(foundDocuments);
    renderSuggestions(foundRecords, foundDocuments);
    status.textContent = wanted.length
      ? foundRecords.length + " records and " + foundDocuments.length + " documents match “" + value.trim() + "”"
      : "";
  }

  input.addEventListener("input", update);
  input.addEventListener("focus", function () { if (input.value.trim()) update(); });
  input.addEventListener("keydown", function (event) {
    if (event.key === "ArrowDown" || event.key === "ArrowUp") {
      if (!options.length) return;
      event.preventDefault();
      var next = event.key === "ArrowDown" ? (active + 1) % options.length : (active <= 0 ? options.length - 1 : active - 1);
      select(next);
    } else if (event.key === "Enter") {
      var choice = options[active >= 0 ? active : 0];
      if (choice) { event.preventDefault(); window.location.href = choice.item.url; }
    } else if (event.key === "Tab" && !event.shiftKey && !list.hidden && options.length) {
      event.preventDefault();
      var pick = options[active >= 0 ? active : 0];
      input.value = pick.type === "record" ? pick.item.id : pick.item.path;
      update();
    } else if (event.key === "Escape") {
      hide();
    }
  });
  input.addEventListener("blur", function () { window.setTimeout(hide, 120); });
  try {
    var initial = new URLSearchParams(window.location.search).get("q");
    if (initial) input.value = initial;
  } catch (error) { /* older browsers keep the empty field */ }
  update();
})();
"""

SEARCH_HTML = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'unsafe-inline'; img-src 'self' data:; base-uri 'none'; form-action 'none'">
<title>__TITLE__</title>
<style>__STYLE__</style>
</head>
<body>
<nav>__NAV__</nav>
<h1>Search</h1>
<p class="hint">Type a record ID such as <code>FR-1</code>, <code>B-2</code> or <code>DR-1</code>, a word from a title, or a document name. Use <kbd>↑</kbd> <kbd>↓</kbd> to pick a suggestion, <kbd>Tab</kbd> to complete it and <kbd>Enter</kbd> to open it.</p>
<div class="search">
<label for="q">Find a record or a document</label>
<input id="q" type="search" role="combobox" aria-expanded="false" aria-controls="suggestions" aria-autocomplete="list" autocomplete="off" spellcheck="false" placeholder="FR-1, scenario, requirements.md">
<ul id="suggestions" role="listbox" aria-label="Suggestions" hidden></ul>
</div>
<p id="status" class="status" role="status" aria-live="polite"></p>
<h2>Records <span id="records-count" class="count"></span></h2>
<table id="records"><thead><tr><th>ID</th><th>Kind</th><th>Title</th><th>Document</th></tr></thead><tbody></tbody></table>
<p id="records-empty" class="empty" hidden>No matching records.</p>
<h2>Documents <span id="docs-count" class="count"></span></h2>
<table id="docs"><thead><tr><th>Document</th><th>Title</th></tr></thead><tbody></tbody></table>
<p id="docs-empty" class="empty" hidden>No matching documents.</p>
<script type="application/json" id="search-index">__INDEX__</script>
<script src="/search.js" defer></script>
</body>
</html>
"""


def render_search_page(index, navigation):
    payload = (json.dumps(index, ensure_ascii=False, separators=(",", ":"))
               .replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026"))
    title = "Search — " + (index.get("project") or "zkit")
    return (SEARCH_HTML.replace("__TITLE__", escape(title)).replace("__STYLE__", SEARCH_STYLE)
            .replace("__NAV__", navigation).replace("__INDEX__", payload))


def write_search(site, index, navigation):
    """Write the search page and its script into the built preview site."""
    site = Path(site)
    site.mkdir(parents=True, exist_ok=True)
    (site / "search.js").write_text(SEARCH_JS, encoding="utf-8")
    (site / "search.html").write_text(render_search_page(index, navigation), encoding="utf-8")
