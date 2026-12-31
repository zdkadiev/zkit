"""Check the distributed Clean Code guides without a local copy of the book."""

import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest


SKILL = Path(__file__).resolve().parents[1] / "skills/clean-code"

# First printing, ISBN 978-0-13-235088-4. Exclude blank leaves between chapters.
SOURCES = {
    "principles": {"1": (1, 15), "12": (171, 176)},
    "naming": {"2": (17, 30)},
    "functions": {"3": (31, 52)},
    "readability": {"4": (53, 74), "5": (75, 92)},
    "data-and-objects": {"6": (93, 101)},
    "errors": {"7": (103, 112)},
    "boundaries": {"8": (113, 120)},
    "testing": {"9": (121, 133)},
    "design": {"10": (135, 151), "11": (153, 170)},
    "concurrency": {"13": (177, 191), "A": (317, 347)},
    "refactoring": {"14": (193, 250), "15": (251, 265), "16": (267, 284), "B": (349, 407)},
    "heuristics": {"17": (285, 315), "C": (409, 410)},
}

# In identifier order within each family, from the headings in chapter 17.
# Appendix C contains inaccurate locators.
HEADING_PAGES = {
    "C": (286, 286, 286, 287, 287),
    "E": (287, 287),
    "F": (288, 288, 288, 288),
    "G": (
        288, 288, 289, 289, 289, 290, 291, 291, 292, 292, 292, 293,
        293, 293, 294, 295, 295, 296, 296, 297, 297, 298, 299, 299,
        300, 301, 301, 301, 302, 302, 302, 303, 304, 304, 306, 306,
    ),
    "J": (307, 307, 308),
    "N": (309, 311, 311, 312, 312, 312, 313),
    "T": (313, 313, 313, 313, 314, 314, 314, 314, 314),
}


class CleanCodeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.guides = {
            path.stem: path.read_text(encoding="utf-8")
            for path in (SKILL / "references").glob("*.md")
        }

    def test_linked_guides_cover_the_edition(self):
        entry = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        links = re.findall(r"\]\(references/([\w-]+)\.md(?:#[^)]*)?\)", entry)
        self.assertEqual(set(links), set(self.guides))
        self.assertEqual(set(self.guides), set(SOURCES))
        for name, guide in self.guides.items():
            spans = re.findall(r"(?:ch\. |appendix )(\d+|[ABC]) \(pp\. (\d+)[–-](\d+)\)", guide)
            self.assertEqual(len(spans), len(SOURCES[name]), name)
            self.assertEqual({key: (int(a), int(b)) for key, a, b in spans}, SOURCES[name], name)

    def test_guides_and_callers_resolve_inside_the_plugin(self):
        for name, guide in self.guides.items():
            for link in re.findall(r"\]\(([^)#]+\.md)(?:#[^)]*)?\)", guide):
                if "://" in link:
                    continue
                target = (SKILL / "references" / link).resolve()
                self.assertIn(SKILL.parent, target.parents, (name, link))
                self.assertTrue(target.is_file(), (name, link))
        for caller in ("swe-design-flow", "research", "contracts", "architecture", "mechanics"):
            directory = SKILL.parent / caller
            content = (directory / "SKILL.md").read_text(encoding="utf-8")
            links = re.findall(r"\]\(([^)#]+/SKILL\.md)(?:#[^)]*)?\)", content)
            self.assertIn(SKILL / "SKILL.md", {(directory / path).resolve() for path in links}, caller)

    def test_each_heuristic_has_its_actual_heading_page(self):
        expected = {
            f"{family}{i}": page
            for family, pages in HEADING_PAGES.items()
            for i, page in enumerate(pages, 1)
        }
        rows = re.findall(r"^\| ([A-Z]\d+) \| (\d+) \|", self.guides["heuristics"], re.M)
        self.assertEqual(len(rows), len(expected))
        self.assertEqual({key: int(page) for key, page in rows}, expected)

    def test_bilingual_cases_exercise_each_mode(self):
        cases = json.loads((SKILL / "evals/evals.json").read_text(encoding="utf-8"))["evals"]
        modes = ("research", "design", "development", "refactoring", "review")
        self.assertEqual(
            {(case["mode"], case["language"]) for case in cases},
            {(mode, language) for mode in modes for language in ("en", "ru")},
        )

    def examples(self, language):
        self.assertTrue(self.guides, "missing references")
        for name, guide in sorted(self.guides.items()):
            blocks = re.findall(rf"^```{language}\n(.*?)^```$", guide, re.M | re.S)
            self.assertTrue(blocks, f"{name} has no runnable {language} example")
            for index, code in enumerate(blocks, 1):
                yield f"{name} #{index}", code

    def run_command(self, work, *args):
        result = subprocess.run(args, cwd=work, text=True, capture_output=True, timeout=90)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result.stdout

    @unittest.skipUnless(shutil.which("go"), "Go toolchain unavailable")
    def test_go_examples(self):
        for label, code in self.examples("go"):
            with self.subTest(example=label), tempfile.TemporaryDirectory() as work:
                source = Path(work) / "example_test.go"
                source.write_text(code, encoding="utf-8")
                result = self.run_command(work, "go", "test", "-count=1", "-v", source.name)
                self.assertIn("--- PASS:", result)

    @unittest.skipUnless(shutil.which("rustc"), "Rust toolchain unavailable")
    def test_rust_examples(self):
        for label, code in self.examples("rust"):
            with self.subTest(example=label), tempfile.TemporaryDirectory() as work:
                source = Path(work) / "example.rs"
                source.write_text(code, encoding="utf-8")
                self.run_command(work, "rustc", "--edition=2021", "--test", "-Dwarnings", source.name)
                result = self.run_command(work, str(Path(work) / "example"))
                self.assertRegex(result, r"\b[1-9]\d* passed")
