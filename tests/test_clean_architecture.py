"""Verify the shipped references and execute their examples without a local book."""

from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest


SKILL = Path(__file__).resolve().parents[1] / "skills/clean-architecture"
# Printed chapter starts and the first page after chapter 12, Hombergs revision 1.2.
PAGE_STARTS = (4, 11, 19, 26, 39, 46, 58, 70, 77, 85, 93, 100, 102)


class CleanArchitectureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        entry = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        paths = re.findall(r"\]\((references/[^)#]+\.md)(?:#[^)]*)?\)", entry)
        cls.guides = {path: (SKILL / path).read_text(encoding="utf-8") for path in paths}

    def test_linked_sources_cover_all_chapters(self):
        cited = set()
        for path, guide in self.guides.items():
            spans = re.findall(r"ch\. (\d+) \(pp\. (\d+)[–-](\d+)\)", guide)
            self.assertTrue(spans, path)
            for chapter, first, last in spans:
                n = int(chapter)
                self.assertIn(n, range(1, len(PAGE_STARTS)), path)
                self.assertLessEqual(PAGE_STARTS[n - 1], int(first), path)
                self.assertLessEqual(int(first), int(last), path)
                self.assertLess(int(last), PAGE_STARTS[n], path)
                cited.update(range(int(first), int(last) + 1))
        self.assertEqual(cited, set(range(PAGE_STARTS[0], PAGE_STARTS[-1])))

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
