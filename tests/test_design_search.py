"""Search index for the local preview: records, documents, anchors and escaping."""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills/swe-design-flow/scripts"
sys.path.insert(0, str(SCRIPTS))

from design_inventory import load_project
from design_preview import snapshot
from design_search import build_search_index, render_search_page

SENSOR = ROOT / "tests/fixtures/sensor"
MVP = ROOT / "tests/fixtures/evals/mvp"


class DesignSearchTest(unittest.TestCase):
    def prepare(self, source):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        project = root / "project"
        shutil.copytree(source, project)
        sources = root / "sources"
        sources.mkdir()
        snapshot(project, sources)
        records = load_project(sources)
        return project, sources, build_search_index(sources, records)

    @staticmethod
    def by_id(index):
        return {entry["id"]: entry for entry in index["records"]}

    def test_sensor_records_documents_and_anchors(self):
        project, sources, index = self.prepare(SENSOR)
        entries = self.by_id(index)
        for rid in ("FR-1", "B-1", "B-2", "I-1", "S-1", "DC-1", "E-1", "E-2", "M-1",
                    "MC-1", "A-1", "L-1", "X-1", "D-1", "D-2"):
            self.assertIn(rid, entries)
        self.assertEqual(entries["FR-1"]["url"], "/docs/requirements.md#FR-1")
        self.assertEqual(entries["FR-1"]["kindLabel"], "functional requirement")
        self.assertIn("Display the latest accepted reading", entries["FR-1"]["title"])
        self.assertEqual(entries["D-1"]["title"], "Share the registration budget across all ports")
        self.assertEqual(entries["B-2"]["kindLabel"], "part")
        self.assertEqual({entry["id"] for entry in index["records"]}, set(entries))
        requirements = (sources / "requirements.md").read_text(encoding="utf-8")
        self.assertIn('<a id="FR-1"></a>', requirements)
        self.assertEqual((sources / "decisions.md").read_text(encoding="utf-8").count('<a id="D-1"></a>'), 1)
        self.assertNotIn('<a id="FR-1"></a>', (project / "requirements.md").read_text(encoding="utf-8"))
        documents = {doc["path"]: doc for doc in index["documents"]}
        self.assertEqual(documents["requirements.md"]["title"], "Instrument requirements")
        self.assertEqual(documents["architecture.md"]["url"], "/docs/architecture.md")

    def test_requirements_lists_and_drills_are_indexed(self):
        _, sources, index = self.prepare(MVP)
        entries = self.by_id(index)
        self.assertEqual(entries["FR-1"]["kindLabel"], "functional requirement")
        self.assertIn("Owners and operators sign in", entries["FR-1"]["title"])
        self.assertIn("NFR-1", entries)
        self.assertEqual(entries["C-1"]["kind"], "C")
        self.assertIn("Measure cost and time", entries["P-1"]["title"])
        self.assertIn("Interrupt an accepted send", entries["DR-1"]["title"])
        self.assertEqual(entries["DR-1"]["url"], "/docs/resilience.md#DR-1")
        self.assertIn('<a id="P-1"></a>', (sources / "requirements.md").read_text(encoding="utf-8"))
        self.assertIn('<a id="DR-1"></a>', (sources / "resilience.md").read_text(encoding="utf-8"))
        self.assertEqual(len(entries), len(index["records"]))

    def test_rebuild_is_idempotent_and_record_text_is_escaped(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        project = root / "project"
        shutil.copytree(SENSOR, project)
        requirements = project / "requirements.md"
        requirements.write_text(requirements.read_text(encoding="utf-8").replace(
            "Display the latest", "Display </script><b>the latest"), encoding="utf-8")
        sources = root / "sources"
        sources.mkdir()
        snapshot(project, sources)
        records = load_project(sources)
        first = build_search_index(sources, records)
        second = build_search_index(sources, records)
        self.assertEqual(json.dumps(first, sort_keys=True), json.dumps(second, sort_keys=True))
        self.assertEqual((sources / "requirements.md").read_text(encoding="utf-8").count('<a id="FR-1"></a>'), 1)
        page = render_search_page(first, '<a href="/">Interactive diagrams</a>')
        self.assertEqual(page.count("</script>"), 2)
        self.assertIn("\\u003c/script", page)
        self.assertNotIn("</script><b>", page)
