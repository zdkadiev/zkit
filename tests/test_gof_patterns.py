"""Check the distributed catalog, prepare real inputs and run the published code."""

import json
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import tempfile
import unittest

from prepare_eval import ROOT, prepare


SKILL = ROOT / "skills/gof-patterns"

# One-based PDF pages in the editions identified in SKILL.md. GoF covers
# applicability through consequences, Head First the worked comparison or
# appendix, Shvets the implementation advice and related patterns.
PAGES = {
    "abstract-factory": ("115–117", "189–194", "96–99"),
    "builder": ("126–128", "619–620", "113–117"),
    "factory-method": ("136–139", "167–168", "78–84"),
    "prototype": ("148–151", "631–632", "128–132"),
    "singleton": ("158–159", "208–212", "138–141"),
    "adapter": ("173–177", "272–275", "154–157"),
    "bridge": ("187–189", "617–618", "169–173"),
    "composite": ("198–200", "385–387", "183–187"),
    "decorator": ("212–214", "121–125", "201–205"),
    "facade": ("223–225", "291–295", "212–216"),
    "flyweight": ("235–238", "623–624", "227–230"),
    "proxy": ("248–251", "478–480", "239–243"),
    "chain-of-responsibility": ("266–268", "621–622", "261–266"),
    "command": ("278–281", "235–236", "281–286"),
    "interpreter": ("289–292", "625–626", None),
    "iterator": ("304–305", "363–364", "298–301"),
    "mediator": ("322–324", "627–628", "312–316"),
    "memento": ("332–334", "629–630", "328–332"),
    "observer": ("341–344", "86–88", "343–347"),
    "state": ("353–356", "429–431", "360–363"),
    "strategy": ("364–367", "57–61", "372–376"),
    "template-method": ("375–377", "318–321", "386–389"),
    "visitor": ("382–386", "633–634", "402–405"),
}

COMPARISONS = {
    "choosing-creation": {"factory-method", "abstract-factory"},
    "choosing-structure": {"adapter", "facade", "decorator", "proxy"},
    "choosing-behavior": {"strategy", "state"},
}


def links(path):
    body = path.read_text(encoding="utf-8")
    return {(path.parent / name).resolve() for name in re.findall(r"\]\(([^)#]+\.md)(?:#[^)]*)?\)", body)}


class GofPatternsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = json.loads((SKILL / "evals/evals.json").read_text(encoding="utf-8"))["evals"]
        cls.guides = {
            path.stem: path.read_text(encoding="utf-8")
            for path in (SKILL / "references").glob("*.md")
        }

    def test_selective_loading_and_integrations(self):
        entry = SKILL / "SKILL.md"
        references = set((SKILL / "references").glob("*.md"))
        self.assertEqual({p for p in links(entry) if SKILL in p.parents}, references)
        self.assertFalse((PAGES.keys() | COMPARISONS.keys()) - self.guides.keys())
        for name, patterns in COMPARISONS.items():
            targets = links(SKILL / "references" / f"{name}.md")
            for pattern in patterns:
                self.assertIn(SKILL / "references" / f"{pattern}.md", targets, name)
        for guide in references:
            for target in links(guide):
                self.assertIn(SKILL.parent, target.parents, (guide, target))
                self.assertTrue(target.is_file(), (guide, target))
        callers = ["swe-design-flow", "architecture", "mechanics", "research", "clean-architecture"]
        if (SKILL.parent / "clean-code/SKILL.md").is_file():
            callers.append("clean-code")
        for caller in callers:
            self.assertIn(entry, links(SKILL.parent / caller / "SKILL.md"), caller)

    def test_pattern_locators(self):
        for name, pages in PAGES.items():
            with self.subTest(pattern=name):
                citations = re.findall(r"(GoF|Head First|Shvets) pp\. (\d+–\d+)", self.guides[name])
                expected = [(book, span) for book, span in zip(("GoF", "Head First", "Shvets"), pages) if span]
                self.assertCountEqual(citations, expected)

    def test_bilingual_cases(self):
        modes = ("research", "design", "development", "refactoring", "review")
        self.assertEqual(
            {(case["mode"], case["language"]) for case in self.cases},
            {(mode, lang) for mode in modes for lang in ("en", "ru")},
        )

    def test_sensor_review_includes_the_live_counterexample(self):
        model = "sensor/mechanics/model_sample.py"
        reviews = [case for case in self.cases if case["mode"] == "review"]
        sensor = next(case for case in reviews if f"tests/fixtures/{model}" in case["files"])
        with tempfile.TemporaryDirectory() as work:
            target = Path(work) / "workspace"
            prepare(sensor, target)
            project = target / "docs/zkit"
            for name in ("sensor/data.md", "sensor/mechanics.md", "sensor/contracts/sample.md", "sensor/architecture.md"):
                self.assertEqual((project / name).read_bytes(), (ROOT / "tests/fixtures" / name).read_bytes())
            run = runpy.run_path(str(project / model))["run"]
            self.assertEqual(run(), [])
            self.assertEqual(run(broken=True), ["retired", "reordered", "duplicate"])

    def examples(self, language):
        for name in PAGES:
            blocks = re.findall(rf"^```{language}\n(.*?)^```$", self.guides[name], re.M | re.S)
            self.assertEqual(len(blocks), 1, (name, language))
            yield name, blocks[0]

    def run_command(self, cwd, *args):
        result = subprocess.run(args, cwd=cwd, text=True, capture_output=True, timeout=90)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result.stdout

    @unittest.skipUnless(shutil.which("go"), "Go toolchain unavailable")
    def test_go_examples(self):
        for name, code in self.examples("go"):
            with self.subTest(pattern=name), tempfile.TemporaryDirectory() as work:
                source = Path(work) / "example_test.go"
                source.write_text(code, encoding="utf-8")
                output = self.run_command(work, "go", "test", "-count=1", "-v", source.name)
                self.assertIn("--- PASS:", output)

    @unittest.skipUnless(shutil.which("rustc"), "Rust toolchain unavailable")
    def test_rust_examples(self):
        for name, code in self.examples("rust"):
            with self.subTest(pattern=name), tempfile.TemporaryDirectory() as work:
                source = Path(work) / "example.rs"
                source.write_text(code, encoding="utf-8")
                self.run_command(work, "rustc", "--edition=2021", "--test", "-Dwarnings", source.name)
                output = self.run_command(work, str(Path(work) / "example"))
                self.assertRegex(output, r"\b[1-9]\d* passed")
