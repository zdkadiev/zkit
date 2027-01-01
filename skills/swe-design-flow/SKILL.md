---
name: swe-design-flow
description: Start, resume or inspect a zkit project. Handle explicit chat-only profile controls and «подключи мой профиль zkit». Locate the next design stage, flag consequential unresolved assumptions, check project documents or browse diagrams. Use for "где остановились", "продолжим проект" or a new project. Route desired futures to vision, exploration to think, a deliberate critique to challenge, parallel design alternatives to arena, code boundaries to clean-architecture, component collaboration and variation to gof-patterns, code quality and refactoring to clean-code, tests of assumptions to experiment, changeability to evolution, simulated trials to simulation and design-to-verification skills to verification.
---

# Flow

For `/zkit:swe-design-flow profile on`, `profile off`, `profile status` or an explicit equivalent, follow [conversation preferences](references/profile.md) before routing. Default off in each new chat. A profile discussion alone leaves it off. If activation or deactivation is the only request, answer it and stop without inspecting the project.

## Choose the action before running tools

Honour the requested output and limits first. These helpers work with a pasted scenario. Route before project setup, link refresh or stage checks. Pass existing evidence, prior choices, execution limits and any save request. Return after the requested work. No helper is a prerequisite.

- For a standalone software design, implementation or code review question about responsibilities, layers, interfaces or coupling, use [`/zkit:clean-architecture`](../clean-architecture/SKILL.md). A request for a zkit stage document stays with the owning stage. A code question alone leaves the step counter unchanged.
- For a concrete choice about how software components collaborate, vary or get created, use [`/zkit:gof-patterns`](../gof-patterns/SKILL.md) even when no pattern is named. Examples include adding a provider across several switches, deciding who controls transitions or removing a redundant wrapper. A stage request stays with its owner.
- For a developer learning an implementation or asking to test their own understanding of a change, use [`/zkit:understanding`](../understanding/SKILL.md). Keep the session interactive and separate from code review and product verification.
- For local code design, development, refactoring or review involving readability, behavior, errors, tests or shared state, use [`/zkit:clean-code`](../clean-code/SKILL.md). Work directly on the supplied question or code. Combine perspectives only where the decision needs them. Keep advice and review read-only.
- For a request to restate the developer's goal or problem in your own words before work, or an ambiguous request where confirming a shared reading comes first, use [`/zkit:in-your-own-words`](../in-your-own-words/SKILL.md). Restate and stop for confirmation. No project, document or stage change; open-ended discussion goes to `/zkit:think`.
- For a request to generate and compare several complete design alternatives for one open question in parallel, or «арена», «сравни варианты дизайна», use [`/zkit:arena`](../arena/SKILL.md). Frame the brief and rubric before spawning candidates; return the synthesized design with its synthesis note. Stop before checks or stage edits; a critique of a single design stays with `/zkit:challenge`.
- For a request to compile the design into a project-local verification skill (`verify-<app>`) that launches the app, drives features like a user and captures evidence, or to audit that skill as the app changes (`maintain`), use [`/zkit:verification`](../verification/SKILL.md). It writes only the verification skill's directory and leaves stage documents, decisions and the step counter unchanged. A single discriminating test stays with `/zkit:experiment`.
- Use `/zkit:experiment` for designing a test, including planning a simulated comparison, a requested local experiment or interpretation of trial evidence. A request for existing external evidence goes to `/zkit:research`.
- For the ability to change structure, authority, goals or the amendment process, use `/zkit:evolution`. Restoring agreed behaviour after faults belongs to resilience.
- A simulated run, replay or setup of the simulation runner goes to `/zkit:simulation`. For a combined request, frame the change with evolution or the comparison with experiment as needed, then simulate only within the requested mode. A plan or hypothetical question never implies a live call.

For a request to describe a desired future, articulate a shared purpose, or inspect or link a vision, use `/zkit:vision` before looking for a project or running scripts. Pass the developer's words and requested output. Stop after the discussion unless they explicitly request a handoff. A critique of a vision goes to `/zkit:challenge`.

