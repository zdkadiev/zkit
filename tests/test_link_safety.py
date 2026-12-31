"""Project updates must keep authored text, including in older journals."""

from pathlib import Path
import os
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "skills/requirements/scripts/link_docs.py"


class LinkSafetyTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.project = self.root / "project"
        self.project.mkdir()

    def put(self, name, text):
        path = self.project / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode())
        return path

    def snapshot(self):
        return {
            p.relative_to(self.root): p.read_bytes() if p.is_file() else None for p in self.root.rglob("*")
        }

    def link(self, *args, status=0):
        result = subprocess.run(
            [sys.executable, "-B", SCRIPT, self.project, *args], text=True, capture_output=True, timeout=10
        )
        self.assertEqual(result.returncode, status, result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        return result.stdout + result.stderr

    def test_decisions_without_referrers_survive_and_keep_their_ids_and_text(self):
        middle = "### D-2 — Change scope {#D-2}\r\n\r\n**Статус:** согласовано · **Дата:** 2026-03-04\r\n\r\n**Evidence.** Keep me."
        path = self.put(
            "decisions.md",
            "# Decisions\r\n\r\n### D-1: Old\r\nA\r\n\r\n" + middle + "\r\n\r\n### D-3 – Next\r\nC\r\n",
        )
        self.link()
        result = path.read_bytes()
        self.assertIn(middle.encode(), result)
        self.assertEqual(result.count(b"### D-2 "), 1)
        self.assertEqual(result.count(b"[D-2](#D-2)"), 1)
        self.assertNotIn(b"\n", result.replace(b"\r\n", b""))
        before = self.snapshot()
        self.link()
        self.assertEqual(before, self.snapshot())

    def test_recognised_heading_preserves_author_notes_and_link_target(self):
        path = self.put(
            "decisions.md",
            "# Log\n\n## Сводка\n\nHuman note.\n\n"
            "### D-2 — Change\n\nKeep body.\n\n## Appendix\n\nKeep tail.\n",
        )
        concept = self.put("concept.md", "See D-2.\n")
        self.link()
        content = path.read_text()
        self.assertIn("Human note.", content)
        self.assertIn("Keep tail.", content)
        self.assertIn("Keep body.", content)
        self.assertIn('<a id="D-2"></a>', content)
        self.assertIn("[D-2](decisions.md#D-2)", concept.read_text())
        self.assertIn("[concept.md](concept.md)", content)
        before = self.snapshot()
        self.link()
        self.assertEqual(before, self.snapshot())

    def test_legacy_backlinks_refresh_without_erasing_user_material(self):
        path = self.put(
            "decisions.md",
            """# Log

## Сводка

| # | Решение | Статус |
|---|---|---|
| [D-1](#D-1) | Old | принято |

## Решения

<a id="D-1"></a>
### D-1: Current

> **Статус:** принято · **Дата:** 2026-01-03

Before.

<!-- links -->
**Связи:** Old reference.
<!-- /links -->

After.

~~~markdown
### D-99: Fenced
<!-- links -->
Quoted only.
<!-- /links -->
~~~
""",
        )
        self.put("concept.md", "See D-1.\n")
        self.link()
        text = path.read_text()
        self.assertIn("Before.", text)
        self.assertIn("After.", text)
        self.assertIn("### D-99: Fenced\n<!-- links -->\nQuoted only.", text)
        self.assertNotIn("Old reference.", text)
        self.assertNotIn("[D-99]", text)
        self.assertEqual(text.count("[D-1](#D-1)"), 1)
        self.assertIn("| Current | принято |", text)
        before = self.snapshot()
        self.link()
        self.assertEqual(before, self.snapshot())

    def test_invalid_or_duplicate_record_prevents_all_writes(self):
        path = self.put("decisions.md", "")
        self.put("concept.md", "See D-1 and [R-1].\n")
        self.put("research/R-1-study.md", "Data\n")
        self.put("architecture.md", "### B-1: service\n")
        for damage in (
            "### D-2 ???\nStill authored.",
            "### D-1: Another\nDuplicate.",
            "### D-2:\nUntitled.",
            '<a id="D-8"></a>\n### D-2: Mismatch\nBody',
            "<!-- links -->\nTruncated.",
            "<!-- links -->\nMy text\n<!-- /links -->",
        ):
            with self.subTest(damage=damage):
                path.write_text("# Decisions\n\n### D-1: First\n\n" + damage + "\n")
                before = self.snapshot()
                self.assertIn("decisions.md", self.link(status=1))
                self.assertEqual(before, self.snapshot())

    def test_preserves_research_tail_and_manual_links_in_both_languages(self):
        self.put("concept.md", "See [R-1] and [R-2].\n")
        paths = []
        for i, heading in enumerate(("Used in", "Используется в"), 1):
            paths.append(
                self.put(
                    f"research/R-{i}-study.md",
                    f"# Study\n\n```\n## Used in\nExample.\n```\n\n## {heading}\n"
                    "Personal notes.\n- [manual](more.md)\n\n## Later results\nContradiction.\n",
                )
            )
        self.link()
        for path in paths:
            text = path.read_text()
            self.assertIn("Example.", text)
            self.assertIn("## Later results\nContradiction.", text)
            self.assertIn("Personal notes.\n- [manual](more.md)", text)
            self.assertIn("[concept.md](../concept.md)", text)
        before = self.snapshot()
        self.link()
        self.assertEqual(before, self.snapshot())

    def test_research_updates_old_generated_refs_only(self):
        report = self.put(
            "research/R-1-study.md",
            "# Study\n\n## Используется в\n"
            "<!-- собирается link_docs.py, не править вручную -->\n"
            "- [concept.md](../concept.md): Old\n\n## Follow-up\nKeep me.\n",
        )
        self.put("requirements.md", "See [R-1].\n")
        self.link()
        text = report.read_text()
        self.assertNotIn("Old", text)
        self.assertIn("## Follow-up\nKeep me.", text)
        self.assertIn("[requirements.md](../requirements.md)", text)

    def test_duplicate_report_is_an_error_before_mutation(self):
        self.put("concept.md", "See [R-1].\n")
        self.put("research/R-1-first.md", "Evidence A\n")
        self.put("research/R-1-second.md", "Evidence B\n")
        before = self.snapshot()
        self.assertIn("R-1", self.link(status=1))
        self.assertEqual(before, self.snapshot())

    def test_preview_and_dangling_reference_cannot_write(self):
        self.put("decisions.md", "### D-1: A\n")
        concept = self.put("concept.md", "D-1\n")
        self.put("architecture.md", "### B-1: Part\n")
        self.put("research/R-1-study.md", "Findings\n")
        before = self.snapshot()
        self.assertIn("concept.md", self.link("--check"))
        self.assertEqual(before, self.snapshot())
        concept.write_text("D-1 and D-99\n")
        before = self.snapshot()
        for args in ((), ("--check",)):
            self.assertIn("D-99", self.link(*args, status=1))
            self.assertEqual(before, self.snapshot())

    def test_fenced_examples_and_inline_code_are_not_linked(self):
        self.put("decisions.md", "### D-1: One\n")
        self.put("research/R-1-test.md", "A report.\n")
        source = "~~~md\nD-1 [R-1] D-99\n~~~\n`D-1 [R-1]` and [old D-1](elsewhere.md)\n"
        concept = self.put("concept.md", source + "Use D-1 and [R-1].\n")
        self.link()
        self.assertTrue(concept.read_text().startswith(source))
        self.assertIn("Use [D-1](decisions.md#D-1)", concept.read_text())

    def test_symlink_never_writes_outside_project(self):
        outside = self.root / "outside.md"
        outside.write_text("D-1\n")
        (self.project / "concept.md").symlink_to(outside)
        self.put("decisions.md", "### D-1: One\n")
        before = self.snapshot()
        self.link(status=1)
        self.assertEqual(before, self.snapshot())

    def test_migration_retains_all_input_files_and_refuses_destination_collision(self):
        self.put("decisions/01-first.md", "### D-1: First\nFirst body\n")
        self.put("decisions/02-second.md", "### D-2 — Second\nSecond body\n")
        self.put("decisions/notes.md", "Personal notes\n")
        self.put("index.md", "Original index\n")
        self.put("01-concept.md", "A decision D-1 and D-2.\n")
        before = self.snapshot()
        args = ("--migrate", "--project", "new")
        self.link(*args, "--check")
        self.assertEqual(before, self.snapshot())
        self.link(*args)
        for p, data in before.items():
            if data is not None:
                self.assertEqual((self.root / p).read_bytes(), data)
        path = self.project / "new/decisions.md"
        self.assertIn("First body", path.read_text())
        self.assertIn("Second body", path.read_text())
        before = self.snapshot()
        self.link(*args, status=1)
        self.assertEqual(before, self.snapshot())

    def test_failed_migration_leaves_the_source_and_no_partial_target(self):
        self.put("decisions/D-1.md", "# D-1: Good\n\n> **Статус:** принято · **Дата:** 2025-01-01\n\nA\n")
        self.put("decisions/D-2.md", "No heading\nB\n")
        self.put("research/R-1-test.md", "# Study\n")
        before = self.snapshot()
        self.link("--migrate", "--project", "new", status=1)
        self.assertEqual(before, self.snapshot())

    def test_interrupted_publication_restores_originals_preserving_modes(self):
        sys.path.insert(0, str(SCRIPT.parents[2] / "swe-design-flow/scripts"))
        self.addCleanup(sys.path.pop, 0)
        from project_edits import ProjectEdits

        plan = ProjectEdits(self.project)
        files = [self.put(name, "A\n") for name in ("decisions.md", "requirements.md", "concept.md")]
        files[0].chmod(0o640)
        before = self.snapshot()
        for path in files:
            plan.stage(path, "B\n")
        replace = os.replace

        def fail_second(source, target):
            if target == files[1]:
                self.assertEqual(files[0].read_text(), "B\n")
                raise OSError("second replacement failed")
            replace(source, target)

        with (
            patch("project_edits.os.replace", side_effect=fail_second),
            self.assertRaisesRegex(OSError, "second"),
        ):
            plan.publish()
        self.assertEqual(before, self.snapshot())
        self.assertEqual(files[0].stat().st_mode & 0o777, 0o640)
        plan.publish()
        self.assertEqual(files[0].stat().st_mode & 0o777, 0o640)
        self.assertTrue(all(path.read_text() == "B\n" for path in files))

    def test_edit_by_another_writer_is_never_overwritten(self):
        sys.path.insert(0, str(SCRIPT.parents[2] / "swe-design-flow/scripts"))
        self.addCleanup(sys.path.pop, 0)
        from project_edits import ProjectEdits

        plan = ProjectEdits(self.project)
        path = self.put("decisions.md", "A\n")
        plan.stage(path, "B\n")
        path.write_text("New author text\n")
        before = self.snapshot()
        with self.assertRaisesRegex(ValueError, "changed"):
            plan.publish()
        self.assertEqual(before, self.snapshot())

    def test_per_decision_migration_keeps_sources_and_repairs_links(self):
        self.put(
            "decisions/D-1.md", "# D-1: Initial\n\n> **Статус:** принято · **Дата:** 2026-03-04\nBody 1\n"
        )
        self.put(
            "decisions/D-2.md",
            "# D-2: Current\n\n> **Статус:** принято · **Дата:** 2026-03-05\nBody 2 [D-1](D-1.md)\n",
        )
        self.put("02-requirements.md", "Depends on [D-2](decisions/D-2.md)\n")
        self.link("--migrate")
        log = (self.project / "mvp/decisions.md").read_text()
        self.assertIn("Body 1", log)
        self.assertIn("Body 2 [D-1](#D-1)", log)
        self.assertIn("[D-2](decisions.md#D-2)", (self.project / "mvp/requirements.md").read_text())

    def test_real_and_generated_content_can_be_interleaved(self):
        path = self.put("decisions.md", "### D-1 — One {#D-1}\n\nText.\n\n" "### D-2: Two\n\nMore.\n")
        self.link()
        before = path.read_bytes()
        self.link()
        self.assertEqual(before, path.read_bytes())

    def test_inventory_for_reading_never_creates_anchors_or_diagrams(self):
        (self.project / "architecture.md").write_text(
            "# A\n\n## Parts\n| ID | Part |\n|---|---|\n| B-1 | Sensor |\n"
        )
        before = self.snapshot()
        script = SCRIPT.parents[2] / "swe-design-flow/scripts/design_inventory.py"
        result = subprocess.run(
            [sys.executable, "-B", script, self.project, "--stdout"], capture_output=True, text=True
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Sensor", result.stdout)
        self.assertIn("B-1", result.stdout)
        self.assertEqual(before, self.snapshot())

    def test_layout_migration_preflights_every_destination_before_moving(self):
        self.put("resource_model.py", "Resource model\n")
        self.put("resilience_model.py", "Old model\n")
        self.put("resilience/model.py", "New model\n")
        before = self.snapshot()
        script = SCRIPT.parents[2] / "swe-design-flow/scripts/layout.py"
        result = subprocess.run(
            [sys.executable, "-B", script, self.project, "--migrate", "--apply"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("resilience/model.py", result.stderr)
        self.assertEqual(before, self.snapshot())

    def test_layout_only_changes_links_to_moved_models(self):
        self.put("resource_model.py", "Resource model\n")
        doc = self.put("concept.md", "Keep resilience_model.py\nSee resource_model.py\n")
        script = SCRIPT.parents[2] / "swe-design-flow/scripts/layout.py"
        subprocess.run(
            [sys.executable, "-B", script, self.project, "--migrate", "--apply"],
            capture_output=True,
            check=True,
        )
        self.assertEqual(doc.read_text(), "Keep resilience_model.py\nSee resource-math/model.py\n")
        self.assertEqual((self.project / "resource-math/model.py").read_text(), "Resource model\n")

    def test_inline_legacy_link_and_reference_code_remain_verbatim(self):
        source = "Read `[obsolete](01-concept.md)` and `D-1`.\n"
        doc = self.put("concept.md", source)
        log = self.put("decisions.md", "### D-1: One\n")
        self.link()
        self.assertEqual(source, doc.read_text())
        self.assertNotIn("[concept.md](concept.md)", log.read_text())

    def test_repeated_application_is_stable_even_if_first_heading_has_explicit_anchor(self):
        path = self.put("decisions.md", "# Decisions\n\n### D-1 — One {#D-1}\n\nText.\n")
        self.link()
        before = path.read_bytes()
        self.link()
        self.assertEqual(before, path.read_bytes())

    def test_multiple_declared_research_sections_do_not_lose_content(self):
        self.put(
            "research/R-1-study.md",
            "# Study\n\n## Used in\nOriginal note\n\n"
            "## Later results\nFindings\n\n## Used in\nSecond note\n",
        )
        self.link()
        before = self.snapshot()
        self.link()
        self.assertEqual(before, self.snapshot())
        self.assertIn("Second note", (self.project / "research/R-1-study.md").read_text())

    def test_unrelated_label_after_summary_stays_on_its_own_line(self):
        log = self.put(
            "decisions.md",
            "# Decisions\n\n### D-1: Keep text\n\n" "**Статус:** принято · **Дата:** 2026-03-08\n",
        )
        self.link()
        log.write_text(log.read_text().replace("## Решения", "Note about context.\n\n## Решения"))
        self.link()
        self.assertIn("Note about context.", log.read_text())
