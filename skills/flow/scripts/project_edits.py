"""Stage link edits in memory and publish only a validated project."""

import os
from pathlib import Path
import shutil
import stat
import tempfile


class ProjectEdits:
    def __init__(self, directory):
        self.root = Path(directory).absolute()
        self.resolved_root = self.root.resolve(strict=True)
        if not self.root.is_dir():
            raise ValueError(f"{directory} is not a project directory")
        leftover = next(self.root.glob(".zkit-links-*"), None)
        if leftover:
            raise ValueError(f"review unfinished link update first: {leftover}")
        self.original = {}
        self.changes = {}

    def _path(self, filename):
        path = Path(filename).absolute()
        relative = path.relative_to(self.root)
        if ".." in relative.parts or path.resolve() != self.resolved_root / relative or not path.is_file():
            raise ValueError(f"expected a regular project file, without symlinks: {path}")
        return path

    def read(self, filename):
        path = Path(filename).absolute()
        if path not in self.original:
            self.original[path] = self._path(path).read_bytes().decode("utf-8")
        return self.changes.get(path, self.original[path])

    def stage(self, filename, text):
        path = Path(filename).absolute()
        self.read(path)
        if text == self.original[path]:
            self.changes.pop(path, None)
        else:
            self.changes[path] = text

    def publish(self, check=False):
        if check:
            for path in sorted(self.changes):
                print("would update:", path.relative_to(self.root))
            return
        if not self.changes:
            return

        # A retained backup directory also makes an interrupted run discoverable.
        backup = Path(tempfile.mkdtemp(prefix=".zkit-links-", dir=self.root))
        written = []
        keep = False
        try:
            for path, text in self.changes.items():
                relative = path.relative_to(self.root)
                old, new = backup / "original" / relative, backup / "pending" / relative
                old.parent.mkdir(parents=True, exist_ok=True)
                new.parent.mkdir(parents=True, exist_ok=True)
                mode = stat.S_IMODE(path.stat().st_mode)
                old.write_bytes(self.original[path].encode("utf-8"))
                new.write_bytes(text.encode("utf-8"))
                old.chmod(mode)
                new.chmod(mode)
            for path in self.changes:
                if self._path(path).read_bytes() != self.original[path].encode("utf-8"):
                    raise ValueError(f"file changed during link update: {path}")
                os.replace(backup / "pending" / path.relative_to(self.root), path)
                written.append(path)
        except BaseException:
            try:
                for path in reversed(written):
                    if self._path(path).read_bytes() != self.changes[path].encode("utf-8"):
                        raise ValueError(f"concurrent edit during rollback: {path}")
                    os.replace(backup / "original" / path.relative_to(self.root), path)
            except BaseException as exc:
                keep = True
                raise OSError(f"rollback failed, recover originals from {backup}: {exc}") from exc
            raise
        finally:
            if not keep:
                shutil.rmtree(backup)


def update_block(directory, filename, expected, begin, end, block):
    """Replace one unambiguous generated block, retaining all other bytes."""
    edits = ProjectEdits(directory)
    path = edits.root / filename
    original = edits.read(path)
    if original.replace("\r\n", "\n") != expected:
        raise ValueError(f"{filename} changed during calculation")
    if original.count(begin) != 1 or original.count(end) != 1 or original.index(begin) > original.index(end):
        raise ValueError(f"expected exactly one {begin} ... {end} block in {filename}")
    left, right = original.index(begin) + len(begin), original.index(end)
    nl = "\r\n" if "\r\n" in original else "\n"
    result = original[:left] + nl + block.replace("\n", nl) + nl + original[right:]
    edits.stage(path, result)
    edits.publish()
    return result.replace("\r\n", "\n")
