"""Import an older zkit layout. Leave original files intact for review."""

from pathlib import Path
import re
import shutil
import tempfile

from project_records import parse_decisions


def legacy_decisions(root):
    folder = root / "decisions"
    sources = sorted(folder.glob("[0-9][0-9]-*.md"))
    if (root / "decisions.md").exists():
        sources.append(root / "decisions.md")
    sources.extend(sorted(folder.glob("D-*.md")))
    chunks = []
    for path in sources:
        if path.resolve() != path or not path.is_file():
            raise ValueError(f"expected regular decision source: {path}")
        source = path.read_bytes().decode("utf-8")
        if path.name.startswith("D-"):
            key = path.stem
            source, count = re.subn(
                r"^#\s+" + re.escape(key) + r"(?=\s*[:—–-])", f"### {key}", source, count=1
            )
            if not count:
                raise ValueError(f"expected '# {key}: title' in {path}")
            source = re.sub(r"\[(D-\d+)\]\(\1\.md\)", r"[\1](#\1)", source)
        if not parse_decisions(source):
            raise ValueError(f"no decision headings in {path}")
        chunks.append(source)
    result = "\n\n".join(chunks)
    parse_decisions(result)  # Reject duplicates across files.
    return result


def import_documents(root, target):
    for stem, number in (("concept", "01"), ("requirements", "02")):
        patterns = (f"{stem}/[0-9][0-9]-*.md", f"{number}-{stem}/{stem}.md", f"{number}-{stem}.md")
        files = [p for pattern in patterns for p in root.glob(pattern)]
        if len(files) > 1:
            raise ValueError(f"ambiguous {stem} sources: {files}")
        if files:
            if files[0].resolve() != files[0] or not files[0].is_file():
                raise ValueError(f"expected regular {stem} source: {files[0]}")
            shutil.copy2(files[0], target / f"{stem}.md")
    if decisions := legacy_decisions(root):
        (target / "decisions.md").write_bytes(decisions.encode("utf-8"))
    research = root / "research"
    if research.is_dir():
        if research.is_symlink() or any(p.is_symlink() for p in research.rglob("*")):
            raise ValueError("review symlinks in research before migration")
        shutil.copytree(research, target / "research")
    if not any(target.iterdir()):
        raise ValueError(f"no legacy zkit documents in {root}")


def migrate(root, name, link, check):
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
        raise ValueError("--project must be a short kebab-case name")
    destination = root / name
    if destination.exists() or destination.is_symlink():
        raise ValueError(f"migration destination already exists: {destination}")
    with tempfile.TemporaryDirectory(prefix=".zkit-migrate-", dir=root) as temp:
        project = Path(temp)
        import_documents(root, project)
        if link(project, legacy_root=root, check=check):
            return 1
        if check:
            print("would import into", destination)
        else:
            if destination.exists() or destination.is_symlink():
                raise ValueError(f"migration destination already exists: {destination}")
            project.rename(destination)
            print("imported into", destination, "(sources retained)")
    return 0
