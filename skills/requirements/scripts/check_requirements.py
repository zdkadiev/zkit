#!/usr/bin/env python3
"""Mechanical consistency check: requirements.md vs concept.md and decisions.md of one project.
Usage: check_requirements.py <project-dir>   (e.g. docs/zkit/mvp; exit 1 if any ERROR). Stdlib only.
Documents of the project: requirements.md, concept.md, decisions.md, research/R-<n>-<slug>.md."""
import re, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "swe-design-flow", "scripts"))
try: from ids import rx
except ImportError: sys.exit("ERROR: zkit id registry swe-design-flow/scripts/ids.py not found: run this script from the zkit plugin, not from a copied skill")
from project_records import checked_decisions, is_agreed

d = sys.argv[1] if len(sys.argv) > 1 else "docs/zkit"
from design_markdown import HEADING, cell_values, content_lines
def rdp(p): return open(p, encoding="utf-8").read() if os.path.exists(p) else None
req_p, con_p, dec_p = [os.path.join(d, n) for n in ("requirements.md", "concept.md", "decisions.md")]
req, con, dec = rdp(req_p), rdp(con_p), rdp(dec_p)
if req is None:
    sys.exit("ERROR: no requirements.md in %s (pass the project folder, e.g. docs/zkit/mvp)" % d)
out = []
def err(m): out.append("ERROR  " + m)
def warn(m): out.append("WARN   " + m)

# --- parse requirement rows by column name
col = {"priority": r"приоритет|priority", "source": r"источник|source",
       "basis": r"основа|basis", "check": r"критерий|измеря|acceptance|measured"}
rows, hdr = {}, None
for _, l in content_lines(req.splitlines()):
    if not l.startswith("|"): hdr = None; continue
    c = cell_values(l)
    if c and c[0].lower() == "id": hdr = [x.lower() for x in c]; continue
    m = re.match(r"(FR|NFR|C)-(\d+)$", c[0]) if hdr else None
    if not m: continue
    r = {"id": c[0], "kind": m.group(1), "text": " ".join(c)}
    for k, pat in col.items():
        i = next((n for n, h in enumerate(hdr) if re.search(pat, h)), None)
        r[k] = c[i] if i is not None and i < len(c) else None
    if r["id"] in rows: err("duplicate ID " + r["id"])
    r["measure"] = " ".join(cell for name, cell in zip(hdr, c)
                            if re.search(r"requirement|требован|acceptance|measured|критерий|измеря", name))
    rows[r["id"]] = r
reqs = [r for r in rows.values() if r["kind"] != "C"]

# --- row completeness
missing = set()
for r in rows.values():
    if r["kind"] == "C":
        if r["source"] == "": err("%s has no source" % r["id"])
        continue
    if r["priority"] not in ("Must", "Should", "Could"): err("%s: priority '%s' is not Must/Should/Could" % (r["id"], r["priority"]))
    for k in ("check", "source", "basis"):
        if r[k] is None: missing.add(k)
        elif not r[k]: err("%s has empty %s" % (r["id"], k))
    if r["kind"] == "NFR":
        measurable = re.sub(r"\b[A-Z]+-\d+\b", "", r["measure"])
        if not re.search(r"\d", measurable):
            warn("%s has no number" % r["id"])

for k in sorted(missing): warn("some requirement table has no %s column (template: ID, requirement, priority, acceptance, source, basis)" % k)

# --- header counts and Must share
head = req.split("\n## ")[0]
for kind in ("FR", "NFR", "C"):
    n = len([r for r in rows.values() if r["kind"] == kind])
    m = re.search(r"(\d+)\s*%s\b" % kind, head)
    if not m or int(m.group(1)) != n: err("header count for %s is '%s', actual %d" % (kind, m.group(1) if m else "missing", n))
cnt = dict((p, len([r for r in reqs if r["priority"] == p])) for p in ("Must", "Should", "Could"))
for p, n in cnt.items():
    m = re.search(r"%s\s*(\d+)" % p, head)
    if not m or int(m.group(1)) != n: err("header %s count is '%s', actual %d" % (p, m.group(1) if m else "missing", n))
if reqs and cnt["Must"] * 100 / len(reqs) > 40:
    warn("Must is %d%% (%d of %d); say why in the doc or cut" % (cnt["Must"] * 100 / len(reqs), cnt["Must"], len(reqs)))

