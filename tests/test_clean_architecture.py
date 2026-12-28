"""Verify the shipped references and execute their examples without local PDFs."""

from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest


SKILL = Path(__file__).resolve().parents[1] / "skills/clean-architecture"
# Inclusive chapter extents. Hombergs 1.2 uses print pagination. Martin's
# Russian edition (Piter, 2018) uses PDF positions and has separate part openers.
HOMBERGS = (
    (4, 10), (11, 18), (19, 25), (26, 38), (39, 45), (46, 57),
    (58, 69), (70, 76), (77, 84), (85, 92), (93, 99), (100, 101),
)
MARTIN = (
    (20, 30), (31, 37), (39, 42), (43, 51), (52, 67), (68, 77),
    (82, 89), (90, 96), (97, 102), (103, 106), (107, 112), (114, 122),
    (123, 131), (132, 158), (160, 173), (174, 186), (187, 204), (205, 212),
    (213, 218), (219, 225), (226, 230), (231, 240), (241, 246), (247, 251),
    (252, 261), (262, 268), (269, 278), (279, 283), (284, 307), (309, 316),
    (317, 322), (323, 327), (328, 334), (335, 360),
)


class CleanArchitectureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        entry = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        paths = re.findall(r"\]\((references/[^)#]+\.md)(?:#[^)]*)?\)", entry)
        cls.guides = {path: (SKILL / path).read_text(encoding="utf-8") for path in paths}

    def test_guides_are_reachable(self):
        guides = {path.relative_to(SKILL).as_posix() for path in (SKILL / "references").glob("*.md")}
        self.assertEqual(set(self.guides), guides)
        for path, guide in self.guides.items():
            for link in re.findall(r"\]\(([^)#]+\.md)(?:#[^)]*)?\)", guide):
                if "://" not in link:
                    target = ((SKILL / path).parent / link).resolve()
                    self.assertIn(SKILL.parent, target.parents)
                    self.assertTrue(target.is_file(), (path, link))

    def test_linked_sources_cover_all_chapters(self):
        cited = {"Hombergs": set(), "Martin": set()}
        for path, guide in self.guides.items():
            sources = re.findall(r"^(Hombergs|Martin), (.+)$", guide, re.M)
            self.assertTrue(sources, path)
            for author, line in sources:
                book = HOMBERGS if author == "Hombergs" else MARTIN
                spans = re.findall(r"\bch\. (\d+) \((PDF )?pp\. (\d+)[–-](\d+)\)", line)
                self.assertEqual(len(spans), len(re.findall(r"\bch\. \d+", line)), path)
                self.assertTrue(spans, path)
                for chapter, pdf, first, last in spans:
                    with self.subTest(path=path, author=author, chapter=chapter):
                        self.assertEqual(bool(pdf), author == "Martin")
                        n = int(chapter)
                        self.assertIn(n, range(1, len(book) + 1))
                        start, end = book[n - 1]
                        self.assertTrue(start <= int(first) <= int(last) <= end, line)
                        cited[author].update(range(int(first), int(last) + 1))
        self.assertEqual(cited["Hombergs"], set(range(4, 102)))
        for n, (start, end) in enumerate(MARTIN, 1):
            self.assertFalse(cited["Martin"].isdisjoint(range(start, end + 1)), f"Martin ch. {n}")

    def examples(self, language):
        blocks = []
        for path, guide in self.guides.items():
            for code in re.findall(rf"^```{language}\n(.*?)^```$", guide, re.M | re.S):
                blocks.append((path, code))
        self.assertTrue(blocks, f"no linked {language} examples")
        return blocks

    def run_command(self, cwd, *args):
        result = subprocess.run(args, cwd=cwd, text=True, capture_output=True, timeout=90)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result.stdout

    @unittest.skipUnless(shutil.which("go"), "Go toolchain unavailable")
    def test_go_examples(self):
        for path, code in self.examples("go"):
            with self.subTest(path=path), tempfile.TemporaryDirectory() as work:
                source = Path(work) / "example_test.go"
                source.write_text(code, encoding="utf-8")
                output = self.run_command(work, "go", "test", "-count=1", "-v", source.name)
                self.assertIn("--- PASS:", output)

    @unittest.skipUnless(shutil.which("rustc"), "Rust toolchain unavailable")
    def test_rust_examples(self):
        for path, code in self.examples("rust"):
            with self.subTest(path=path), tempfile.TemporaryDirectory() as work:
                source = Path(work) / "example.rs"
                source.write_text(code, encoding="utf-8")
                self.run_command(work, "rustc", "--edition=2021", "--test", "-Dwarnings", source.name)
                output = self.run_command(work, str(Path(work) / "example"))
                self.assertRegex(output, r"\b[1-9]\d* passed")
