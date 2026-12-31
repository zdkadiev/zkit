#!/usr/bin/env python3
"""Keep the documents of one zkit project linked. Idempotent; stdlib only.

Layout:
  docs/zkit/<project>/               a project: 'mvp', a big feature, ... (kebab-case name)
      concept.md
      requirements.md                (later stages: resource-math.md, ux.md (optional), contracts.md, data.md, architecture.md, ...: add to STAGES)
      decisions.md                   ONE file: entries '### D-<n>: title', each with an <a id="D-<n>"> anchor
      research/R-<n>-<slug>.md       one file per research question; ids unique inside the project

Usage:
  link_docs.py <project-dir> --check  validate the proposed links, list changes, leave project files alone
  link_docs.py <project-dir>          validate, then refresh links and generated back-references
  link_docs.py <project-dir> --anchors-only
                                      refresh only stable design record anchors
  link_docs.py <zkit-root> --migrate --project <name>
                                      import older documents into a new directory and retain the originals
"""

import argparse
import ast
import os, re, sys
from pathlib import Path
from urllib.parse import unquote

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "swe-design-flow", "scripts"))
try:
    from ids import IDS, rx  # the id registry: one owner document per prefix
except ImportError:
    sys.exit(
        "ERROR: zkit id registry swe-design-flow/scripts/ids.py not found: run this script from the zkit plugin, not from a copied skill"
    )

from design_markdown import INLINE_CODE
from record_anchors import NAME_COLUMNS, add_record_anchors, content_lines, heading_records, record_rows
from backlinks import render_decisions, render_report
from migrate_project import migrate
from project_edits import ProjectEdits
from project_records import STAGES, parse_decisions

CODE = re.compile(INLINE_CODE)
ROW_IDS = rx(*[k for k in IDS if k not in {"D", "R", "P", "Q"}])  # ids defined as table rows


def rel(frm, to):
    return os.path.relpath(to, os.path.dirname(frm)).replace(os.sep, "/")


def repair(f, edits, project, legacy_root, reports):
    """Repair only recognised links from earlier zkit layouts."""
    legacy_roots = {project}
    if legacy_root:
        legacy_roots.add(legacy_root)
    retired_indexes = {base / name for base in legacy_roots for name in ("index.md", "decisions/index.md")}
    concept_p, req_p, dec_p = (project / name for name in ("concept.md", "requirements.md", "decisions.md"))
    t = edits.read(f)

    def fix(m):
        tgt, frag = m.group(2), m.group(3) or ""
        if re.match(r"^(?:[a-z][\w+.-]*:|//)", tgt, re.I):
            return m.group(0)
        target = (Path(f).parent / unquote(tgt)).resolve()
        if target.exists() and (not legacy_root or project in target.parents):
            return m.group(0)
        if target in retired_indexes:
            return ""
        if target.name == "index.md":
            return m.group(0)
        # Only names and locations used by a previous zkit layout can be redirected.
        b = target.name
        dm = re.fullmatch(r"D-(\d+)\.md", b)
        new = None
        if dm and (
            target.parent in {base / "decisions" for base in legacy_roots}
            or (f == dec_p and target.parent in legacy_roots)
        ):
            new = dec_p, "#D-" + dm[1]
        for key, names, path in (
            ("concept", ("concept.md", "01-concept.md"), concept_p),
            ("requirements", ("requirements.md", "02-requirements.md"), req_p),
            ("decisions", ("decisions.md",), dec_p),
        ):
            stage_folder = target.parent.parent in legacy_roots and re.fullmatch(
                r"(?:\d{2}-)?" + key, target.parent.name
            )
            if (target.parent in legacy_roots and b in names) or (
                stage_folder and (b in names or re.fullmatch(r"\d{2}-.+\.md", b))
            ):
                new = path, frag
        rm = re.fullmatch(r"(" + rx("R") + r")(?:-[^/]*)?\.md", b)
        if (
            new is None
            and rm
            and rm[1] in reports
            and target.parent in {base / "research" for base in legacy_roots}
        ):
            new = reports[rm[1]], frag
        if new is None or not os.path.exists(new[0]):
            return m.group(0)
        return "%s(%s%s)" % (m.group(1), rel(f, new[0]), new[1])

    lines = t.splitlines(keepends=True)
    for index, line in content_lines(lines):
        examples = [token.span() for token in CODE.finditer(line)]
        # Work backwards so dropping a retired link can consume one adjacent separator.
        for match in reversed(list(re.finditer(r"(\[[^\]]*\])\(([^)#\s]+\.md)(#[^)\s]*)?\)", line))):
            if any(start <= match.start() < end for start, end in examples):
                continue
            replacement = fix(match)
            if replacement == match[0]:
                continue
            start, end = match.span()
            if not replacement:
                before = re.search(r"[ \t]*·[ \t]*$", line[:start])
                after = re.match(r"[ \t]*·[ \t]*", line[end:])
                if before:
                    start = before.start()
                elif after:
                    end += after.end()
            line = line[:start] + replacement + line[end:]
        lines[index] = line
    u = "".join(lines)
    if u != t:
        edits.stage(f, u)


