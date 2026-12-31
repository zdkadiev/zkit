---
name: roadmap
description: Turn a zkit design into risk-first phases, gates, epics, tasks and a schedule. Use for release planning, task breakdown, estimates, parallel capacity, «что делать в первую очередь» or the stage after resilience. Use swe-design-flow to resume a project and experiment to design a trial.
---

# Roadmap

New chats start with the profile off. For explicit profile requests, follow [conversation preferences](../swe-design-flow/references/profile.md) within the user’s chosen scope.

Take everything the chain produced and turn it into **a plan someone can execute**: which risks to retire first, what the smallest working slice is, how the rest grows, which tasks to do next, how long it takes for the one person doing it, and what to cut if it does not fit. The earlier steps said what to build, how much it costs, how it is structured and how it fails; this step says *in what order, by when, and what proves each step is done*.

Be a sober planner, not a Gantt painter. The usual lies are quiet: a plan that builds infrastructure for months before it learns the unit economics do not work; estimates without ranges; "Must" scope that exceeds the hours available by a factor of four. So put the things that can kill the project first, give every task a range and an acceptance test, let a script do the calendar arithmetic, and make the gates carry real decisions.

## Who does what
The main agent is assumed to be a strong frontier reasoning model (Opus-class) and owns the judgment: choosing the phases, slicing the work, estimating ranges, deciding what the gates decide, recommending the cuts. Sub-agents only gather evidence (typical effort for a technology, lead times, provider approval times) through the `research` skill, and never decide. Treat the steps as a shape: compress what is obvious, go deep where an estimate or a dependency decides the date.

