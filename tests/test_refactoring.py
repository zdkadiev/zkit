"""Verify the shipped guides offline. No PDF, OCR or network needed."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1] / "skills/refactoring"
REF = SKILL / "references"
CARDS = sorted((REF / "catalog").glob("*.md"))


def examples(language):
    for card in CARDS:
        blocks = re.findall(r"^```" + language + r"\n(.*?)^```$", card.read_text(), re.M | re.S)
        if len(blocks) != 1:
            raise AssertionError(f"{card.name} needs one runnable {language} example")
        yield card.stem.replace("-", "_"), blocks[0]


class Examples(unittest.TestCase):
    def run_checked(self, directory, *args):
        result = subprocess.run(args, cwd=directory, text=True, capture_output=True,
                                timeout=180, env=dict(os.environ, GOWORK="off", GOPROXY="off"))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result.stdout

    @unittest.skipUnless(shutil.which("go"), "Go unavailable")
    def test_go(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            (root / "go.mod").write_text("module examples.local/refactoring\n\ngo 1.21\n")
            for name, code in examples("go"):
                (root / name).mkdir()
                (root / name / "example_test.go").write_text(code)
            output = self.run_checked(work, "go", "test", "-count=1", "-v", "./...")
            self.assertEqual(output.count("--- PASS: TestBehavior "), len(CARDS))

    @unittest.skipUnless(shutil.which("rustc"), "Rust unavailable")
    def test_rust(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            source = root / "examples.rs"
            source.write_text("\n".join(f"mod {name} {{\n{code}\n}}" for name, code in examples("rust")))
            self.run_checked(work, "rustc", "--edition=2021", "--test", "-Dwarnings", source)
            output = self.run_checked(work, root / "examples")
            self.assertIn(f"test result: ok. {len(CARDS)} passed", output)



# Printed headings in the supplied first edition. Page 438 incorrectly points
# one occurrence of Replace Inheritance with Delegation to Hide Delegate.
OPERATIONS = {
    6: """132 extract-method
139 inline-method
140 inline-temp
141 replace-temp-with-query
145 introduce-explaining-variable
149 split-temporary-variable
152 remove-assignments-to-parameters
155 replace-method-with-method-object
159 substitute-algorithm""",
    7: """162 move-method
166 move-field
169 extract-class
174 inline-class
176 hide-delegate
179 remove-middle-man
181 introduce-foreign-method
183 introduce-local-extension""",
    8: """190 self-encapsulate-field
194 replace-data-value-with-object
198 change-value-to-reference
202 change-reference-to-value
204 replace-array-with-object
207 duplicate-observed-data
216 change-unidirectional-association-to-bidirectional
219 change-bidirectional-association-to-unidirectional
223 replace-magic-number-with-symbolic-constant
224 encapsulate-field
226 encapsulate-collection
235 replace-record-with-data-class
236 replace-type-code-with-class
241 replace-type-code-with-subclasses
245 replace-type-code-with-state-or-strategy
250 replace-subclass-with-fields""",
    9: """256 decompose-conditional
258 consolidate-conditional-expression
260 consolidate-duplicate-conditional-fragments
262 remove-control-flag
267 replace-nested-conditional-with-guard-clauses
271 replace-conditional-with-polymorphism
276 introduce-null-object
284 introduce-assertion""",
    10: """290 rename-method
292 add-parameter
294 remove-parameter
296 separate-query-from-modifier
300 parameterize-method
302 replace-parameter-with-explicit-methods
305 preserve-whole-object
308 replace-parameter-with-method
312 introduce-parameter-object
317 remove-setting-method
320 hide-method
321 replace-constructor-with-factory-method
325 encapsulate-downcast
327 replace-error-code-with-exception
332 replace-exception-with-test""",
    11: """338 pull-up-field
339 pull-up-method
342 pull-up-constructor-body
345 push-down-method
346 push-down-field
347 extract-subclass
352 extract-superclass
357 extract-interface
360 collapse-hierarchy
361 form-template-method
369 replace-inheritance-with-delegation
371 replace-delegation-with-inheritance""",
    12: """378 tease-apart-inheritance