MENTION = re.compile(
    r"(?P<skip>`+[^`]*`+|!?\[[^\]]*\](?:\([^)]*\)|\[[^\]]*\])|<[^>]*>|(?:https?://|\S*/)[^\s|]+)"
    r"|\[(?P<report>R-\d+)\](?!\()|(?<![\w\[/(#-])(?P<decision>D-\d+)(?![\w\]-])"
    r"|(?<![\[\w])(?P<concept>(?:concept|концепт)\s*§\s*\d+(?:[,\s]*§\s*\d+)*)"
    r"|(?<![\w/#-])(?P<constraint>DC-\d+)(?![\w-])",
    re.I,
)


def link_mentions(path, text, decisions, reports, constraints, architecture, project):
    concept = project / "concept.md"
    card = path.parent != project

    def replace(match):
        if match["constraint"] in constraints:
            doc = "" if path == architecture else rel(path, architecture)
            return f'[{match[0]}]({doc}#{match[0]})'
        if card:
            return match[0]
        if match["decision"] in decisions:
            return f'[{match[0]}](decisions.md#{match[0]})'
        if match["report"] in reports:
            return f'{match[0]}({rel(path, reports[match["report"]])})'
        if match["concept"] and path != concept and concept.exists():
            return f'[{match[0]}](concept.md)'
        return match[0]

    lines = text.splitlines(keepends=True)
    for index, line in content_lines(lines, skip_model=True):
        if re.match(r"^\s*(?:#|>|\[[^\]]+\]:)", line):
            continue
        start = line.find("|", line.find("|") + 1) + 1 if line.lstrip().startswith("|") else 0
        lines[index] = line[:start] + MENTION.sub(replace, line[start:])
    return "".join(lines)


def labels(text):
    res, head = {}, ""
    for _, line in content_lines(text.splitlines(), skip_model=True):
        line = CODE.sub("", line)
        h = re.match(r"#+\s*(.*)", line)
        if h:
            head = h.group(1).strip()
            continue
        idm = re.match(r"\|\s*(%s)\s*\|" % ROW_IDS, line) or re.match(
            r"\s*(?:[-*]|\d+\.)\s*\*\*(" + rx("P", "Q") + r")\.", line
        )
        label = idm.group(1) if idm else re.sub(r"\s+", " ", head)[:60] or "—"
        for k in set(re.findall(r"\b(" + rx("D") + r")\b", line)) | set(
            "R-" + x for x in re.findall(r"\bR-(\d+)\b", line)
        ):
            res.setdefault(k, []).append(label)
    return res


