# Interface and data formats implementation plan

**Goal** — Make zkit's existing Markdown artifacts carry enough information to follow an exchange from its protocol through its entity effects and state transitions.

**Design** — Architecture owns exchanges, data owns entity meanings and state vocabularies, and mechanics owns transition rules. The current Markdown templates, Python standard-library checkers and cross-document ID registry remain the integration points. Read the [interface specification](../../design/internal-interface-format.md) and [data specification](../../design/data-model-format.md) together.

**Status** — Implemented in 0.3.0. Focused regression cases and the sensor integration test exercise the project-directory CLI entry points. The integration case is in `tests/test_sensor_design.py`; the individual stages have dedicated test modules.

## Compatibility and review decisions

The proposed rollout recognizes an older interface table by the absence of both new headers. It emits one upgrade warning per such table and preserves the existing exit behavior. A table containing either new header must have both and populate both cells on every interface row. This lets projects upgrade a table in one edit. A table missing both headers is indistinguishable from an older table under this rule. Templates always produce the full format. Support the existing English and Russian authoring conventions.

Keep protocol open text so a bus frame, file handoff, in-process call, or organizational procedure can describe its own rules. Check observable structure automatically. Review the adequacy of protocol descriptions, guards and data semantics in context.

## 1. Interface records

- [x] In `tests/test_design_formats.py`, run the architecture checker against a valid legacy table, a complete new table, a partially upgraded header, and blank cells. Expect a warning for the legacy table and errors identifying the field or row for the incomplete new tables. Cover a fan-out exchange and a stateless exchange. Run the tests before and after changing the checker.
- [x] Update `skills/architecture/references/architecture-template.md`, `skills/architecture/SKILL.md` and `skills/architecture/scripts/check_architecture.py` together. Add Protocol and Entity effects. In a modeled effect, name the participant, operation and entity. Accept an explicit “none” for a stateless exchange. Keep IDs compatible with existing registry checks.
- [x] Extend `skills/architecture/references/consistency-review.md` with the participant/contract identity rule and protocol review. Early architecture can describe an effect before mechanics exists. Add a reference to the actual mechanism when it is defined.

## 2. Entities, fields and state vocabulary

- [x] In the same test module, cover two lifecycle rows for one entity with conflicting deletion conditions. Expect an error naming the duplicate ID. Also cover a valid entity without state or field tables.
- [x] In `skills/data/scripts/check_data.py`, detect duplicate lifecycle IDs before collapsing rows into a lookup. In `skills/data/references/data-template.md` and `skills/data/SKILL.md`, show an optional logical-fields table and one optional vocabulary per entity aspect. State once per aspect whether its value is recorded or derived. Keep these optional sections outside the entity catalog so additional rows cannot be mistaken for entity definitions.
- [x] Extend `skills/data/references/consistency-review.md` with the distinction between updating a value and ending an entity's lifetime. Use the registration and reading example to check the meaning of identity, units and reset behavior.

## 3. Mechanics and end-to-end verification

- [x] In `skills/mechanics/references/mechanics-template.md` and `skills/mechanics/SKILL.md`, show a mechanism referring to its owner, input interface and affected entity/aspect. Mechanisms that govern transient procedures may have no modeled entity state.
- [x] In `skills/mechanics/references/consistency-review.md`, check state names against the declared vocabulary. Review the boundary of the machine explicitly. In the sensor example, removing a registration destroys the instance, and stale frames can arrive after its destruction. Document that boundary alongside the table so a reviewer can interpret the existing dead-end and missing-failure warnings.
- [x] Add a temporary-project integration case in `tests/test_design_formats.py` following the subprocess pattern in `tests/test_ids.py`. Run `link_docs.py` and each affected step checker on the linked project. Verify pre-mechanics references, the completed links, and a dangling reference. Check the five documented frames; removing the registration guard must make the retired-frame case fail. Keep semantic guard verification scoped to this example.
- [x] Run `python3 -B -m unittest discover -s tests`. Acceptance requires successful exits for valid fixtures, expected diagnostics for negative cases, and no new warnings on the completed example beyond explicitly justified existing checker warnings.
