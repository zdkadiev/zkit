"""Paired examples for stage status, evidence, superseded decisions and waivers."""

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from test_roadmap_schedule import ROADMAP

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
REQUIREMENTS = """# Requirements

> **Status:** agreed · **Date:** 2026-03-01
> **Counts:** 1 FR · 0 NFR · 0 C — Must 1 / Should 0 / Could 0

| ID | Requirement | Priority | Acceptance criterion | Source | Basis |
|---|---|---|---|---|---|
| FR-1 | Deliver | Must | Observe delivery | [D-1](decisions.md#D-1) | known |

## 8. Interview log
| Question | Answer | Recommendation | Status (answered / assumed / open) |
|---|---|---|---|
| Deadline? | Open later | Review | answered |

## 9. Traceability
| Topic | Covered by |
|---|---|
| Delivery | FR-1 |
"""
CONTRACT = """# Boundaries
> **Status:** agreed · **Counts:** 1 X
> **Based on:** requirements.md (2026-03-01)

| ID | Boundary | Direction | Protocol | Spec | Verified | Serves |
|---|---|---|---|---|---|---|
| X-1 | Confirm | consumed | Acknowledgement | contracts/ack.md | {verified} | FR-1 |
"""
RESILIENCE = """# Continuity
> **Status:** agreed · **Counts:** 1 F · 1 T · 1 O · 0 DR · 1 RA · 1 RL
> **Based on:** requirements.md (2026-03-01), mechanics.md (2026-03-01)

| ID | Target | Failure or threat | Severity | Response | Detection | Serves |
|---|---|---|---|---|---|---|
| F-1 | B-1 | Delay | M | Pause | O-1 | FR-1 |
| T-1 | B-1 | Invalid input | M | Refuse | O-1 | FR-1 |

| ID | Signal | Where |
|---|---|---|
| O-1 | Pending | B-1 |

| ID | Assumption | Evidence | Source | Validation |
|---|---|---|---|---|
| RA-1 | Downtime | assumed | Hypothesis | Recovery drill |

| ID | Limit | Requirement | Accepted by |
|---|---|---|---|
| RL-1 | Downtime | FR-1 | D-1 |

<!-- model:begin -->
<!-- model:end -->
"""
RESILIENCE_MODEL = """ASSUMPTIONS = {"RA-1": {"best": 1, "expected": 3, "worst": 4}}
LIMITS = [{"id": "RL-1", "metric": "downtime", "op": "<=", "limit": 2, "req": "FR-1"}]
def compute(a):
    return {"downtime": a["RA-1"]}
"""


class StageEvidenceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.project = self.root / "docs/zkit/example"
        self.put("requirements.md", REQUIREMENTS)
        self.decision()

    def put(self, name, text):
        path = self.project / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def decision(self, title="Deliver", status="approved", body=""):
        return self.put(
            "decisions.md",
            f'<a id="D-1"></a>\n### D-1: {title}\n\n'
            f'> **Status:** {status} · **Date:** 2026-03-01\n\n{body}\n',
        )

    def check(self, stage, ok=True, update=False, python=sys.executable):
        script = SKILLS / stage / "scripts" / ("check_" + stage.replace("-", "_") + ".py")
        cmd = [python, "-B", script, self.project] + (["--update"] if update else [])
        result = subprocess.run(cmd, text=True, capture_output=True, timeout=15)
        self.assertEqual(result.returncode, 0 if ok else 1, result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        return result.stdout + result.stderr

    def hook(self):
        cmd = [sys.executable, "-B", ROOT / "scripts/session_status.py"]
        return subprocess.check_output(cmd, cwd=self.root, text=True)

    def test_decision_status_is_read_across_blank_lines_in_both_languages(self):
        self.check("requirements")
        for status in ("Статус:** заменено D-2", "Status:** superseded by D-2"):
            with self.subTest(status=status):
                self.put("decisions.md", '<a id="D-1"></a>\n### D-1 — Old\n\n> **' + status + "\n")
                self.assertIn("D-1, which is superseded", self.check("requirements", ok=False))

    def test_architecture_also_rejects_replaced_decisions(self):
        shutil.copytree(ROOT / "tests/fixtures/sensor", self.project, dirs_exist_ok=True)
        subprocess.run(
            [sys.executable, "-B", SKILLS / "requirements/scripts/link_docs.py", self.project],
            capture_output=True,
            check=True,
        )
        self.check("architecture")
        path = self.project / "decisions.md"
        path.write_text(
            path.read_text().replace("Static storage", "> **Статус:** заменено D-2\n\nStatic storage")
        )
        self.assertIn("D-1, which is superseded", self.check("architecture", ok=False))

    def test_open_question_is_identified_by_its_status_column(self):
        self.check("requirements")
        for heading in ("Interview log", "Журнал вопросов"):
            text = REQUIREMENTS.replace("Interview log", heading)
            with self.subTest(heading=heading):
                self.put("requirements.md", text.replace("| answered |", "| open |"))
                self.assertIn("1 open question", self.check("requirements", ok=False))
        moved = REQUIREMENTS.replace("Status:** agreed", "Статус:** согласовано")
        moved = moved.replace("Question | Answer", "Статус | Answer").replace(
            "Status (answered / assumed / open)", "Question"
        )
        self.put(
            "requirements.md",
            moved.replace("| Deadline?", "| открыто").replace("| answered |", "| Deadline? |"),
        )
        self.assertIn("1 open question", self.check("requirements", ok=False))

    def test_must_basis_is_not_confirmed_by_a_substring(self):
        for basis in (
            "assumed",
            "assumed, unconfirmed",
            "assumed, not confirmed",
            "допущение, не подтверждено",
            "assumed → P-99",
            "assumed → P-1",
        ):
            with self.subTest(basis=basis):
                self.put(
                    "requirements.md",
                    REQUIREMENTS.replace("| known |", f"| {basis} |") + "\n- **P-1 (withdrawn).** Old\n",
                )
                self.assertIn("FR-1", self.check("requirements", ok=False))
        for basis in ("confirmed by developer", "assumed → P-12", "assumed, confirmed"):
            self.put(
                "requirements.md",
                REQUIREMENTS.replace("| known |", f"| {basis} |") + "\n- **P-12.** Verify on two jobs\n",
            )
            self.check("requirements")

    def test_unverified_consumed_contract_blocks_agreement(self):
        self.put("contracts/ack.md", "# Layout\n## Timing and limits\n## Errors\n")
        for status in (
            "not verified",
            "unverified",
            "verified? no",
            "не проверено",
            "not verified R-1",
            "partially verified",
            "verification pending",
            "R-99",
        ):
            with self.subTest(status=status):
                self.put("contracts.md", CONTRACT.format(verified=status))
                self.assertIn("X-1", self.check("contracts", ok=False))
        self.put("research/R-1-study.md", "# R-1\n")
        for status in (
            "verified",
            "проверено",
            "verified: request receipt",
            "R-1",
            "[R-1](research/R-1-study.md)",
            "[reference](https://example.org/ack)",
        ):
            with self.subTest(status=status):
                self.put("contracts.md", CONTRACT.format(verified=status))
                self.check("contracts")

    def test_hook_reads_actual_status_and_current_skip_not_fenced_examples(self):
        self.put("concept.md", "> **Статус:** согласовано · **Вердикт:** Validate first\n")
        self.put("requirements.md", "> **Status:** согласовано\n")
        self.put("resource-math.md", "> **Status:** agreed\n")
        self.decision("ux: not applicable - headless", status="superseded by D-2")
        self.assertIn("3/10 agreed", self.hook())
        self.assertIn("next document: ux.", self.hook())
        self.assertIn("Validate first", self.hook())
        self.put("decisions.md", "```\n### D-1: ux: not applicable - sample\n```\n")
        self.assertIn("next document: ux.", self.hook())
        self.decision("ux: not applicable - headless", status="принято")
        self.assertIn("next document: contracts.", self.hook())

    def test_resource_limit_needs_an_active_scoped_decision(self):
        shutil.copytree(ROOT / "tests/fixtures/sensor", self.project, dirs_exist_ok=True)
        model = self.project / "resource-math/model.py"
        model.write_text(model.read_text().replace('"expected": 800', '"expected": 1600'))
        doc = self.project / "resource-math.md"
        doc.write_text(doc.read_text().replace("fits / fits | —", "fails / fits | D-1"))
        self.decision("Accept L-1 backlog exception")
        self.check("resource-math", update=True)
        for status, title in [
            ("superseded", "L-1"),
            ("proposed", "L-1"),
            ("approved", "Unrelated L-10"),
            ("approved", "Accept RL-1"),
        ]:
            with self.subTest(status=status, title=title):
                self.decision(title, status)
                self.assertIn("L-1", self.check("resource-math", ok=False))
        self.decision("Other", body="<!-- links -->\n**Связи:** L-1\n<!-- /links -->")
        self.assertIn("L-1", self.check("resource-math", ok=False))
        self.decision("Decision", body="The owner accepts the L-1 overrun for a field trial.")
        self.check("resource-math")
        (self.project / "decisions.md").unlink()
        self.assertIn("D-1", self.check("resource-math", ok=False))

    def test_resilience_checks_waiver_and_mechanics_drift(self):
        self.put("resilience.md", RESILIENCE)
        self.put("resilience/model.py", RESILIENCE_MODEL)
        self.decision("Accept RL-1")
        self.check("resilience", update=True)
        self.decision("Accept RL-1", "draft")
        self.assertIn("RL-1", self.check("resilience", ok=False))
        self.decision("Accept RL-1")
        self.put("mechanics.md", "> **Date:** 2026-03-02\n")
        self.assertIn("mechanics", self.check("resilience", ok=False))

    def test_mechanics_tracks_data_revisions(self):
        shutil.copytree(ROOT / "tests/fixtures/sensor", self.project, dirs_exist_ok=True)
        path = self.project / "mechanics.md"
        path.write_text(path.read_text().replace("data.md (2026-11-20)", "data.md (2026-02-01)"))
        self.check("mechanics")
        data = self.project / "data.md"
        data.write_text("> **Date:** 2026-02-02\n" + data.read_text())
        self.assertIn("data", self.check("mechanics", ok=False))

    def test_deadline_miss_remains_visible_after_approval(self):
        text = ROADMAP.format(w=1, wait=0).replace("# Roadmap", "# Roadmap\n> **Status:** agreed")
        text = text.replace("| expected | 10 | |", "| expected | 10 | 1 |")
        self.put("roadmap.md", text + "\n## Cuts\n\nAccepted delay: [D-1](decisions.md#D-1)\n")
        self.put("roadmap/epics/EP-1-check/epic.md", "## Goal\n## Boundaries\n")
        for n in range(1, 4):
            self.put(
                f"roadmap/epics/EP-1-check/tasks/TK-{n}-test.md",
                "## Goal\n## What must be done\n## Boundaries\n## Inputs\n## Acceptance\n",
            )
        self.decision("Accept deadline overrun for trial")
        self.assertIn("misses", self.check("roadmap", update=True))
        self.assertIn("D-1", self.check("roadmap"))
        self.decision("Accept deadline overrun", "superseded")
        self.assertIn("D-1", self.check("roadmap", ok=False))
        self.decision("Accept unrelated delivery")
        self.assertIn("D-1", self.check("roadmap", ok=False))
        self.put("roadmap.md", text + "\n## Cuts\n\nOptions still open\n")
        self.assertIn("deadline", self.check("roadmap", ok=False, update=True))

    def test_duplicate_model_blocks_do_not_clobber_text(self):
        shutil.copytree(ROOT / "tests/fixtures/sensor", self.project, dirs_exist_ok=True)
        doc = self.project / "resource-math.md"
        doc.write_text(
            doc.read_text().replace(
                "<!-- model:begin -->", "<!-- model:begin -->\n" "Author text\n<!-- model:begin -->"
            )
        )
        before = doc.read_bytes()
        self.assertIn("block", self.check("resource-math", ok=False, update=True))
        self.assertEqual(before, doc.read_bytes())

    def test_update_never_writes_through_symlink(self):
        self.decision("Accept RL-1")
        self.put("resilience/model.py", RESILIENCE_MODEL)
        outside = self.root / "other-project.md"
        outside.write_text(RESILIENCE)
        (self.project / "resilience.md").symlink_to(outside)
        self.check("resilience", ok=False, update=True)
        self.assertEqual(outside.read_text(), RESILIENCE)

    def test_update_preserves_line_endings_outside_generated_section(self):
        self.decision("Accept RL-1")
        self.put("resilience/model.py", RESILIENCE_MODEL)
        doc = self.put("resilience.md", RESILIENCE.replace("\n", "\r\n") + "\r\nLater.\r\n")
        self.check("resilience", update=True)
        self.assertTrue(doc.read_bytes().endswith(b"<!-- model:end -->\r\n\r\nLater.\r\n"))
        self.check("resilience")

    def test_duplicate_decision_definitions_are_ambiguous_even_without_link_refresh(self):
        path = self.decision()
        path.write_text(path.read_text() + "\n### D-1: A different promise\n> **Status:** approved\n")
        self.assertIn("duplicate decision D-1", self.check("requirements", ok=False))

    def test_status_behind_a_date_or_empty_quote_is_not_skipped(self):
        for prefix in (">\n", "> **Date:** 2026-03-01\n", "<!-- imported -->\n"):
            with self.subTest(prefix=prefix):
                self.put(
                    "decisions.md",
                    '<a id="D-1"></a>\n### D-1: Old\n' + prefix + "> **Status:** superseded by D-3\n",
                )
                self.assertIn("D-1, which is superseded", self.check("requirements", ok=False))

    def test_unresolved_basis_and_unrecognised_answer_stay_open(self):
        for basis in (
            "unknown",
            "not confirmed",
            "unconfirmed",
            "assumed, not yet confirmed",
            "assumed → P-9",
            "не подтверждено",
        ):
            with self.subTest(basis=basis):
                self.put("requirements.md", REQUIREMENTS.replace("| known |", f"| {basis} |"))
                self.assertIn("FR-1", self.check("requirements", ok=False))
        self.put("requirements.md", REQUIREMENTS.replace("| answered |", "| pending |"))
        self.assertIn("1 open question", self.check("requirements", ok=False))

    def test_unmeasured_budget_is_not_known_by_substring(self):
        shutil.copytree(ROOT / "tests/fixtures/sensor", self.project, dirs_exist_ok=True)
        doc = self.project / "resource-math.md"
        source = doc.read_text()
        for value in ("unknown", "unmeasured", "not measured"):
            with self.subTest(value=value):
                doc.write_text(source.replace("| assumed |", f"| {value} |", 1))
                self.assertIn("A-1", self.check("resource-math", ok=False, update=True))
        doc.write_text(source)
        self.check("resource-math", update=True)

    def test_conflicting_contract_spec_does_not_close_a_must(self):
        self.put("contracts.md", CONTRACT.format(verified="verified").replace("ack.md", "ack.yaml"))
        self.put(
            "contracts/ack.yaml",
            """x-boundary: X-1
x-direction: consumed
x-serves: [FR-1]
x-verified:
  status: unverified
  source: https://example.org/ack
type: object
""",
        )
        self.assertIn("X-1", self.check("contracts", ok=False))

    def test_unconfirmed_decision_cannot_grant_a_waiver(self):
        self.put("resilience.md", RESILIENCE)
        self.put("resilience/model.py", RESILIENCE_MODEL)
        for status in ("approved pending confirmation", "согласовано условно", "не принято"):
            self.decision("Accept RL-1", status)
            self.assertIn("RL-1", self.check("resilience", ok=False, update=True))
