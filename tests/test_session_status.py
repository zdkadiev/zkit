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
        layout = HOOK.parents[1] / "skills/flow/scripts/layout.py"
        subprocess.run([sys.executable, "-B", str(layout), str(project)],
                       check=True, text=True, capture_output=True)

    def test_optional_discussion_does_not_change_the_stage_order(self):
        for name in ("concept", "requirements", "resource-math"):
            self.stage("sample", name, "> **Status:** agreed\n")
        self.stage("sample", "decisions", "### D-1: ux: not applicable - headless\n")
        line, = self.status()
        self.assertIn("4/10", line)
        self.assertIn("contracts", line)
