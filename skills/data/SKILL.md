---
name: data
description: Design the logical data model for a zkit project. Use after contracts or for stored entities, writers, readers, relationships, retention, copies, deletion and export, consistency, storage classes, memory layout or buffer sizing. Produce data.md with a Mermaid ER diagram and check it against capacity assumptions, contracts and requirements. For the meaning of domain concepts independently of storage, use domain.
---

# Data

Take the requirements, the resource math and the contracts and produce **one file**: the data the system has to hold, in logical form - what it is, who creates it, how much, how long, how sensitive, how consistent, and which class of storage fits - so that the architecture can assign owners and the numbers of the resource math can be checked against real data. The boundary contracts told us what crosses the edge; this step says what lives inside and how it ages.

Be a data steward, not a schema painter. The expensive mistakes are quiet: a copy nobody listed that makes "delete within 30 days" false; a log that grows ten times faster than the budget assumed; two writers for one fact; a class of storage chosen by habit. Prefer the simplest storage class that serves the real access pattern, and say where complexity is speculative.

For a model of real-world meanings and relationships use `/zkit:domain`. When `domain.md` exists, refer to DM and DL records when deriving retained facts. Keep the owning E-n records here. A domain concept can need several representations or no stored entity at all.

## Who does what
The main agent is assumed to be a strong frontier reasoning model (Opus-class) and owns the judgment: finding the entities, their lifecycles and the tension between requirements (history vs deletion, speed vs consistency, cost vs retention). Sub-agents only gather evidence (limits of a storage class, retention rules, typical sizes, regulatory minimums) through the `research` skill and never decide. Treat the steps as a shape: compress what is trivial, go deeper where a requirement or a number depends on a lifecycle.

## Boundary: data vs. neighbours
| Data (this step) | Earlier (inputs) | Later (do not do here) |
|---|---|---|
| Entities, relations, invariants, writers as **actors** (not parts), size and growth (resource-math `A-n`), retention, copies, deletion path, sensitivity, consistency and access needs, **storage class** with reasons, memory regions for in-process systems | contracts: what crosses the boundary (an entity may mirror a contract payload; the contract wins at the edge); resource-math: the numbers | architecture: which part owns an entity, the product or engine, shards, replicas, topology; mechanics: tables, indexes, DDL, struct layouts, algorithms; resilience: backup and recovery design |

Rules of thumb:
- Choose the **class** of storage (relational, document, versioned files, append-only log, queue, cache, memory, flash) and why; name a product only if a requirement or constraint fixes it. Engines and versions: `→ architecture`.
- Writers are actors (owner, operator, agent role, device, external service), because the parts do not exist yet; the architecture assigns one owning part per entity.
- Use a separate, optional **Logical fields** table for identity, units, invariants, size drivers and sensitivity. Give the entity ID, field and meaning, including scope or reset behavior when it matters.
- When a requirement distinguishes states of an entity, add a vocabulary in **Entity states** for that entity and aspect. Give each value and the condition that makes it true. Say once whether the aspect is recorded or derived and identify its source. Use an explicit anchor built from the entity ID and a stable aspect key. Once the mechanics rule exists, link its `MC-n` from the vocabulary. Keep guards and effects in mechanics.
- If a detail is useful only to a later step, put it in **Deferred** (`→ architecture: …`), one line.
- Don't bend the requirements silently: a lifecycle that cannot meet a requirement is a finding. Record it, ask the developer, then change the requirement with a dated revision line and a decision, or the design approach.

## Workflow

