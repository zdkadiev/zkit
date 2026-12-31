"""Exercise the published domain format, derived views and the existing zkit readers."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
FLOW = SKILLS / "swe-design-flow/scripts"
CHECK = SKILLS / "domain/scripts/check_domain.py"
LINK = SKILLS / "requirements/scripts/link_docs.py"
TEMPLATE = SKILLS / "domain/references/domain-template.md"
SAMPLE = TEMPLATE.read_text(encoding="utf-8").split("## Example\n\n")[1].split("\n---\n")[0]
RU = """# Проект
| ID | Понятие | Значение | Идентичность и срок жизни | Статус | Основание |
|---|---|---|---|---|---|
| DM-1 | Экземпляр | Выдаваемая книга | Инвентарный номер до списания | Подтверждено | D-1 |
| DM-2 | Читатель | Участник | Билет до закрытия | Выведено | Правила библиотеки |

| ID | От | Связь | К | Проекции | Статус | Основание |
|---|---|---|---|---|---|---|
| DL-1 | DM-2 | берёт | DM-1 | структурная, организационная | Подтверждено | D-1 |
| DL-2 | DM-2 | оплачивает | DM-1 | экономическая | Открыто | За что платят при потере? |
| DL-3 | DM-1 | передан | DM-2 | временная, информационная | Предложено | Проверить получение |
| DL-4 | DM-2 | вправе выдавать | DM-1 | управленческая | Противоречие | Правила расходятся |
"""


class DomainTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.project = self.root / 'docs/zkit/pilot'
        self.project.mkdir(parents=True)
        self.doc = self.project / 'domain.md'
        self.doc.write_text(SAMPLE, encoding='utf-8')

    def command(self, script, *args, ok=True):
        result = subprocess.run([sys.executable, "-B", script, *args], cwd=self.root,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0 if ok else 1, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def publish(self, text):
        self.doc.write_text(text, encoding='utf-8')
        self.command(CHECK, self.project, '--update')
        self.command(CHECK, self.project)
        return self.doc.read_text(encoding='utf-8')

    def test_published_template_and_shared_relationship_change(self):
        self.command(CHECK, self.project, ok=False)
        self.assertEqual(self.doc.read_text(), SAMPLE)
        first = self.publish(SAMPLE)
        self.assertEqual(first.count('```mermaid'), 3)
        self.assertEqual(first.count('id="DL-2"'), 1)
        self.assertEqual(first.count('DM3 -.->|"DL-2 belongs to one (Assumed)"| DM2'), 2)
        edited = first.replace('belongs to one |', 'belongs exclusively to |')
        self.doc.write_text(edited)
        self.command(CHECK, self.project, ok=False)
        self.assertEqual(self.doc.read_text(), edited)
        updated = self.publish(edited)
        self.assertEqual(updated.count('DL-2 belongs exclusively to'), 2)
        self.assertNotIn('DL-2 belongs to one', updated)
        self.assertEqual(updated, self.publish(updated))

    def test_russian_projections_contain_only_their_own_edges(self):
        text = self.publish(RU)
        self.assertEqual(text.count('```mermaid'), 6)
        diagram = text.split('### Экономическая')[1].split('```\n\n')[0]
        self.assertIn('DM2 -.->|"DL-2 оплачивает (Открыто)"| DM1', diagram)
        self.assertNotIn('DL-1', diagram)
        self.assertIn('DL-4 вправе выдавать (Противоречие)', text)
        self.assertIn('DL-3 передан (Предложено)', text)
        self.assertIn('(Выведено)', text)

    def test_invalid_source_never_replaces_views(self):
        published = self.publish(SAMPLE)
        for old, new in [
            ('| DM-3 | <a', '| DM-2 | <a'),
            ('| DL-3 |', '| DL-1 |'),
            ('| DM-2 | temporal', '| DM-20 | temporal'),
            ('| DM-2 | temporal', '| DL-1 | temporal'),
            ('| temporal, informational |', '| temporal, temporal |'),
            ('| temporal, informational |', '| politics |'),
            ('| Assumed |', '| decided |'),
            ('| Operator interview |', '|  |'),
            ('| Concept | Meaning |', '| Concept |'),
            ('Sensor | Physical probe |', 'Sensor |'),
            ('<!-- domain-views:end -->', ''),
            ('<!-- domain-views:begin -->', '<!-- domain-views:begin -->\n<!-- domain-views:begin -->'),
        ]:
            with self.subTest(change=new):
                edited = published.replace(old, new)
                self.assertNotEqual(published, edited)
                self.doc.write_text(edited)
                self.assertIn('ERROR', self.command(CHECK, self.project, '--update', ok=False))
                self.assertEqual(self.doc.read_text(), edited)

    def test_cross_reference_is_not_a_second_declaration(self):
        note = "\n## Traceability\n| ID | Test |\n|---|---|\n| DM-1 | Replace the probe |\n"
        text = self.publish(SAMPLE + note)
        self.assertIn(note, text)
        self.assertEqual(text.count('id="DM-1"'), 1)

    def test_examples_manual_notes_and_crlf_survive_updates(self):
        example = '````markdown\n' + SAMPLE + '\n<!-- domain-views:begin -->\n````\n\n'
        text = self.publish(example + SAMPLE)
        suffix = '\n## Handwritten review\nKeep this.\n'
        raw = (text + suffix).replace('\n', '\r\n').encode()
        self.doc.write_bytes(raw)
        self.command(CHECK, self.project, '--update')
        self.assertEqual(self.doc.read_bytes(), raw)

    def test_cross_document_navigation_and_validation(self):
        (self.project / 'decisions.md').write_text('# Decisions\n\n### D-1: Lending\n\nApproved.\n')
        req = self.project / 'requirements.md'
        req.write_text('Source [DM-1](domain.md#DM-1) and DL-2.\n')
        self.publish(RU)
        self.command(LINK, self.project)
        self.command(CHECK, self.project)
        self.assertIn('[D-1](decisions.md#D-1)', self.doc.read_text())
        self.assertIn('[domain.md](domain.md)', (self.project / 'decisions.md').read_text())
        self.command(FLOW / 'design_inventory.py', self.project)
        inventory = (self.project / 'diagrams/DESIGN.md').read_text()
        self.assertIn('[DM-1](../domain.md#DM-1) Экземпляр', inventory)
        self.assertIn('[DL-2](../domain.md#DL-2) оплачивает', inventory)
        req.write_text('Source DM-99 and DL-2.\n')
        self.assertIn('DM-99', self.command(LINK, self.project, ok=False))

    def test_domain_is_optional_and_independent(self):
        (self.project / 'concept.md').write_text('> **Status:** agreed\n')
        self.command(FLOW / 'layout.py', self.project)
        status = ROOT / 'scripts/session_status.py'
        with_domain = self.command(status)
        self.assertIn('1/10', with_domain)
        self.assertIn('requirements', with_domain)
        self.doc.unlink()
        self.assertEqual(self.command(status), with_domain)
        self.command(LINK, self.project)
        self.assertFalse(self.doc.exists())

    def test_no_writes_through_symlink(self):
        other = self.root / 'other.md'
        self.doc.rename(other)
        self.doc.symlink_to(other)
        self.command(CHECK, self.project, '--update', ok=False)
        self.assertEqual(other.read_text(), SAMPLE)
