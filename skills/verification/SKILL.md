---
name: verification
description: Compile a zkit design into a project-local verification skill, verify-<app>, that launches the app, drives each user-facing feature like a user, captures evidence and keeps a feature map tied to FR/NFR, scenarios S-n, mechanics checks MC-n and drills DR-n; and maintain that skill as the app changes. Use for «верификация», «сделай verify-скилл», «как проверить, что работает», "create verification skill", "audit the verify skill" or after mechanics, resilience and roadmap. Use experiment for one discriminating test and mechanics for design-time checks.
---

# Verification

New chats start with the profile off. For explicit profile requests, follow [conversation preferences](../swe-design-flow/references/profile.md) within the user’s chosen scope.

Turn the design's promises into a reusable proof: a project-local skill `verify-<app>` (in the repo's skill folder, for example `.claude/skills/verify-<app>/`) that launches the real app, drives a feature the way a user does, captures evidence, and keeps a feature map tied to the design records. Work in the developer's language. Write the generated skill for the next agent that will read it cold, mid-task, not for a human.

The helper is independent of stage progress. It writes only the verification skill's directory; it never edits zkit stage documents, decisions or product code, and does not advance the step counter. A design record stays the owner of its promise; a product gap or design drift goes back to the developer and the owning stage.

## Modes

- `/zkit:verification` (default, build) — compile the design into `verify-<app>`: feature map, launch, doctor, drive, evidence, cleanup, then prove it once live.
- `/zkit:verification maintain` — audit an existing `verify-<app>` against source and the live app, triage drift, ship proven corrections or report clean/blocked.

## What the design gives the map

Read the project documents and compile; do not invent checks outside them.

- **`FR-n`** (requirements.md): the user-facing behavior to verify — feature entries, acceptance criterion and priority. Take Must first. **`NFR-n`** with `L-n` and `RL-n`: measurable checks with the threshold and how it was to be measured.
- **`S-n`** (architecture.md): the end-to-end journeys to drive — the main flow and the hard scenarios (restart mid-action, quota exhausted, hostile input, a part unavailable).
- **`MC-n`** (mechanics.md) and `mechanics/model_*.py`: executable checks to run beside the live drive, with the command and the invariant each proves. A mechanism with no live surface proves through its check.
- **`DR-n`** (resilience.md): drills — kill, restore, revoke, silence, escape attempts — with the success criterion and what failure looks like.
- **`X-n`** (contracts.md), **`E-n`** (data.md): entry inputs from contract examples; persisted side effects and end states to observe (rows, statuses, deletion).
- **`U-n`/`J-n`** (ux.md): surfaces and user journeys for the user-POV entry points.
- **`O-n`** (resilience.md): signals to capture or inspect for detecting the row.
- **`D-n`** (decisions.md): constraints the harness must not violate, for example no test-only endpoints.

Records with no user-observable or runnable proof are listed as not verifiable and why; they do not become features.

## Build: generate verify-<app>

### 1. Interview the repo, not the user

Answer from the codebase; ask only what you cannot observe:

