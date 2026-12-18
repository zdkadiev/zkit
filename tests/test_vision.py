"""One shared vision can inform independent projects without becoming a stage."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
LINKS = ROOT / "skills/vision/scripts/vision_links.py"
HOOK = ROOT / "scripts/session_status.py"
LINK_DOCS = ROOT / "skills/requirements/scripts/link_docs.py"


class VisionTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.workspace = Path(tmp.name).resolve()
        self.docs = self.workspace / "docs/zkit"
        self.docs.mkdir(parents=True)
        self.vision = self.docs / "vision.md"
        self.vision.write_text("# A shared aspiration\n", encoding="utf-8")

    def concept(self, name, content, parent=None):
        project = (parent or self.docs) / name
        project.mkdir(parents=True)
        (project / "concept.md").write_text(content, encoding="utf-8")
        return project

    def snapshot(self):
        return {p: p.read_bytes() if p.is_file() else None for p in self.workspace.rglob("*")}

    def read_links(self, *roots, expected=0):
        before = self.snapshot()
        result = subprocess.run([sys.executable, "-B", LINKS, *roots], cwd=self.workspace,
                                capture_output=True, text=True)
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return json.loads(result.stdout)

    def test_vision_alone_does_not_invent_a_project(self):
        result = self.read_links()
        self.assertEqual(result["visions"], [
            {"source": str(self.vision), "status": "present", "projects": []}
        ])
        self.assertEqual(subprocess.check_output([sys.executable, "-B", HOOK], cwd=self.workspace), b"")

    def test_explicit_links_share_one_source_across_roots(self):
        first = self.concept("archive", "> **Vision:** [History](../vision.md)\n")
        second = self.concept("classes", "> **Видение:** [История](../vision.md#people)\n")
        other = self.workspace / "second repository"
        third = self.concept("archive", "> **Vision:** [History](../../docs/zkit/vision.md)\n", other)
        unrelated = self.concept("other", "# Unrelated\n")
        result = self.read_links(self.docs, other, self.docs)
        self.assertEqual(len(result["visions"]), 1)
        self.assertEqual(result["visions"][0]["source"], str(self.vision))
        self.assertCountEqual(result["visions"][0]["projects"], list(map(str, (first, second, third))))
        self.assertEqual(result["unlinked"], [str(unrelated)])

    def test_examples_prose_and_hidden_projects_do_not_link(self):
        project = self.concept("field", """# Field notes
<!--
> **Vision:** [Example](../removed.md)
-->
```markdown
> **Vision:** [Example](../example.md)
```
> ```markdown
> **Vision:** [Quoted example](../removed.md)
> ```
[Vision](../vision.md)
## Discussion
> **Vision:** [Prior art](../historical.md)
""")
        self.concept(".old", "> **Vision:** [Old](../missing.md)")
        self.assertEqual(self.read_links()["unlinked"], [str(project)])

    def test_broken_reference_does_not_fall_back_to_nearby_vision(self):
        project = self.concept("old", "> **Vision:** [Original](../old.md)\n")
        result = self.read_links(expected=1)
        self.assertIn({"source": str(self.vision), "status": "present", "projects": []},
                      result["visions"])
        self.assertIn({"source": str(self.docs / "old.md"), "status": "missing",
                       "projects": [str(project)]}, result["visions"])
        self.assertNotIn(str(project), result["unlinked"])

    def test_external_source_does_not_require_network(self):
        url = "https://example.invalid/shared/vision.md"
        project = self.concept("remote", f"> **Vision:** [Shared]({url})\n")
        self.assertIn({"source": url, "projects": [str(project)], "status": "external"},
                      self.read_links()["visions"])

    def test_offline_errors_are_specific_and_do_not_hide_other_projects(self):
        self.concept("broken", "> **Видение:** [Общее](../no%20file.md)\n")
        self.concept("malformed", "> **Vision:** fill in later\n")
        self.concept("empty", "> **Vision:** [name](#here)\n")
        self.concept("directory", "> **Vision:** [name](../)\n")
        self.concept("scheme", "> **Vision:** [name](file:///local.md)\n")
        good = self.concept("ok", "> **Vision:** [name](../vision.md)\n")
        result = self.read_links(expected=1)
        self.assertIn({"source": str(self.vision), "projects": [str(good)], "status": "present"},
                      result["visions"])
        self.assertTrue(any(v["source"].endswith("no file.md") and v["status"] == "missing"
                            for v in result["visions"]))
        for key in ("malformed", "empty", "scheme", "directory", "broken"):
            self.assertTrue(any(f"/{key}/concept.md:1" in e for e in result["errors"]), key)

    def test_link_refresh_leaves_shared_document_and_other_projects_alone(self):
        source = self.docs / "common aim.md"
        source.write_text("Aspirations for several projects. D-999 is local to another project.\n")
        project = self.concept("one", "# Test\n\n> **Status:** agreed · **Date:** 2026-01-02\n"
                               "> **Vision:** [Common](../common%20aim.md)\n")
        other = self.concept("two", "> **Status:** draft\n")
        self.assertIn({"source": str(source), "status": "present", "projects": [str(project)]},
                      self.read_links()["visions"])
        before = self.snapshot()
        subprocess.run([sys.executable, "-B", LINK_DOCS, project], check=True, capture_output=True)
        self.assertEqual(self.snapshot(), before)
        status = subprocess.check_output([sys.executable, "-B", HOOK], cwd=self.workspace, text=True)
        self.assertEqual(len(status.splitlines()), 2)
        self.assertIn("1/10 agreed: concept; next document: requirements", status)
        self.assertIn(f"project '{other.name}' - 0/10", status)