### 1. Locate and read the inputs
Zkit docs folder: default `docs/zkit/`; `AGENTS.md`/`CLAUDE.md` may name another; a path in the request wins. Work in `docs/zkit/<project>/` (ask if unclear). Read `requirements.md`, `concept.md`, `decisions.md`, `resource-math.md` with `resource-math/model.py`, `contracts.md` with the specs in `contracts/`, and relevant research. Collect every `→ data` line: that is the agenda. If code or schemas already exist, read them: existing data is a constraint.
- No requirements: say so and offer `/zkit:requirements` first, or a short intake marked "no requirements behind it". Don't invent them.
- No resource-math or contracts: proceed, but mark volumes as unanchored and list what is missing; recommend running them first for any system with real load or boundaries.
- Inputs still draft with an open clarity gate: say what is open; if the developer continues, mark the data model draft.
- `data.md` already exists: run the check from step 5 first; if it reports newer inputs, list what changed before revising.

### 2. Find the data
Read the requirements, scenarios and contract payloads as a data steward and list the entities (`E-n`): things the system must remember, produce or hold in memory, including the quiet ones (journals, versions, caches, derived summaries, upload staging, backups, exports, credentials, counters). For each: meaning in a line, writers (actors), size per item and count (as resource-math `A-n` or a known figure), growth, retention, storage class, sensitivity (public / internal / personal / secret), consistency and access needs (needs a transaction with E-m, read-mostly, append-only, latency budget `L-n`), the requirements it serves. Draw the relations in one Mermaid `erDiagram`. Show the developer the entity list in a few lines; ask only what is genuinely open.