def refresh_backlinks(project, edits, documents, reports, decisions):
    mentions = {}
    for path in documents:
        for key, names in labels(edits.read(path)).items():
            mentions.setdefault(key, {})[path] = list(dict.fromkeys(names))

    def refs(key, own):
        return [
            f"[{path.name}]({rel(own, path)}): {', '.join(names)}"
            for path, names in mentions.get(key, {}).items()
        ]

    log = project / "decisions.md"
    if log.exists():
        edits.stage(log, render_decisions(edits.read(log), decisions, lambda key: refs(key, log)))
    for key, path in reports.items():
        edits.stage(path, render_report(edits.read(path), refs(key, path), path.name))


def link_project(project, *, check=False, anchors_only=False, fix_ids=False, legacy_root=None):
    edits = ProjectEdits(project)
    paths = {name: project / (name + ".md") for name in (*STAGES, "domain")}
    if not paths["architecture"].exists() and (project / "high-level-design.md").exists():
        paths["architecture"] = project / "high-level-design.md"
    documents = [p for p in paths.values() if p.is_file()]
    designs = [
        paths[name]
        for name in ("architecture", "contracts", "data", "mechanics", "resource-math", "domain")
        if paths[name].is_file()
    ]
    if anchors_only:
        for path in designs:
            edits.stage(path, add_record_anchors(path, edits.read(path)))
        edits.publish(check)
        print(f"anchors: {len(edits.changes)} design document(s) {'planned' if check else 'updated'}")
        return 0

    reports = {}
    for path in sorted((project / "research").glob("R-*.md")):
        if not path.is_file():
            continue
        match = re.fullmatch(r"(R-\d+)-.+\.md", path.name)
        if not match or match[1] in reports:
            raise ValueError(f"{path.name}: malformed or duplicate report ID")
        reports[match[1]] = path

    log = project / "decisions.md"
    docs_all = documents + sorted((project / "roadmap").rglob("*.md")) + list(reports.values())
    if log.is_file():
        docs_all.append(log)
    to_repair = list(docs_all)
    for folder in ("appendix", "contracts"):
        to_repair.extend(sorted((project / folder).rglob("*.md")))
    for path in to_repair:
        if path.is_file() and not path.is_symlink():
            repair(path, edits, project, legacy_root, reports)
    if fix_ids:
        fix_conflicts(paths["requirements"], docs_all, edits, check)

    decisions = parse_decisions(edits.read(log)) if log.exists() else {}
    arch = paths["architecture"]
    constraints = (
        {key for _, key, _ in record_rows(arch, edits.read(arch)) if key.startswith("DC-")}
        if arch.is_file()
        else set()
    )
    cards = [p for p in (project / "contracts").rglob("*.md") if p.is_file()] if constraints else []
    for path in documents + cards:
        text = link_mentions(path, edits.read(path), decisions, reports, constraints, arch, project)
        if path in designs:
            text = add_record_anchors(path, text)
        edits.stage(path, text)
    refresh_backlinks(project, edits, documents, reports, decisions)
    if verify_ids(project, edits.read, paths, documents, designs, docs_all, decisions, reports):
        print("No changes written.")
        return 1
    edits.publish(check)
    print(
        f"{'checked' if check else 'linked'}: {project.name} — {len(documents)} stage documents, "
        f"{len(decisions)} decisions, {len(reports)} reports"
    )
    return 0


def fix_conflicts(requirements, documents, edits, check):
    if not requirements.is_file():
        return
    text = edits.read(requirements)
    if re.search(r"\*\*К-\d+", text) and not re.search(r"\*\*Q-\d+", text):
        for path in documents:
            lines = edits.read(path).splitlines(keepends=True)
            for i, line in content_lines(lines):
                lines[i] = re.sub(r"(?<![\w-])К-(\d+)\b", r"Q-\1", line)
            if "".join(lines) != edits.read(path):
                edits.stage(path, "".join(lines))
                print("would fix:" if check else "fixed:", "К-n -> Q-n in", path.relative_to(edits.root))