For an explicit critique of the justification for a project, choice or assumption, route directly to `/zkit:challenge`. For a request to strip a design down while preserving its guarantees, use `/zkit:challenge simplify`. Pass the scope, constraints and any request to save. Stop before checks or document edits, even when a stage is overdue. A completeness or consistency check stays with the owning step.

For a request to create, revise or project a domain model, use `/zkit:domain`. A request to inspect that model stays read-only. Domain works independently at any point, without advancing or resetting the step counter.

For open-ended conversation about a model or alternative ("давай подумаем"), hand the question and any project context to `/zkit:think` immediately. Stop here, even if a stage is overdue. No project or formal step is needed. A request to create or revise a concept goes to `/zkit:concepting`. Use the browsing instructions for requested views and the workflow below for progress.

The router for zkit (`/zkit:swe-design-flow`). It owns no design logic: each step's skill does its own work and interviews. For design navigation, follow the reader workflow below. For stage progression it answers **"where is this project, and what is the next step?"** and then hands over, so the developer never has to remember the order or run the checks by hand.

## Continue the right work

For «далее», «давай» and similar replies, recover the last unambiguous proposal and its scope from this conversation. Continue that action. If materially different choices remain, ask just the question that separates them. Keep declined or deferred trials deferred until requested or new evidence matters. A document's existence, a clean check or agreement to explore cannot approve an implementation, budget or external action.

If the developer reopens a premise, use `think` to explore it without advancing the stage. Carry the prior question and any evidence. When resuming, mention only the consequences for the current choice, the latest relevant observation and what is still open. Follow an existing saved result when available. If chat history is missing, distinguish what can be reconstructed from current sources. Do not invent the prior conversation or start another interview just to reconstruct it.

## The order
`concepting` → `requirements` → `resource-math` → `ux` (optional) → `contracts` → `data` → `architecture` → `mechanics` → `resilience` → `roadmap`

`vision`, `think`, `domain`, `challenge`, `arena`, `research`, `experiment`, `evolution`, `simulation`, `verification`, `clean-architecture`, `gof-patterns`, `clean-code`, `in-your-own-words` and `understanding` are available independently at any point.

| Step | File in `docs/zkit/<project>/` |
|---|---|
| concepting | `concept.md` |
| requirements | `requirements.md` |
| resource-math | `resource-math.md` + `resource-math/model.py` |
| ux (optional) | `ux.md`, or a decision `D-n: ux: not applicable - <reason>` |
| contracts | `contracts.md` + `contracts/` |
| data | `data.md` |
| architecture | `architecture.md` |
| mechanics | `mechanics.md` + `mechanics/model_*.py` |
| resilience | `resilience.md` + `resilience/model.py` |
| roadmap | `roadmap.md` + `roadmap/epics/` (an `epic.md` per epic, a file per task) |

## Project layout

A shared `docs/zkit/vision.md` may sit above projects. Only explicitly linked projects refer to it. See the [vision guide](../vision/references/vision-format.md). It never counts as a project, a stage or a blocker. If a status request finds only a vision, describe it as such. Start a project only on request.
One layout for every step, so a project folder stays readable at 200+ files. The step documents, optional `domain.md` and `decisions.md` live in the project root; everything else sits in a folder:

```
docs/zkit/<project>/
  concept.md  domain.md (optional)  requirements.md  resource-math.md  ux.md  contracts.md  data.md
  architecture.md  mechanics.md  resilience.md  roadmap.md  decisions.md

  resource-math/   model.py
  contracts/       X-n / I-n files, schemas/
  mechanics/       model_*.py, supporting files
  resilience/      model.py
  roadmap/         epics/EP-n-<slug>/epic.md, epics/EP-n-<slug>/tasks/TK-n-<slug>.md
  diagrams/        *.mmd, generated DESIGN.md and optional design.c4
  research/        R-n-<slug>.md, and R-n-<slug>/ next to it for that report's probes, measurements and raw data
  checks/<helper>/ optional experiment, evolution and simulation reports and supporting files
  checks/<step>/   reviewer tables, checker output and verification scripts worth keeping (review-<date>.md, ...)
  appendix/        anything outside the chain (scenarios, imported pre-zkit material); its header names the step it supports
```
- A step's other files go in the folder with the step's name (`resource-math.md` + `resource-math/`).
- Evidence sits next to its report: `research/R-5-<slug>.md` + `research/R-5-<slug>/`. No top-level `measurements/` or `reference/`.
- Ids in file names are written like in the documents (`X-1-cli.md`, `TK-1-<slug>.md`).
- A step document is a summary plus tables, near its target length (see the step's template); detail goes into the step's folder.
- `scripts/layout.py <project-dir>` warns about root entries outside this list and documents over twice their target; `--migrate` shows (and with `--apply` does) the mechanical moves of an older project: models into their step folder, `validation/<step>-*` into `checks/<step>/`.

## Browse a design

When a developer wants the inventory or wants to drill down from a diagram, find the project as in step 1 and use its current stage documents. A partial design is browsable. Explain any missing inputs in the developer's language.

1. For a question, inspect the relevant sources without publishing anything. Read reported workload and capacity in context. To see the inventory, run `python3 -B <zkit>/skills/swe-design-flow/scripts/design_inventory.py <project-dir> --stdout`. Links there are relative to the project. Omit a missing source anchor from the answer and cite the file and row instead. For interactive drill-down use the local preview below, which adds anchors only to a temporary snapshot.
2. Only when asked to publish or refresh project artifacts, run `python3 -B <zkit>/skills/requirements/scripts/link_docs.py <project-dir> --anchors-only`, then `python3 -B <zkit>/skills/swe-design-flow/scripts/design_inventory.py <project-dir>`. Open `diagrams/DESIGN.md`. Recompute resource figures with the resource-math checker and `--update` only for an authorised refresh.
3. For a complete local drill-down, run `python3 <zkit>/skills/swe-design-flow/scripts/design_preview.py <project-dir>` and share the printed loopback URL. The preview uses Pandoc for source records and LikeC4 for architecture navigation. A domain model without architecture parts or external boundaries opens directly from the snapshot without LikeC4. Mermaid CLI renders the domain views when available. Its search page (`/search.html`) suggests record IDs and documents as you type and lists matches in linked tables. See the [preview reference](references/design-preview.md). When only a portable model is requested, use `python3 <zkit>/skills/swe-design-flow/scripts/design_views.py <project-dir>` to generate `diagrams/design.c4`. For a hosted document set, pass `--docs-base <URL-of-the-project-document-directory>/` to target the same revision. A link to the Markdown inventory next to a Mermaid diagram also works in a Git viewer.
4. Show structure at the context and part levels. Include sequence views for meaningful ordered scenarios. Use the data-stage ER diagram to explain cardinality, and the mechanics transition table or a derived state diagram to show guards, effects and the end of an instance. Link the authoritative records beside the diagram. Regenerate requested views after editing their sources. In terminal chat use a small ASCII sketch or a simple `flowchart TD` with rectangular nodes and one-way arrows. Keep richer diagrams and adjacent source links in the published documents.

## Workflow
1. **Find the project.** List `docs/zkit/*/`. One project → use it. Several → ask which (one question). For a new project request start `concepting` with the idea. Use a short kebab-case name, asking only if unclear. For advice from a supplied project snapshot, use that evidence and identify it as such. If a status request has neither documents nor a snapshot, report that and stop.
2. **Read the state.** For each file in the table: missing / `Status: draft` / `Status: agreed` (the line in the header, also `Статус`, `черновик` or `согласовано`). Also note the `Based on:` dates: a document older than the one it is based on is **stale**.
   - If the next decision depends on an ambiguous term, identity, scope or conflicting rules, name the concrete case and suggest `/zkit:domain` once. Respect a deferral. No missing or draft domain model blocks a stage. When one exists, follow its sources and flag any stale claims that matter. Don't start a modelling session on a progress request.
3. **Separate document progress from the next useful action.** Before running scripts, check whether a consequential choice still rests on missing evidence. Read the concept verdict (especially `Validate first`), relevant preconditions (`P-n`), active decisions, research and any later results. A draft, a high Must count or a historical verdict alone is insufficient. A clean checker result also cannot establish that an experiment passed.
   - Before an expensive or hard-to-reverse commitment, you may offer `/zkit:challenge` once if an untested premise could change the choice. Name that premise. Combine the offer with any related validation suggestion. Only run it on request. Respect a deferral and keep the normal handoff available. Challenge is optional and never affects the step counter.
   - If a small check could change the approach, show the step counter, next document, the unresolved assumption with its source, and the decision at stake. Propose one short check and the observable result that would favour each path. Offer to check now, defer it, or continue under the assumption. Leave the choice to the developer. Pause the automatic handoff for that choice. Skip the offer if already answered or explicitly told to proceed, unless new evidence changes the risk.
   - If they choose to explore the question, use `/zkit:think`. For an accepted check, carry the exact scope to the appropriate helper above. A request to continue designing is not permission to run a pending check. After a check, report what it actually establishes. Continuing leaves the precondition unresolved. Keep independent work moving without assuming the entire approach is proven.
   - For status or advice alone, stop with a read-only summary including the step counter and next document. A request to continue advances to the checks and handoff once any choice above is settled.
4. **Run the checks** that exist. Use `python3 -B <zkit>/skills/requirements/scripts/link_docs.py docs/zkit/<project> --check` and the step's own `check_<step>.py <project>` for every document present. This checks the proposed references without saving them. During an authorised document update, omit `--check` to publish the link refresh. Stop on errors and inspect the named source. An ID error leaves all files untouched. Do not retry with a different write mode to bypass errors. Stage checkers for resource math, data, mechanics and resilience can execute project Python. Read the models before running them, and avoid running untrusted inputs. `link_docs.py` also verifies ids against the registry `IDS` in `swe-design-flow/scripts/ids.py`, which every `check_<step>.py` imports too (one owner document per prefix: `DM`/`DL` domain, `FR`/`NFR`/`C`/`P`/`Q` requirements, `A`/`L` resource-math, `U`/`J` ux, `X` contracts, `E`/`M` data, `B`/`I`/`S`/`DC` architecture, `MC` mechanics, `F`/`T`/`O`/`DR`/`RA`/`RL` resilience, `PH`/`G`/`EP`/`TK` roadmap, `D` decisions, `R` research): every cited id must be defined by its owner, every `P-n` should be planned in the roadmap, and local lists (findings, gaps) are numbered plainly, never with an id-like label; it exits 1 on errors. For a project written before the registry (zkit < 0.2.7) offer `link_docs.py <project> --fix-ids --check` followed by `--fix-ids` only for an approved change: it renames the old Cyrillic conflict labels `К-n` to `Q-n` everywhere; the remaining errors (local lists numbered with a registry prefix, ids cited but never defined) need a decision per item, so list them for the developer instead of fixing silently. An old roadmap schedule block is a WARN: `check_roadmap.py --update` refreshes it. Also `python3 <zkit>/skills/swe-design-flow/scripts/layout.py docs/zkit/<project>`: report its WARNs and offer `--migrate` for an older project (apply only with the developer's yes). Report ERRORs; do not fix other steps' content here.
   - For an existing `domain.md`, run `python3 <zkit>/skills/domain/scripts/check_domain.py <project-dir>` during verification. Surface findings separately. Let the developer choose whether to revise the domain model. Keep the ten steps unchanged.
5. **Say where we are** in at most five lines, starting with a step counter `Step k/10` (k is the position of the earliest missing, draft or stale document in the order above). Report the count of agreed documents separately. A current `ux: not applicable` decision counts as complete only when `ux.md` is absent. Ignore superseded decisions and examples. If every step is agreed and current, report completion and stop. Include done steps, the first step that is missing/draft/stale, and why it is the next one. Skipped steps are allowed only if the developer says so; record that as a decision `D-n`. `ux` is the exception: it is optional by design, so after `resource-math` hand over to it, and its skill records `ux: not applicable` itself when the system has no human-facing surface.
6. **Hand over.** Start the next step's skill with the project name using the host's supported skill mechanism. When that skill finishes, return here for step 2 only if the developer wants to keep going; do not auto-run several steps in a row, because every step needs the developer's answers.

## Rules
- A stale or draft earlier document comes before a new step: later steps inherit its errors.
- If a later step's finding contradicts an earlier document, the earlier step's skill fixes it (living documents: dated "Правка" line + `D-n`), not this one.
- Never write step documents yourself and never duplicate a step's method here.