# --- decisions cited exist, are not superseded, are links to an existing anchor
if dec is None:
    if re.search(r"\b" + rx("D") + r"\b", req): warn("cites decisions, but no decisions document for this pass")
else:
    known = checked_decisions(dec, err)
    dec_anchors = {key for key, record in known.items() if record.anchored}
    dead = {key for key, record in known.items() if record.retired}
    for dn in sorted(set(re.findall(r"\b" + rx("D") + r"\b", req))):
        if dn not in known: err("cites %s, not in decisions" % dn)
        elif dn in dead: err("cites %s, which is superseded" % dn)
    for dn in sorted(set(known) - dec_anchors): warn("%s has no anchor in the decisions file (run link_docs.py)" % dn)
    text = re.sub(r"```.*?```", "", "\n".join(l for l in req.split("\n") if not l.startswith(("#", ">"))), flags=re.S)
    bare = sorted(set(re.findall(r"(?<![\w\[/(#-])(" + rx("D") + r")(?![\w\]-])(?!\]\()", text)))
    if bare: err("decisions cited without a link: " + ", ".join(bare) + " (run link_docs.py)")
    for dn, frag in re.findall(r"\[(" + rx("D") + r")\]\([^)#]*#([^)]*)\)", req):
        if frag != dn or dn not in dec_anchors: err("link for %s points to a missing anchor #%s" % (dn, frag))

# --- research reports: cited ones exist and are real links; asked-for ones are linked both ways
rdir = os.path.join(d, "research")
files = sorted(f for f in os.listdir(rdir) if re.fullmatch(rx("R") + r"-.+\.md", f) and os.path.isfile(os.path.join(rdir, f))) if os.path.isdir(rdir) else []
for rn in sorted(set(re.findall(r"\[(" + rx("R") + r")\]", req))):
    if not any(f.startswith(rn + "-") for f in files): err("cites %s, no such report in research/" % rn)
    elif re.search(r"\[%s\](?!\()" % rn, req): err("%s is cited without a link to research/%s-*.md" % (rn, rn))
for f in files:
    rn = f.split("-")[0] + "-" + f.split("-")[1]
    head_r = open(os.path.join(rdir, f), encoding="utf-8").read().split("\n## ")[0]
    if re.search(r"requirements", head_r, re.I):
        if f not in req: warn("%s was asked by requirements but requirements.md does not link it" % f)
        if not re.search(r"requirements", open(os.path.join(rdir, f), encoding="utf-8").read()): warn("%s has no back-link to the requirements (run link_docs.py)" % f)

# --- cited concept sections exist
if con is not None:
    secs = set(re.findall(r"^##\s*(\d+)\.", con, re.M))
    for s in sorted(set(re.findall(r"(?:concept|концепт)\s*§\s*(\d+)", req, re.I))):
        if s not in secs: err("cites concept §%s, no such section" % s)

# --- traceability: every requirement id appears in the traceability section
tr = re.split(r"(?im)^##\s*\d*\.?\s*(?:трассировка|traceability)", req)
if len(tr) < 2: (err if con is not None else warn)("no traceability section")
else:
    body = re.split(r"(?m)^## ", tr[1])[0]
    # expand ranges like FR-13…FR-16
    ids = set(re.findall(rx("FR", "NFR", "C"), body))
    for a, b in re.findall((r"(" + rx("FR", "NFR") + r")\s*[…\-–]+\s*(?:" + rx("FR", "NFR", num=r"") + r")?(\d+)"), body):
        k, lo = a.split("-"); ids |= set("%s-%d" % (k, i) for i in range(int(lo), int(b) + 1))
    for i in rows:
        if i.startswith(("FR", "NFR")) and i not in ids: warn("%s is not mentioned in traceability" % i)
    for i in ids:
        if i not in rows: err("traceability mentions %s, which does not exist" % i)