- **Surface.** What a user actually touches: web UI, CLI/TUI, desktop, API, mobile, library? Pick the primary one and note the rest.
- **Run.** How the app starts locally (prefer the repo's own dev command); ports, env vars, seed data, auth.
- **Drive.** How an agent can interact programmatically. Existing harnesses first — Playwright/Cypress, expect scripts, PTY helpers, curl-able endpoints, a debug port; only then generic recipes (browser/CDP for web, tmux/PTY for CLI/TUI, plain HTTP for services).
- **Observe.** What evidence can be captured: screenshots, terminal transcripts, response bodies, logs, exit codes, DB state.
- **Isolate.** Can two instances run side by side (ports, data dirs, profiles)? If not, say so in the generated skill: refusing to double-drive a shared instance beats corrupting the developer's session.

If the app is not implemented or does not start yet, do not invent Launch and Drive sections: write the feature map and proof plan from the design, mark the skill as a draft, and state what is missing. A generated skill that was never executed live is a draft, not a deliverable.

If the checkout does not build or start as-is, fix that first or report precisely why not before generating. When an irrelevant missing asset blocks startup, the verification skill may create it, marked as verification scaffolding and removed in cleanup.

### 2. Write the skill

Write `<skills>/verify-<app>/SKILL.md` with frontmatter (`name: verify-<app>` and a description naming the app, the surface and when to reach for it — without frontmatter the skill never registers) and these sections, each grounded in what the interview found (no placeholders):

- **Launch.** The exact command that starts the app for verification and how to tell it is ready (a log line, a prompt). Ready means usable, not just a process answering. Launch reaches a usable state from an empty data dir, including migrations and seed data. Include teardown. A short-lived CLI or TUI builds once and starts each drive in its own isolated session.
- **Doctor.** One read-only check that answers "is this instance worth driving?": process up, right build, port owned by us, auth valid. Run it first whenever anything looks off.
- **Drive.** The harness recipe with real selectors and commands from this repo, not examples. Prefer stable handles (ARIA labels, data attributes, prompt strings, route paths) over coordinates and tab order. Per feature, as the feature map gives it.
- **Evidence.** What to capture for a proof and where it goes. Proof standards: exercise the real user path, not internal setters or test-only endpoints; capture the action and the resulting state, not only the final screen; verify side effects (files written, rows, messages sent) alongside the visible state; mocks only where a production boundary already isolates the external system; when using a dry-run or test mode, observe what it actually skips. Record the design IDs it proves (`FR-n`, `NFR-n`, `S-n`, `MC-n`, `DR-n`) with every artifact. Evidence survives cleanup.
- **Checks.** The commands for executable mechanics models (`mechanics/model_*.py`) and drills (`DR-n`) that run beside a drive, with the invariant or success criterion they prove.
- **Cleanup.** Tear down instances the run created. Never kill by process name; kill what you started. Cleanup removes instances and scratch state, never the evidence: proof artifacts survive the teardown at a location the skill names.
- **Helpers.** Any script the skill ships is executable and its invocation is shown in the skill body.

### 3. Seed the feature map

Create `<skills>/verify-<app>/features/README.md` plus one file per user-facing feature (start with the top 3-5, from `FR-n` Musts, `S-n` and `U-n`/`J-n`). The index names for each feature the design records it proves (`FR-n`, `NFR-n`, `S-n`, `MC-n`, `DR-n`) and the entry point.

Each feature file answers, from the user's point of view: what the feature is, how to reach it, how to drive it with the harness, and what observable end state proves it works. Start with an H1, one paragraph, and a `Design records:` line; then exactly four H2 sections in this order: `Sub-features`, `How to get to it (user POV)`, `Driving it with <harness>`, `Gotchas`. Driving starts with `Preconditions:` and pairs each user action with the exact command and observable result. Keep implementation details out of the map. The map is the maintained verification source: a proof that drives one convenient entry point is incomplete while the map lists others. If seed data lacks a precondition a journey needs, the journey reports failure and the reason goes in `Gotchas`; never weaken a journey to make it pass.

### 4. Prove the generated skill

Run its instructions end to end once: launch, doctor, drive ONE mapped feature, capture evidence, clean up, then confirm the evidence still exists at the named location. Run cleanup after every failed iteration too, so broken attempts do not strand processes and ports. Fix what fails. If you proved it in a stand-in for the real target, list every setup step the stand-in did that the target will not; those steps stay unverified until a run on the real target covers them. Then offer `/zkit:verification maintain` to keep the map honest as the app changes.

## Maintain: audit verify-<app>

Use for `/zkit:verification maintain`, «аудит verify-скилла» or "audit the verify skill". The unit of rigor is the feature, not every sentence: cover every feature file from source and exercise every feature live.

Outcomes, say which:

- **clean** — every feature got source and live coverage; nothing worth shipping.
- **changed** — corrections to the verification skill's docs, harness or map, proven.
- **blocked** — coverage could not finish or a proven fix could not ship safely; say what blocked it.

Edit scope: only the verification skill's own directory (its SKILL.md, `features/` and the harness scripts it owns). Never edit product code, zkit stage documents or decisions. App behavior the map describes that the app no longer does is doc drift (fix the map) or a product regression (report it, do not paper over it). A linked design record that changed is design drift: flag it for the owning stage, do not edit the stage document.

Pass:

0. **Locate the target.** The project-local skill whose body has launch and drive sections and a feature map (usually `.claude/skills/verify-*/` or the repo's skill folder). Several candidates → ask which; none → stop and point at build mode instead of inventing one.
1. **Index hygiene.** Read the feature map README and its sibling files. Fix missing, extra, duplicate or dead entries.
2. **Source wave.** One read-only sub-agent per feature file, launched concurrently. Each explains how the feature works from source, flags likely drift with citations, and returns one concise live recipe. They never drive the app and never edit files. Return shape: feature summary / source entry points / likely drift or none / one recipe.
3. **Reconcile.** Every feature file gets a summary. Merge overlapping recipes into as few app states as practical. Spot-check cited drift; do not re-prove clean claims. Check the linked zkit records still exist and say the same thing; a change is design drift to flag. Sweep recent churn for user-facing surfaces missing from the map — require a concrete source path before calling one missing.
4. **Live pass.** Required even when source looks clean. The coordinator owns all driving and follows the verification skill's own launch model. Exercise every feature at least once and hold three invariants whatever fails: (1) doctor before the first drive, on each fresh session and after any failed drive; where doctor cannot see the failure, reset to a known state or relaunch rather than hoping; (2) evidence captured so far survives every cleanup, checked at its named location; (3) nothing a drive started outlives its usefulness — failed-iteration residue is cleaned. A doctor failure caused by skill drift is drift: fix under edit scope and retry once before calling the pass blocked. A feature that cannot be reached is `verified-unreachable` only with the concrete prerequisite and the route attempted; if the map omits the prerequisite, that is drift. Any harness fix is re-driven live before it ships. Final teardown happens after the last drive; evidence stays.
5. **Triage.** Wrong or missing user-POV description → doc drift, fix the map. Working behavior the harness cannot drive → harness gap, fix it (scripts executable, invocation documented in the skill body). App behavior actually broken → product gap, record it for the developer and keep it out of the corrections. Changed design record → design drift, report it for the owning stage.
6. **Ship or stop.** For changed: one set of proven corrections in the verification skill's directory, re-reading every changed file first. For clean or blocked: no changes; report the outcome and the coverage honestly. Keep concise run notes in a scratch location; do not commit them.

## Outputs

Build mode: the files written, the proof run (what was driven, where the evidence is), and what remains a draft or unverified. Maintain mode: the outcome, features covered, unreachable prerequisites, confirmed drift, product gaps and design drift, with what was actually run. Report design coverage — which `FR-n`, `NFR-n`, `S-n`, `MC-n` and `DR-n` were live-verified, which are unreachable and which drifted. On explicit request, a short report goes to `docs/zkit/<project>/checks/verification/<date>-<topic>.md`; stage documents and decisions are not edited.
