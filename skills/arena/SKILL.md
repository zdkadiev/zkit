---
name: arena
description: Run parallel design exploration for one open design question: spawn independent candidates, cross-judge them against a shared rubric, pick a base, graft the strongest parts of the others and verify the result. Use for «арена», «сравни варианты дизайна», «проработай варианты параллельно», "arena this", "compare design alternatives" or an expensive design choice where one attempt would lock in the wrong shape. Use challenge for a critique of one design, think for open discussion, experiment for a test of an assumption and swe-design-flow for stage progress.
---

# Arena

New chats start with the profile off. For explicit profile requests, follow [conversation preferences](../swe-design-flow/references/profile.md) within the user’s chosen scope.

When one design attempt would lock in the wrong shape, exhaust the design space: generate several genuinely different candidates for the same design question, compare them on the same criteria, and synthesize one design from the best parts. Work in the developer's language. A design question and the material it rests on are enough. The arena is independent of stage progress: it owns no stage document, does not advance the step counter and does not edit project documents or decisions.

Use an arena for a structure or a mechanism with two or more complete answers: an architecture style and its parts, a state machine or protocol, a contract or data shape. Use `/zkit:challenge` to critique one design, `/zkit:think` for open discussion, `/zkit:experiment` for a discriminating test, `/zkit:research` for external evidence, and the owning stage skill to write the agreed design into its document.

## Before launching

- Identify the question and the artifact each candidate must produce: for example a candidate architecture section (parts `B-n`, ownership, interfaces `I-n`, scenarios) or a mechanics mechanism (states, guards, effects, invariants). Ask only when the target is materially ambiguous.
- Read the current sources the candidates must respect: requirements, decisions, resource-math limits, contracts, data, architecture and mechanics. Do not reopen accepted decisions; if the question contradicts one, name the decision and let the developer choose.
- If the developer did not ask for an arena, offer it once with its cost (N sub-agents, time and tokens) and say what you would compare. Run it only on agreement.
- Pick N: 3 candidates by default; up to 5 when there are distinctly different design directions to cover. Fewer than 2 is not an arena.

## Phase 1 — Frame the brief

Every candidate gets the same self-contained brief. The brief is the contract.

- **Artifact and format.** What to produce, the sections or records it must contain, the expected size, and the one output file path. Complete enough to compare end to end, not an outline or a sketch.
- **Grounding.** The project document paths and IDs the candidate must read and respect (for example `requirements.md` FR/NFR, `decisions.md` D-n, `architecture.md` B-n/I-n/S-n, `mechanics.md` MC-n). Sub-agents have none of the conversation context.
- **Hard constraints.** Invariants and promises any candidate must preserve, the resource limits it must fit, the decisions it must not reopen.
- **What to return.** The artifact plus a short rationale naming the alternatives it considered and rejected, its assumptions, and what would reverse the choice.
- **Isolation.** Give each candidate its own output slot, `candidate-<n>.md` in the arena folder, and tell it to write only that file and never edit project documents. Do not show one candidate another's work.

Do not give candidates the rubric. They see only the brief and the grounding.

**Rubric (for the judge and for you).** Write 3-6 concrete, gradeable criteria derived from the requirements and the decision: each Must requirement is met with evidence; the invariants survive the hardest scenario or failure; the design fits the resource-math limits; it respects existing decisions; it is simpler to extend and verify; it leaves fewer choices expensive to reverse. Every criterion must be checkable against the artifact.

## Phase 2 — Fan out

Spawn all N candidates as fresh sub-agents in parallel (one message; background where the harness supports it), each with the same brief and its own output path. Candidates are independent: no shared context, no conversation history, no rubric. Do not judge anything until all have completed.

If a candidate fails or returns nothing, continue with the survivors and say so. If fewer than two candidates survive, stop and report: one answer is not an arena. If the harness has no sub-agents, say so and stop; do not simulate independent candidates yourself.

## Phase 3 — Cross-judge

After all candidates finish, have a fresh read-only judge score them. Spawn it as a new sub-agent (never one of the candidates), give it the rubric and the candidate paths labelled `candidate-1..N` rather than by author, and ask for a score on each criterion with a quoted record or line as evidence and a recommended base. If a separate judge is not available, score yourself and say the check was not independent.

Read every candidate end to end yourself and score it criterion by criterion, not holistically. Compare your scores with the judge's. Agreement on the base confirms the pick. Disagreement means the rubric is ambiguous or one of you is biased: re-read the rationales and resolve the disputed criterion, not the overall impression.

## Phase 4 — Pick a base

Pick the candidate a future maintainer can extend most easily without breaking the invariants: the cleanest boundary, the simpler structure, the fewer expensive-to-reverse choices when two are tied. Do not pick the longest or most elaborate by default. State the base and the decisive criteria in one or two lines.

If the candidates converge on one shape, note the consensus and keep it; no graft is needed. If they diverge wildly, Phase 1 was under-specified (artifact, constraints or grounding): reframe the brief and rerun rather than averaging the divergence.

## Phase 5 — Graft

Walk each losing candidate once more for what is worth porting into the base, usually one or two things per candidate, not most of it. Fold each graft in by hand so the result stays coherent under one mental model; do not paste mechanically. Every graft must keep the base's invariants. Record each graft with its source candidate and why it improves the base; record strong rejected ideas and why. The result is one coherent design, not a collage.

## Phase 6 — Verify

Verify the synthesized design against the rubric and the project's guarantees:

- Walk the hardest cases through it: the hardest `S-n` scenarios, the failure or interleaving cases, the Must requirements it serves.
- Re-check the base's invariants and the preserved decisions after the grafts.
- Run any executable model or check the mechanism has. If none exists and a risky invariant is in play, say what check would prove it; a trial design goes to `/zkit:experiment`.
- Confirm no accepted decision was reopened and nothing a criterion required was lost.

If verification finds a problem the arena missed, Phase 1 was wrong (reframe and rerun) or a candidate caught it and you dropped it (return to Graft). Do not paper over it.

## Outputs

In chat, lead with the synthesized design and a short synthesis note: the base and why, the per-criterion scores (a compact table is fine), the cross-judge verdict or that it was skipped, each graft with its source, what was rejected and why, convergence or dropouts, and the verification result with what remains open and what would reverse the choice.

On an explicit save request, write the synthesis note to `docs/zkit/<project>/checks/arena/<date>-<topic>.md` and keep the candidates beside it in `checks/arena/<date>-<topic>/candidate-<n>.md`. Preserve earlier arenas. For a question without a project, use a temporary folder and return the synthesis in chat. The owning stage skill writes any approved design into its document and records the decision; arena itself does not edit stage documents, decisions or the step counter.