383 convert-procedural-design-to-objects
385 separate-domain-from-presentation
390 extract-hierarchy""",
}

FOWLER = [(31, 68), (69, 91), (93, 108), (109, 123), (125, 130),
          (131, 160), (161, 187), (189, 253), (255, 288), (289, 335),
          (337, 374), (375, 394), (395, 418), (419, 426), (427, 430)]
# Printed and PDF page ranges. The scan omits some blank leaves.
READABLE = [
    (19, 22, 18, 21), (25, 40, 23, 38), (41, 49, 39, 47),
    (51, 62, 48, 59), (63, 75, 60, 72), (77, 83, 73, 79),
    (87, 100, 81, 94), (101, 109, 95, 103), (111, 124, 104, 117),
    (127, 137, 119, 129), (139, 149, 130, 140), (151, 159, 141, 149),
    (161, 168, 150, 157), (171, 186, 159, 174), (187, 203, 175, 191),
]


class Guides(unittest.TestCase):
    def test_chapter_sources(self):
        text = (REF / "chapters.md").read_text()
        entries = re.findall(r"^### ([FR]\d+)\n\n(.+)", text, re.M)
        expected = {f"F{i}": pages for i, pages in enumerate(FOWLER, 1)}
        expected.update({f"R{i}": pages for i, pages in enumerate(READABLE, 1)})
        actual = [(key, tuple(map(int, re.findall(r"\d+", title.split("**")[1]))))
                  for key, title in entries]
        self.assertCountEqual(actual, expected.items())

    def test_catalog_matches_the_edition(self):
        catalog = (REF / "catalog.md").read_text()
        expected = {}
        for chapter, listing in OPERATIONS.items():
            for line in listing.splitlines():
                page, slug = line.split()
                expected[slug] = (chapter, page)
        self.assertCountEqual([p.stem for p in CARDS], expected.keys())
        rows = re.findall(r"^\| (\d+) \| \[([^]]+)\]\(catalog/([-\w]+)\.md\) \| ([^|]+) \|", catalog, re.M)
        self.assertCountEqual([slug for _, _, slug, _ in rows], expected.keys())
        for page, title, slug, russian in rows:
            with self.subTest(operation=slug):
                chapter, source = expected[slug]
                self.assertEqual(page, source)
                card = (REF / "catalog" / (slug + ".md")).read_text()
                self.assertEqual(card.splitlines()[0], "# " + title)
                self.assertIn(f"{russian} · [Fowler, ch. {chapter}](../chapters.md#f{chapter}) · p. {source}", card)
                self.assertRegex(card, r"\]\((?!\.\.)[-\w]+\.md\)")

    def test_smells_have_actionable_routes(self):
        text = (REF / "smells.md").read_text()
        entries = text.split("\n## ")[1:]
        self.assertEqual(len({entry.split(" · ")[0] for entry in entries}), 22)
        pages = [94, 94, 96, 97, 98, 98, 99, 99, 100, 101, 102, 102,
                 102, 103, 103, 104, 104, 105, 105, 106, 106, 107]
        self.assertEqual([int(re.search(r"\(p\. (\d+)\)", e)[1]) for e in entries], pages)
        for entry in entries:
            self.assertRegex(entry, r"\]\(catalog/[-\w]+\.md\)")
            if entry.startswith("Inappropriate Intimacy"):
                self.assertIn("(catalog/replace-inheritance-with-delegation.md)", entry)

    def test_reachable_guides_and_anchors(self):
        pending = [SKILL / "SKILL.md"]
        seen = set()
        while pending:
            path = pending.pop()
            if path in seen:
                continue
            seen.add(path)
            body = path.read_text()
            for link in re.findall(r"\]\(([^)]+)\)", body):
                filename, _, anchor = link.partition("#")
                target = (path.parent / filename).resolve() if filename else path
                self.assertIn(SKILL.parent, target.parents, (path, link))
                self.assertTrue(target.is_file(), (path, link))
                self.assertNotIn(SKILL.parent / "swe-design-flow", target.parents)
                if anchor:
                    headings = re.findall(r"^#+ (.+)$", target.read_text(), re.M)
                    self.assertIn(anchor, [h.lower().replace(" ", "-") for h in headings], (path, link))
                if SKILL in target.parents:
                    pending.append(target)
        self.assertEqual(seen, set(SKILL.rglob("*.md")))

    def test_bilingual_cases(self):
        cases = json.loads((SKILL / "evals/evals.json").read_text())["evals"]
        modes = ["research", "design", "development", "refactoring", "review"]
        self.assertEqual({(case["mode"], case["language"]) for case in cases},
                         {(mode, lang) for mode in modes for lang in ("ru", "en")})