## Boundary: roadmap vs. neighbours
| Earlier steps (inputs) | Roadmap (this step) | Beyond (do not do here) |
|---|---|---|
| requirements (priorities, constraints, the developer's capacity); resource-math (cost and hour estimates, spikes); contracts; data; architecture (assumptions with validations); mechanics (models, formats); resilience (drills, residual risks, gates) | Phases `PH-n`, gates `G-n`, epics `EP-n` and tasks `TK-n` (tables in `roadmap.md` plus one file per epic and per task in `roadmap/epics/`) with hour ranges, dependencies, waits, acceptance criteria, the computed schedule, cut options, risks of the plan | implementation itself; code, tickets in a tracker (tasks can be exported by hand or by an agent later); re-design of earlier steps (if the plan exposes a problem, it goes back as a finding) |

Rules of thumb:
- **Risk first.** Phase 0 holds what can kill or reshape the project: spikes, measurements, drills and validations deferred by earlier steps (`→ roadmap` lines, assumptions with a named validation, `DR-n`, failing limits, accepted residual risks). Its gate decides *continue / change the design / stop* by criteria taken from requirements and limits, not by feeling.
- **Then a thin slice**: one scenario end to end through the real structure, as small as possible, proving the architecture works. **Then increments** in requirement priority order (Must before Should), each ending in a gate or a release.
- **Divide and conquer.** Split what must be done into epics (a coherent outcome) and each epic into small logical tasks with clear boundaries: one reason to exist, one acceptance test, no two tasks owning the same work, split along the seams of the architecture and the proof work (a contract, an entity, a mechanism, a drill), not by layers of effort (design / code / test). A task is described in full in its own file (`references/task-template.md`) so that a developer or an agent can start it without asking.
- **Rolling detail.** Task files (4-16 hours, one acceptance test each) only up to the next gates; later phases are epics with `epic.md` and best / expected / worst hours, no tasks yet. After a gate, the skill runs again and splits the next phase into tasks.
- **Estimates are ranges** (best ≤ expected ≤ worst, in hours) with the planner's reasons in the task or the epic; where an earlier step already estimated (resource-math builder hours), use it and reconcile.
- **The calendar is computed.** The capacity table (hours per week per worker and the number of workers - developers or agents - in each scenario, deadline in weeks if there is one) plus dependencies, external waits and gates give the schedule; the script does the arithmetic. It runs every task whose dependencies are done on the first free worker, overlaps external waits with other work, and starts nothing of a later phase before a gated phase is finished.
- **Parallel where possible.** A `Depends` entry only for a real input (an artifact, a measurement, an interface the task consumes), never for ordering by habit: every needless dependency serialises the plan. With more than one worker, read the lanes and the critical path in the schedule block; if one lane carries the critical path while others idle, split the long task or move work off the chain. A plan that misses the deadline in the expected scenario needs cuts or a decision, not a sentence.
- A task is **done** when its acceptance criterion holds: a measurement within a limit, a drill passed, a model run, a scenario walked, a contract test green. If it cannot be checked, rewrite it.
- If a detail is useful only for later re-planning, put it in **Deferred**, one line.
- Don't bend earlier documents silently. If the plan exposes an impossible requirement or a missing step, record it as a finding, ask the developer, and revise the earlier document with a dated revision line and a decision.

## Workflow

### 1. Locate and read the inputs
Zkit docs folder: default `docs/zkit/`; `AGENTS.md`/`CLAUDE.md` may name another; a path in the request wins. Work in `docs/zkit/<project>/` (ask if unclear). Read every document that exists: `concept.md`, `requirements.md`, `resource-math.md` with `resource-math/model.py`, `ux.md` if present, `contracts.md`, `data.md`, `architecture.md`, `mechanics.md` with `mechanics/`, `resilience.md` with `resilience/model.py`, `decisions.md`, research. Collect every `→ roadmap` line, every assumption with a validation, every drill `DR-n`, every spike named anywhere, every limit that fails in the worst scenario, every accepted residual risk: that is the backlog of *proof work*. Collect the capacity and constraints the developer stated (hours per week, deadline, budget, team).
- No requirements or architecture: say so and offer the missing step first, or a short intake marked "no requirements/architecture behind it". Don't invent them.
- Earlier steps missing (no resource-math, mechanics or resilience): proceed only if the developer wants to, mark the roadmap draft, and list the proof work that is therefore unknown.
- Inputs still draft with an open clarity gate: say what is open; if the developer continues, mark the roadmap draft.
- `roadmap.md` already exists: run the check from step 6 first; if it reports newer inputs or a stale schedule, list what changed before revising. After a gate passes or fails, update: mark done tasks, re-detail the next phase, keep ids.

### 2. Frame the plan
Capacity (hours per week best / expected / worst, workers, deadline), the scope in priority order, the nearest hard question per gate. Show the developer in a few lines and ask what is genuinely open (capacity and deadline are usually the open ones): one question per turn.

### 3. Settle the forks - one question at a time
For a formal interview, follow the shared [rounds and stopping rules](../swe-design-flow/references/interview.md) with the criteria below. Ask one consequential question at a time. For exploration or advice alone, stay in chat without writing or starting a round.

Typical forks: what goes into the thin slice, whether to buy time with scope (cut Should, shrink the first release) or with calendar (extend the deadline), pilot size, order of risky spikes, build vs. adopt when a spike disappoints, whom to show the slice. For each: 2-3 genuinely different options, what each costs in hours and risk, compared against the schedule, with your recommendation. Facts you lack go to `research` (state *recommended / optional / not needed, because …*). Ask the developer **one question per turn, 2-4 options, recommended first marked "(Recommended)"**, in plain language with a concrete example of what changes in the plan; decide yourself only forks with an obvious winner and say so. On "you decide" take your recommendation, mark it *assumed*. Record settled forks as `D-<n>` in `decisions.md`.

### 4. Build phases, gates and items
Phase 0: the proof work, ordered by (how much the answer can change the plan) × (cheapness), each as a task with a real acceptance criterion. Gate `G-0`: criteria (limits and requirements to meet, drills passed) and **the rule for each outcome** (continue / change the design in a named way / stop). Phase 1: the thin slice. Later phases: increments as epics. Every Must requirement and every drill is served by at least one task or epic. Put external waits (provider approval, hardware lead time) in the *Wait* column so they overlap with work. Group the work into epics, then split each near epic into tasks of 4-16 expected hours; split larger ones. Check each split: could a stranger take this task alone, do it from its file, and prove it is done? If two tasks overlap or one cannot be checked alone, redraw the boundary. Acceptance criteria and gate checks that need the running system are proved through the project-local verification skill (`/zkit:verification`), which compiles the requirements, scenarios, mechanics checks and drills into `verify-<app>`.

### 5. Compute and cut
Write the capacity table, then run `python3 <skill-dir>/scripts/check_roadmap.py <project-dir> --update` to fill the schedule block. Read it as a skeptic: which phase eats the hours, which scenario misses the deadline, where the critical path runs, and in the generated Mermaid graph which branches run side by side and which lane (colour) carries the critical path. If the expected scenario misses the deadline, stop and work with the developer, one question per turn: cut scope (name the Should items and hours saved), shorten the first release, add capacity, move the deadline, or accept it with a `D-<n>` naming the consequence. Write the options in the *Cuts* section either way. When an authorised decision accepts a delay, cite it on its own line as `Accepted delay: D-n`. The schedule still reports the missed deadline.

### 6. Check - before declaring it done
1. **Mechanical:** `python3 <skills-dir>/requirements/scripts/link_docs.py <project-dir>`, then `python3 <skill-dir>/scripts/check_roadmap.py <project-dir>` (stdlib only; exit 1 on errors). It checks: ids unique; every item has hours (best ≤ expected ≤ worst), a phase, existing dependencies without cycles, tasks have acceptance criteria; every task names an epic; every epic has `epic.md` and every task a file in its epic's folder, each with the required sections (an epic that has tasks is a container, its hours are the tasks'); gates have criteria and an outcome rule; the first phase holds proof work; every Must requirement and every resilience drill is planned; the schedule block is fresh and the expected scenario meets the deadline or has cuts or a decision; header counts; drift against all earlier documents; the `CLARITY` line; status *agreed* is refused while the gate is open. Fix every ERROR; for each WARN fix it or write one line saying why it stays.
2. **Semantic:** spawn one fresh `zkit:zkit-reviewer` sub-agent (closeout mode: also give it the clarity-gate criteria and the gap list with each gap's status: closed, assumed, queued) (not the writer; give it the paths of the project's documents) with the brief in `references/consistency-review.md`. Judge each finding; when an earlier document is wrong, revise it with a dated revision line and a decision, then re-run its checker. Without sub-agents do the pass yourself against that list.

