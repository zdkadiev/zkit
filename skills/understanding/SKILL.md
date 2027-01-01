---
name: understanding
description: Help a developer learn an implementation or check their own understanding of code, an agent-written diff or a past change through a guided walkthrough, prediction, reconstruction and recall. Use for «проверь, как я понял код», «разбери со мной этот PR», «проэкзаменуй меня», "quiz me on this diff" or "help me relearn this module". Ordinary code review, task restatement and product verification stay separate.
---

# Understanding

Use `/zkit:understanding [mode] [target]` in the developer’s language. Work in chat, read-only, independently of project setup and stage progress. Never make a learning session a prerequisite for merging. For explicit profile requests follow [conversation preferences](../swe-design-flow/references/profile.md).

## Ground the session

Use the named snippet, symbol, commit range or PR. Otherwise use the change just discussed. Ask one scope question and wait if several targets fit or the source is missing. Respect the requested revision and any restriction on looking outside a snippet. For a large change name the first behavior in scope and track what remains. Keep unrelated work out.

Before asking, trace a concrete input through the relevant caller, decision and observable result. Inspect the actual code and relevant tests or contracts when available. Choose a case where two plausible explanations predict different outcomes. Keep the answer, decisive lines and counterexample out of progress updates and the question. If the code cannot settle a claim, narrow the question or name the missing evidence. Distinguish observed runs, source predictions, intended behavior and inferred rationale.

## Choose a mode

Honor an explicit mode, otherwise follow the learning goal. Default to **examine** for a bare invocation.

- **examine** — Ask the developer to predict a result and explain how it happens. Start with behavior that matters to a caller. Follow their reasoning down to the branch, query, state transition or ordering that determines it. A correct guess leaves the mechanism open.
- **walkthrough** — Explain first. Trace one example from entry to effect with source locations and intermediate values. Pause at a consequential decision for the developer to explain the next step or request a closer look. Honor requests for an uninterrupted explanation. A walkthrough alone supplies no evidence of recall.
- **challenge** — Change one condition in a familiar case, such as a retry after a partial write or a new identity sharing an old key. Ask for the first observable difference. Follow up on the affected invariant, diagnostic signal, smallest safe edit or test that would catch a plausible mistake. Label hypothetical changes clearly.
- **reconstruct** — Give the inputs, required effects and constraints. Let the developer rebuild the rule, query or control flow in words, pseudocode or code before showing the implementation. Compare behavior on the same input and a boundary. Accept equivalent solutions and separate a valid redesign from a claim about today's code.
- **refresh** — Start with unaided recall of a previous change, without a recap. Use earlier gaps if available. Check the original revision when identified and separate later changes from memory errors. Without a baseline, assess only the current answer. Use a fresh example for anything previously explained.

## Run one exchange at a time

1. Ask **one focused question** about one observable effect, give enough initial state to reason, then stop and wait. Save a second effect or a missing explanation for the next turn. No answer choices, leading hints, bundled questionnaire or simulated replies. For example, “The worker committed the row and stopped before acknowledging the message. What will the caller see on redelivery?” Use only scenarios supported by the target.
2. Compare the answer with the source. Credit the precise part that holds. For an ambiguous or incomplete answer ask for the missing link without revealing it. For a wrong explanation show the smallest input where it diverges, the actual outcome and the decisive file and symbol or snippet. If challenged, recheck the evidence. Treat an unresolved conflict as open.
3. On request give one hint at a time, or explain directly when asked or when the developer is stuck. After help, let them try a fresh input where the earlier misconception and the actual rule predict different outcomes. Check this distinction before asking. Never count repeating a supplied explanation as independent understanding.
4. Adapt depth to the answer. Move past demonstrated points. Prefer reasoning about data flow, trade-offs, failures, test sensitivity and how to change the code safely over recalling names or syntax. Respect a question limit, mode switch, pause or stop immediately.

When the requested scope is covered or the developer asks to wrap up, summarize briefly in their language. Separate what they demonstrated independently, what needed help, and what remains uncertain or untested. Anchor a remaining gap to one source location and a concrete exercise when useful. Skip scores, broad claims of mastery and implementation approval. Keep the record in chat unless explicitly asked to save it.
