# Domain model format

One optional `domain.md` per project. Write a focused slice if asked. Use the project's language and keep unrelated sections on revision. Mark a new model draft. Mark agreed only on explicit approval of the model, independently of other documents.

## Example

# Greenhouse monitoring

> **Status:** draft · **Based on:** workshop example

The operator needs to distinguish an old sensor message from a new measurement after the same device reconnects. Radio transport is outside this model.

## Concepts

| ID | Concept | Meaning | Identity and lifetime | Status | Basis |
|---|---|---|---|---|---|
| DM-1 | Sensor | Physical probe | Same serial across reconnects, until retired | Confirmed | Operator interview |
| DM-2 | Registration | One period of participation | Fresh at each enrolment, ends at replacement | Confirmed | Operator interview |
| DM-3 | Reading | Temperature observation | Sequence within one registration, may arrive late | Assumed | Verify sequence reset with the supplier |

## Relations

| ID | From | Relation | To | Views | Status | Basis |
|---|---|---|---|---|---|---|
| DL-1 | DM-1 | has at most one current | DM-2 | structural, temporal | Confirmed | Operator interview |
| DL-2 | DM-3 | belongs to one | DM-2 | temporal, informational | Assumed | Check a delayed observation after reconnection |
| DL-3 | DM-3 | provides evidence about | DM-1 | informational | Derived | DL-1 and DL-2 identify the reporting probe |

## Invariants and scenarios

**Derived from DL-1 and DL-2.** An observation attributed to a previous registration cannot replace the current reading. The serial alone cannot distinguish the two periods.

| Before | Event | After | Evidence and uncertainty |
|---|---|---|---|
| Sensor joins | First observation arrives | Display shows the reading | Check the supplier's registration reference |
| Same sensor rejoins and reports | A higher sequence from the previous registration arrives | Current reading survives | Displaying the older reading would violate the rule |

**Open.** How does an offline observer learn that registration changed? Verify with a delayed message. Hand the observable display rule to requirements, and defer ordering algorithms to mechanics.

---

## Authoring rules

The example ends above. The script appends the views heading and diagrams in a managed block. Keep authored text outside that block. For each catalog use a pipe table, ID first. Use the English headers above or these Russian headers:

- `ID | Понятие | Значение | Идентичность и срок жизни | Статус | Основание`
- `ID | От | Связь | К | Проекции | Статус | Основание`

Use plain names, verb phrases and bare endpoint IDs. A role, event, state or fact can be a concept if it has independent meaning. Keep units, identity scope, boundaries, cardinality and change conditions explicit where relevant. Include a source, derivation, or question to resolve in Basis. Cite project IDs only when they exist. Never reuse IDs. In another document use ordinary links such as `[DM-1](domain.md#DM-1)`.

Use the same status vocabulary for statements in prose.

| Status | Meaning |
|---|---|
| Confirmed / Подтверждено | Cite a current decision or the specific explicit confirmation. |
| Derived / Выведено | Explain the inference and name its premises. It still depends on their validity. |
| Assumed / Допущение | State a falsifiable assumption and how to check it. |
| Proposed / Предложено | A possible addition. Explain what fails without it. |
| Open / Открыто | Name the outstanding question and what the answer changes. |
| Conflicting / Противоречие | Cite both claims and the case where they disagree. |

List one or more views per relation, separated by commas. Pick the useful ones, without filling quotas. The diagram of each view uses the same IDs. A dotted arrow flags a tentative or disputed relationship.

| View | Question |
|---|---|
| structural / структурная | What exists, contains or relates to what? |
| organisational / организационная | Who participates, owns or remains accountable? |
| economic / экономическая | What creates, transfers or ends a cost or obligation? |
| temporal / временная | What starts, changes, replaces or outlives what? |
| governance / управленческая | Who may decide, act, delegate or take over? |
| informational / информационная | Who knows what, and what counts as evidence? |

Keep the walkthrough separate from the generated views. For example, a device can be physically removed while still registered. Compare the structural and temporal views at the same instant before declaring a contradiction.