# --- drift and verdict
if con is not None:
    cd = re.search(r"\*\*Дата:\*\*\s*([\d-]+)|\*\*Date:\*\*\s*([\d-]+)", con)
    bd = re.search(r"Основа:\*\*[^\n]*?(\d{4}-\d{2}-\d{2})|Based on:\*\*[^\n]*?(\d{4}-\d{2}-\d{2})", head)
    if cd and bd and (cd.group(1) or cd.group(2)) > (bd.group(1) or bd.group(2)): err("concept (%s) is newer than the date the requirements are based on (%s)" % (cd.group(1) or cd.group(2), bd.group(1) or bd.group(2)))
    if not bd: warn("header has no 'Based on: concept.md (date)'")
    v = re.search(r"(Validate first|Build smaller|Buy or reuse|Don't build|Build)\b", con.split("\n## ")[0])
    if v and v.group(1) in ("Validate first",) and not re.search(r"(?i)предусловия?|precondition", req): err("concept verdict is Validate first, but no preconditions")
    if v and not v.group(1) in re.sub(r"\*", "", head): warn("header does not repeat the concept verdict (%s)" % v.group(1))

# --- solution words outside constraints
body = re.split(r"(?im)^##\s*\d*\.?\s*(?:ограничения|constraints)", req)[0]
tech = re.findall(r"(?i)\b(postgres\w*|redis|kafka|rabbitmq|kubernetes|k8s|mongodb|graphql|docker|микросервис\w*)\b", body)
if tech: warn("solution words outside constraints: " + ", ".join(sorted(set(t.lower() for t in tech))))

# --- clarity gate: how much still rests on unconfirmed assumptions
agreed = is_agreed(head)
def open_questions(lines):
    section = status_index = None
    opened = 0
    for _, line in content_lines(lines):
        heading = HEADING.match(line)
        if heading:
            if section and len(heading[1]) <= section:
                section = None
            if heading[2].strip().casefold() in ("журнал вопросов", "interview log"):
                section = len(heading[1])
            status_index = None
            continue
        if not section or not line.lstrip().startswith("|"):
            status_index = None
            continue
        cells = cell_values(line)
        if status_index is None:
            status_index = next((i for i, h in enumerate(cells)
                                 if re.match(r"^(status|статус)\b", h, re.I)), None)
            continue
        if not cells or all(re.fullmatch(r":?-+:?", c) for c in cells):
            continue
        status = cells[status_index] if status_index < len(cells) else ""
        if not re.match(r"^(answered|closed|assumed|superseded|withdrawn|решено|отвечено|закрыт\w*|"
                        r"допущение|заменено|снято)\b", status.strip("* "), re.I):
            opened += 1
    return opened


def validations(lines):
    result = set()
    for _, line in content_lines(lines):
        match = re.match(r"^\s*(?:(?:[-*]|\d+\.)\s*\*\*(P-\d+)\.\*\*|\|\s*(P-\d+)\s*\|)", line)
        if match and not re.search(r"\b(withdrawn|отозвано)\b", line, re.I):
            result.add(match[1] or match[2])
    return result


def unresolved(basis, active):
    if not basis:
        return True
    basis = basis.casefold()
    references = set(re.findall(r"(?<![\w-])P-\d+\b", basis.upper()))
    if references:
        return not references.issubset(active)
    if re.match(r"^(unknown|pending|неизвестно)\b", basis):
        return True
    if re.search(r"\b(?:unconfirmed|not\s+(?:yet\s+)?confirmed|не\s*подтвержден\w*)\b", basis.replace("ё", "е")):
        # A known goal may explicitly describe delivery as unconfirmed.
        return not re.search(r"(?:выполнение|исполнение|implementation|delivery)\s+(?:не\s*подтвержд|unconfirmed)", basis)
    # A confirmation of one target cannot close a different, later assumption.
    parts = re.split(r"\b(?:assumed|допущени\w*|предположени\w*)\b", basis)
    return len(parts) > 1 and not re.search(r"\b(?:confirmed|подтвержд\w*)\b", parts[-1])


active = validations(req.splitlines())
loose = [r["id"] for r in reqs if r["priority"] == "Must" and unresolved(r["basis"], active)]
openq = open_questions(req.splitlines())
out.append("CLARITY %d Must requirement(s) rest on unconfirmed assumptions: %s; %d open question(s) in the log" % (len(loose), ", ".join(loose) or "-", openq))
if agreed and (loose or openq): err("status is 'agreed' but clarity gate is not passed (see CLARITY line)")
print("\n".join(out) if out else "OK: no findings")
print("%d requirements, %d constraints checked" % (len(reqs), len(rows) - len(reqs)))
sys.exit(1 if any(o.startswith("ERROR") for o in out) else 0)
