---
name: clean-code
description: Apply Clean Code when researching maintainability, designing local APIs, developing or refactoring code, or reviewing a diff. Use for naming, complex functions, duplication, side effects, error handling, shared state and testability, including «упрости код» and «проведи ревью». Skip purely mechanical edits and unrelated design work.
---

# Clean Code

Use `/zkit:clean-code` on a question, design, codebase or diff. Respond in the developer’s language. Respect the requested scope and output. Advice and review stay read-only. No project setup, stage transition or report is required. For explicit zkit profile requests, follow [conversation preferences](../swe-design-flow/references/profile.md).

Start with a behavior someone depends on. Read the relevant callers, tests and local conventions when available. Identify what a maintainer might misunderstand or change incorrectly. Show the consequence with a specific input, change or sequence of events. Compare the smallest useful improvement with leaving the code alone, including any extra indirection or compatibility cost. Stop when further edits have no clear benefit.

## Fit the work to the request

- **Research** — Explain how the practice could help, the conditions it needs and the cost. Separate author recommendations, observed evidence and predictions. Give a comparison that could change the conclusion. Use [research](../research/SKILL.md) for a requested zkit investigation.
- **Design** — Walk a likely change and a failure through the proposed API. Identify responsibilities, dependencies, state ownership, visible effects and how to verify them. Use [Clean Architecture](../clean-architecture/SKILL.md) for dependency direction across boundaries.
- **Development** — Establish expected results and failure behavior. Write a focused test, check it can detect the missing behavior, implement in the local idiom and simplify with the tests running. Preserve unrelated work.
- **Refactoring** — Characterize existing outputs, errors, ordering and side effects first. Make one reversible change at a time and verify after each. Isolate intentional behavior changes and get the contract settled before making them. Keep the original when the replacement obscures the rule.
- **Review** — Lead with actionable findings in impact order. Give a location, evidence, consequence, proportionate fix and discriminating test. Distinguish demonstrated defects, maintainability risks and stylistic preferences. State uncertainty and gaps. If nothing warrants a finding, say so.

Report what you actually checked and what remains unverified. A heuristic, line count or argument count alone never establishes a defect.

When repeated branches or layers of wrappers raise a concrete choice about what should vary independently, use [`/zkit:gof-patterns`](../gof-patterns/SKILL.md). Check whether a value, function or removal of an abstraction makes the rule easier to change safely. Keep purely local readability work here.

## Read selectively

Open only the guide relevant to the decision. Follow another link if a concrete question remains.

- [Principles](references/principles.md) — competing priorities, evidence and the cost of sharing code.
- [Naming](references/naming.md) — vocabulary, units, scope and misleading similarities.
- [Functions](references/functions.md) — extraction, arguments, effects and control flow.
- [Readability](references/readability.md) — comments, public documentation and layout.
- [Data and objects](references/data-and-objects.md) — representation, navigation and mutation rights.
- [Errors](references/errors.md) — absence, propagation, recovery and cleanup.
- [Boundaries](references/boundaries.md) — dependencies, adapters and compatibility tests.
- [Testing](references/testing.md) — TDD, isolation, assertions and coverage gaps.
- [Design](references/design.md) — cohesion, construction and system evolution.
- [Concurrency](references/concurrency.md) — interleavings, atomicity, contention and shutdown.
- [Refactoring](references/refactoring.md) — worked parser, algorithm and business rule changes.
- [Heuristics](references/heuristics.md) — look up a symptom or a specific identifier.

Printed pages refer to Robert C. Martin et al., *Clean Code: A Handbook of Agile Software Craftsmanship*, first printing, July 2008 (ISBN 978-0-13-235088-4). The Go and Rust adaptations and examples are original. Each code block includes its tests. Run a Go block as `go test example_test.go` or a Rust block as `rustc --edition=2021 --test example.rs -o example && ./example`.