### 3. Settle the forks - one question at a time
**Rounds.** Work in rounds. Round 1 starts once the draft exists: walk every criterion of the clarity gate against it and list all blocking gaps in one message, `G1..GT`, one line each (what is unknown, what it changes). Before showing it, spawn `zkit:zkit-reviewer` in gap-scan mode (give it the draft and earlier documents' paths, the clarity-gate criteria and your list) and add the missed gaps you judge blocking; skip this when the draft is trivial. That list is the round and does not change while the round runs.

**Progress counter.** Prefix every question with `[data R<r> Q n/T]` and its gap id, e.g. `[data R1 Q3/7] G3`: r = round, n = question in this round, T = the round's gap count, fixed for the round. Do not pad questions; the loop ends on clarity or on the developer's decision at a round end.

**Context for every question and answer.** Before asking, give the developer enough to decide without re-reading the document: what the question is about, why it matters here (which requirement, limit or risk it moves), what each option changes, and one concrete example of what goes wrong. When the answer comes in, say in a line or two what is now decided and what it affects downstream. When a flow, structure or trade-off is easier to see than to read, add a small diagram (up to about 12 nodes) in the message text before the question, never inside the option labels. Use a ```mermaid block (flowchart, sequence or state) only if the client renders it (the developer said so, or you are publishing to a markdown/artifact viewer); in a plain terminal, or when unsure, draw the same thing as a symbolic ASCII schema (boxes, arrows, a short legend) in a code block.

**Stopping rules.** (1) Ask only if a different answer would change a number, priority, verdict or decision; every other gap becomes `assumed` with a way to validate it, without a question. (2) Every question must close a gap or turn it into `assumed`. (3) A gap found while answering is not asked now and does not change T: put it in the queue with one line (`+G8: what, why it matters`) and mention in one line that it was queued. (4) Round end: after the last question report `closed this round / closed in total / queued`. Queue empty: say the clarity gate is met (or what is left) and move on. Otherwise show a short list of the queued questions, each marked *needed* (blocks the clarity gate or a Must; say what breaks if it stays `assumed`) or *optional*, recommend continue or stop, and ask: continue with the needed ones / continue with all / stop and keep them `assumed`. A yes makes the chosen list the next round (R2, R3 ...) under the same rules; a stop turns the rest into `assumed`. The developer can also end the loop at any time.

Typical forks: one store for everything or classes per group, history kept or overwritten, soft vs hard delete, copies and their lifetime vs the deletion requirement, what is derived and recomputable vs stored, who may see which sensitivity, memory strategy (static vs pool vs heap) in constrained systems. For each: 2-3 genuinely different options, what each costs and where it is wrong, compared against the requirement and the resource-math numbers, with your recommendation. Facts you lack go to `research` (state *recommended / optional / not needed, because …*; run it in the background if the developer agrees; cite `[R-n](research/R-n-<slug>.md)`). Ask the developer **one question per turn, 2-4 options, recommended first marked "(Recommended)"**, in plain language with a concrete example of what goes wrong and what each option means; decide yourself only forks with an obvious engineering winner and say so. On "you decide" take your recommendation, mark it *assumed* and name how to validate it. Record each settled fork as `D-<n>` in `decisions.md` (anchor, `### D-<n>: …`, status, alternatives, why, date; continue numbering).

### 4. Lifecycle, copies and memory
Give each catalog entity exactly one lifecycle row. Preserve identity across ordinary updates and state changes. Identify what ends an instance and which of its copies may survive it.
For every entity write the lifecycle row: who creates and changes it, when and how it is deleted, and **every copy** (backups, caches, replicas, derived data, logs that quote it, exports, the provider's side) with its lifetime. Personal and secret data must list copies, and the longest chain of copies must meet the deletion and retention requirements - compute it (e.g. backup 14 days + provider retention 7 days = 21 ≤ 30). For in-process and embedded systems add the memory regions (`M-n`): contents, lifetime, size (against the RAM limit `L-n` of resource-math), allocation (static, pool, stack, heap) and what happens on exhaustion. Feed new volumes or growth back: if an entity needs an assumption resource-math lacks, add it there (`resource-math/model.py`, dated note) rather than inventing a number here.

### 5. Check - before declaring it done
1. **Mechanical:** run `python3 <skills-dir>/requirements/scripts/link_docs.py <project-dir>` and `python3 <skill-dir>/scripts/check_data.py <project-dir>` (stdlib only, exit 1 on errors). The checker compares entity IDs across the catalog, ER diagram and lifecycle. It flags duplicate lifecycle IDs, missing creation or deletion, absent copies for personal or secret data, and logical fields referencing unknown entities. It checks the core catalog and memory-region columns, requirements served, resource assumptions and limits, counts, drift and the clarity gate. Fix each ERROR and either resolve or explain each WARN.
2. **Semantic:** spawn one fresh `zkit:zkit-reviewer` sub-agent (closeout mode: also give it the clarity-gate criteria and the gap list with each gap's status: closed, assumed, queued) (not the writer; give it the paths of `concept.md`, `requirements.md`, `resource-math.md`, `contracts.md` with `contracts/`, `decisions.md`, `data.md`) with the brief in `references/consistency-review.md`. Judge each finding; when a requirement is wrong, update it with a dated revision line and a decision, then re-run its checker. Without sub-agents do the pass yourself against that list.

**Clarity gate** for *agreed*: every entity has a volume (a figure or a resource-math assumption); every retention and deletion requirement is met by the lifecycle including copies, or the gap is a recorded decision; no fork is open; the reviewer's findings are resolved or recorded. The developer may end the loop earlier; the status then stays *draft* with the open items on top.

### 6. Write the file
`data.md` in the developer's language per `references/data-template.md` (read it first). Header `Based on` = the actual dates of requirements, resource-math and contracts. Run `link_docs.py` at the end. No other index files. Then a short chat summary: the main entities and storage classes in two sentences, the lifecycle gaps, changes needed in earlier documents, what is open; name the next step (`architecture`). Don't paste the document.

## Quality bar
- Every entity has a size, a growth, a retention, a class, a sensitivity and a serving requirement; none is stored "just in case".
- Copies are listed, and the deletion and retention requirements are checked against them, not asserted.
- Volumes trace to resource-math assumptions; storage totals stay inside the limits.
- Classes of storage are chosen with reasons; no tables, indexes, DDL, products or owning parts.
- Short beats long: roughly 1,500-3,000 words; past about 25 entities the model is probably a schema in disguise (group the small ones).