**Clarity gate** for *agreed*: every Must requirement and drill planned; every epic and task has its file; every gate has criteria and outcome rules; the expected scenario meets the deadline or the miss is a recorded decision; the reviewer's findings are resolved or recorded. The developer may end the loop earlier; the status then stays *draft*.

### 7. Write the files
`roadmap.md` in the developer's language per `references/roadmap-template.md` (read it first); the schedule block is generated, never typed. Then one `epic.md` per epic and one task file per task under `roadmap/epics/EP-n-<slug>/` per `references/task-template.md` (read it first): full description, steps, boundaries, inputs, acceptance. Write them from the finished tables, so ids, epics and hours agree. Header `Based on` = the actual dates of the earlier documents. Run `link_docs.py` at the end. No other index files. Then a short chat summary: the verdict on time in one sentence, the phase 0 questions and the first gate, the cuts if needed, what the developer should do first on Monday; offer to detail the next phase after the gate. Don't paste the document.

## Quality bar
- The things that can kill the project are in phase 0 with acceptance criteria and a gate that decides.
- Every task has a range, dependencies, an acceptance criterion and a trace to a requirement, limit, drill or decision; every Must requirement and drill is planned.
- Every epic and task has its own file; tasks are small, logical and have clear boundaries (no overlap, doable and checkable alone).
- The calendar comes from the script, in three scenarios, against the real capacity and deadline; misses come with cuts.
- Detail is where the next work is; later phases are epics; no 200-row backlog nobody trusts.
- Short beats long: roughly 2,500-4,500 words; `roadmap.md` is the index with tables, the detail lives in the epic and task files.
