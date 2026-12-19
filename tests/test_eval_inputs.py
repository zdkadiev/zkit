"""An installed package must contain the inputs it advertises for forward tests."""

import json
from pathlib import Path
import tempfile
import unittest

from prepare_eval import ROOT, prepare


class EvalInputsTest(unittest.TestCase):
    def test_self_contained_scenarios_do_not_leak_the_stage_being_evaluated(self):
        for skill in sorted((ROOT / "skills").glob("*/SKILL.md")):
            name = skill.parent.name
            with self.subTest(skill=name):
                data = json.loads((skill.parent / "evals/evals.json").read_text(encoding="utf-8"))
                self.assertEqual(name, data["skill_name"])
                self.assertTrue(data["evals"])
                ids = set()
                for case in data["evals"]:
                    self.assertNotIn(case["id"], ids)
                    ids.add(case["id"])
                    self.assertTrue(case["prompt"].strip())
                    self.assertTrue(case["expected_output"].strip())
                    with tempfile.TemporaryDirectory() as root:
                        dest = Path(root) / "workspace"
                        prepare(case, dest)
                        inputs = [p for p in dest.rglob("*") if p.is_file()]
                        self.assertEqual(len(inputs), len(case.get("files", [])))
                        for file in inputs:
                            self.assertGreater(file.stat().st_size, 0)
                            self.assertNotEqual(file.name, name + ".md")

    def test_an_existing_workspace_cannot_be_overwritten(self):
        with tempfile.TemporaryDirectory() as root:
            with self.assertRaises(FileExistsError):
                prepare({"files": []}, Path(root))

    def test_bundled_skill_guides_resolve_in_the_same_plugin(self):
        import re

        for skill in sorted((ROOT / "skills").glob("*/SKILL.md")):
            with self.subTest(skill=skill.parent.name):
                body = skill.read_text(encoding="utf-8")
                for name in re.findall(r"\]\(([^)#]*\.md)(?:#[^)]*)?\)", body):
                    if "<" in name or "://" in name:
                        continue
                    target = (skill.parent / name).resolve()
                    self.assertIn(ROOT / "skills", target.parents)
                    self.assertTrue(target.is_file(), name)