def verify_ids(d, rd, paths, stage_docs, design_paths, docs_all, decisions, rfiles):
    owner_p = {name + ".md": path for name, path in paths.items()}
    domain_p, req_p, rmp_p = paths["domain"], paths["requirements"], paths["roadmap"]

    def nofence(text):
        return "\n".join(line for _, line in content_lines(text.splitlines()))

    texts = {f: nofence(rd(f)) for f in docs_all}
    BULLET = r"^\s*(?:[-*]|\d+\.)\s*\*\*(%s)-(\d+)(?:\.| \()"
    LOCAL = r"^(?:\s*(?:[-*]|\d+\.)\s*\*\*|#{1,6}\s*|\|\s*)(%s)-(\d+)\b"  # where a document defines an item: list label, heading, first table cell
    design_ids = {}
    for path in design_paths:
        source = rd(path)
        design_ids[path] = {rid for _, rid, _ in record_rows(path, source)}
        design_ids[path].update(rid for _, rid, _ in heading_records(path, source))

    def owner_defs(pre, path):
        t = texts[path]
        if pre in ("P", "Q"):
            by_label = {"%s-%s" % m for m in re.findall(BULLET % pre, t, re.M)}
            return by_label | set(re.findall(r"^\|\s*(%s-\d+)\s*\|" % pre, t, re.M))
        if path == domain_p:
            return {rid for rid in design_ids[path] if rid.partition("-")[0] == pre}
        if pre in NAME_COLUMNS:
            found = {rid for rid in design_ids[path] if rid.partition("-")[0] == pre}
        else:
            found = set(re.findall(r"^#{1,6}\s*(%s-\d+)\b" % pre, t, re.M))
            found.update(re.findall(r"^\|\s*(%s-\d+)\s*\|" % pre, t, re.M))
        if pre == "DC":
            return found  # Architecture owns these rows. A model can only consume them.
        stem = os.path.splitext(os.path.basename(path))[
            0
        ]  # models: resource-math/model.py, resilience/model.py, or a legacy *model*.py in the root
        for py in list((d / stem).rglob("*.py")) + list(d.glob("*model*.py")):
            found |= set(re.findall(r"""["'](%s-\d+)["']\s*:""" % pre, rd(py)))
        return found

    defined = {"D": set(decisions), "R": set(rfiles)}
    for pre, (own, _) in IDS.items():
        if own in owner_p and os.path.exists(owner_p[own]):
            defined[pre] = owner_defs(pre, owner_p[own])
    validations = defined.get("P", set())
    cited = {}
    for f, t in texts.items():
        for pre, n in re.findall(r"(?<![\w-])(%s)-(\d+)\b" % "|".join(sorted(IDS, key=len, reverse=True)), t):
            cited.setdefault("%s-%s" % (pre, n), set()).add(os.path.relpath(f, d))
    # A boundary spec or executable model can be the only consumer of a constraint.
    # These files cite design IDs; definitions are exclusively in architecture.md.
    for folder, suffixes in (
        ("contracts", {".md", ".yaml", ".yml", ".json"}),
        ("mechanics", {".py"}),
        ("resource-math", {".py"}),
    ):
        for item in Path(d, folder).rglob("*"):
            if item.suffix.lower() not in suffixes or item.is_symlink() or not item.is_file():
                continue
            if item.suffix == ".py":
                # Bound lookups use literal string keys. Template comments and
                # explanatory prose are examples and must not create dependencies.
                try:
                    tree = ast.parse(item.read_bytes(), filename=str(item))
                except (SyntaxError, ValueError):
                    continue  # The owning stage diagnoses an invalid model.
                references = {
                    node.value
                    for node in ast.walk(tree)
                    if isinstance(node, ast.Constant)
                    and isinstance(node.value, str)
                    and re.fullmatch(r"DC-\d+", node.value)
                }
            else:
                source = rd(item)
                if item.suffix.lower() == ".md":
                    source = nofence(source)
                elif item.suffix.lower() in {".yaml", ".yml"}:
                    source = "\n".join(
                        line for line in source.splitlines() if not line.lstrip().startswith("#")
                    )
                references = set(re.findall(r"(?<![\w-])DC-\d+(?![\w-])", source))
            for rid in references:
                cited.setdefault(rid, set()).add(os.path.relpath(item, d))
    # local numbering: a document other than the owner defines its own items with an id-like prefix -> one finding per document and prefix
    local = {}
    for f in stage_docs:
        for line in texts[f].splitlines():
            m = re.match(LOCAL % r"[A-ZА-ЯЁ]{1,3}", line)
            if not m:
                continue
            x, i = m.group(1), "%s-%s" % m.groups()
            if x in IDS and (owner_p.get(IDS[x][0]) == f or i in defined.get(x, ())):
                continue  # the owner itself, or a citation of a real id
            local.setdefault((f, x), []).append(i)
    errs, warns = [], []
    for (f, x), xs in sorted(local.items()):
        rf, xs = os.path.relpath(f, d), ", ".join(dict.fromkeys(xs))
        if x in IDS:
            errs.append(
                "%s numbers its own items %s with the prefix of the registry's %s (owner %s): number them plainly (1., 2.) or cite the owner's ids"
                % (rf, xs, IDS[x][1], IDS[x][0])
            )
        elif re.search(r"(?m)^\s*(?:[-*]|\d+\.)\s*\*\*%s-\d" % x, texts[f]):
            errs.append(
                "%s labels list items %s with a prefix that is not in the registry: number them plainly (1., 2.)%s"
                % (rf, xs, "; --fix-ids renames К-n to Q-n" if x == "К" and f == req_p else "")
            )
        else:
            warns.append("%s: prefix %s- (%s) is not in the id registry (swe-design-flow/scripts/ids.py)" % (rf, x, xs))
    flagged = {i for xs in local.values() for i in xs}
    for i, fs in sorted(cited.items()):
        pre = i.split("-")[0]
        if i in flagged:
            continue
        if pre not in defined:
            warns.append("%s cited, but its owner %s does not exist yet" % (i, IDS[pre][0]))
        elif i not in defined[pre]:
            errs.append(
                "%s (%s) is cited in %s but not defined in %s"
                % (i, IDS[pre][1], ", ".join(sorted(fs)), IDS[pre][0])
            )
    if os.path.exists(rmp_p):
        plan = "\n".join(t for f, t in texts.items() if f == rmp_p or d / "roadmap" in f.parents)
        warns += [
            "precondition %s is planned by no task or epic in roadmap (fine only if already done)" % v
            for v in sorted(validations)
            if not re.search(r"\b%s\b" % v, plan)
        ]
    for w in dict.fromkeys(warns):
        print("WARN", w)
    for e in errs:
        print("ERROR", e)
    print("ids: %d cited, %d errors" % (len(cited), len(errs)))
    return bool(errs)


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("project_dir", type=Path)
    parser.add_argument(
        "--check", action="store_true", help="validate and show planned updates without publishing"
    )
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--anchors-only", action="store_true")
    actions.add_argument("--fix-ids", action="store_true")
    actions.add_argument("--migrate", action="store_true")
    parser.add_argument("--project")
    args = parser.parse_args()
    if args.project and not args.migrate:
        parser.error("--project requires --migrate")
    try:
        project = args.project_dir.resolve(strict=True)
        if args.migrate:
            return migrate(project, args.project or "mvp", link_project, args.check)
        return link_project(project, check=args.check, anchors_only=args.anchors_only, fix_ids=args.fix_ids)
    except (OSError, ValueError) as exc:
        print("ERROR", exc)
        return 1


if __name__ == "__main__":
    sys.exit(main())
