"""Session start should distinguish the next document from a concept verdict."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


HOOK = Path(__file__).resolve().parents[1] / "scripts" / "session_status.py"


class SessionStatusTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def stage(self, project, name, text):
        directory = self.root / "docs" / "zkit" / project
        directory.mkdir(parents=True, exist_ok=True)
        (directory / (name + ".md")).write_text(text, encoding="utf-8")

    def status(self):
        def snapshot():
            return {p: p.read_bytes() if p.is_file() else None for p in self.root.rglob("*")}
        before = snapshot()
        result = subprocess.run([sys.executable, "-B", str(HOOK)], cwd=self.root,
                                check=True, text=True, capture_output=True)
        self.assertEqual(snapshot(), before)
        return result.stdout.strip().splitlines()

    def test_no_project_no_prompt(self):
        self.assertEqual(self.status(), [])

    def test_validation_advice_is_local_to_agreed_verdict(self):
        self.stage("pilot", "concept", "# Pilot\n\n> **Status:** agreed · **Date:** 2026-03-01 · "
                   "**Verdict:** Validate first — check compatibility.\n")
        self.stage("pilot", "requirements", "> **Status:** draft\n")
        self.stage("other", "concept", "> **Status:** agreed · **Verdict:** Build\n\n"
                   "## Alternatives\nValidate first was rejected.\n")
        self.stage("draft", "concept", "> **Status:** draft · **Verdict:** Validate first\n")
        lines = self.status()
        self.assertEqual(len(lines), 3)
        pilot, = [line for line in lines if "'pilot'" in line]
        self.assertIn("1/10", pilot)
        self.assertIn("requirements", pilot)
        self.assertIn("Validate first", pilot)
        self.assertIn("/zkit:think", pilot)
        for line in lines:
            if line != pilot:
                self.assertNotIn("Validate first", line)
                self.assertNotIn("/zkit:think", line)

    def test_optional_checks_preserve_next_document_and_project_layout(self):
        self.stage("sample", "concept", "> **Status:** agreed\n")
        project = self.root / "docs/zkit/sample"
        before = self.status()
        for helper in ("experiment", "evolution", "simulation"):
            folder = project / "checks" / helper / "trial"
            folder.mkdir(parents=True)
            (folder / "report.md").write_text("> **Status:** agreed\n", encoding="utf-8")
        (project / "checks/simulation/trial/responses.jsonl").write_text("", encoding="utf-8")
        self.assertEqual(self.status(), before)
        layout = HOOK.parents[1] / "skills/swe-design-flow/scripts/layout.py"
        subprocess.run([sys.executable, "-B", str(layout), str(project)],
                       check=True, text=True, capture_output=True)

    def test_optional_discussion_does_not_change_the_stage_order(self):
        for name in ("concept", "requirements", "resource-math"):
            self.stage("sample", name, "> **Status:** agreed\n")
        self.stage("sample", "decisions", "### D-1: ux: not applicable - headless\n")
        line, = self.status()
        self.assertIn("4/10", line)
        self.assertIn("contracts", line)

    def test_out_of_order_documents_do_not_inflate_the_next_position(self):
        for name in ("concept", "requirements", "data", "mechanics"):
            self.stage("work", name, "> **Status:** agreed\n")
        self.stage("work", "resource-math", "> **Status:** draft\n")
        line, = self.status()
        self.assertIn("4/10 agreed", line)
        self.assertIn("next document: resource-math.", line)
        self.assertIn("Step 3/10", line)

    def test_stale_input_is_seen_even_when_every_document_says_agreed(self):
        for name in ("concept", "requirements", "resource-math", "ux", "contracts", "data",
                     "architecture", "mechanics", "resilience", "roadmap"):
            self.stage("work", name, "> **Status:** agreed · **Date:** 2026-03-03\n")
        self.assertIn("all steps agreed", self.status()[0])
        self.assertNotIn("11/10", self.status()[0])
        self.stage("work", "mechanics", "> **Статус:** согласовано · **Дата:** 2026-03-04 · "
                   "**Основа:** [data.md](data.md) (2026-03-02), architecture.md (2026-03-03)\n")
        line, = self.status()
        self.assertIn("next document: mechanics.", line)
        self.assertIn("Step 8/10", line)
        self.assertIn("data", line)
        self.assertIn("stale", line.lower())

    def test_session_start_does_not_read_or_expose_local_preferences(self):
        self.stage("work", "concept", "> **Status:** agreed\n")
        profile = self.root / "home/.config/zkit/profile.md"
        profile.parent.mkdir(parents=True)
        profile.write_text("Personal example visible only by explicit request.\n")
        # A new session starts with no authorisation, even if a local profile exists.
        probe = """
from pathlib import Path
import os, runpy, sys
os.environ['HOME'] = str(Path('home').resolve())
def check(event, args):
    if event == 'open' and str(args[0]).endswith('profile.md'):
        raise AssertionError('profile opened at startup')
sys.addaudithook(check)
runpy.run_path(sys.argv[1], run_name="__main__")
"""
        result = subprocess.run([sys.executable, "-B", "-c", probe, str(HOOK)],
                                cwd=self.root, text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("next document: requirements", result.stdout)
        self.assertNotIn("Personal example", result.stdout + result.stderr)
        self.assertEqual(profile.read_text(), "Personal example visible only by explicit request.\n")
