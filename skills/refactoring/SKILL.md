---
name: refactoring
description: Choose, sequence, perform or review behavior-preserving changes to existing code. Use for code smells, extractions, simplification, responsibility moves, legacy code, compatibility and safe migration toward cleaner architecture, including «рефакторинг», «упрости без изменения поведения», «разнеси ответственность» and «как безопасно переделать». Also useful during research, design or feature work involving existing code. Skip mechanical formatting and unrelated design work.
---

# Refactoring

Use `/zkit:refactoring` on a question, pasted code, repository or diff. Respond in the developer’s language. Work independently of any project setup or design stage. Match the requested scope and medium. Advice, research, planning and review are read-only. Edit only when the request calls for implementation.

## Decide what should change

1. **Trace a real behavior.** Follow a caller through the decision, state change, observable effects and failure path. Inspect tests, contracts, relevant history and local idioms when available. Identify what the next change or reader would likely get wrong. A smell suggests a question. Size alone proves nothing.
2. **Set the boundary.** State which inputs, results, errors, identities, visible mutations, ordering, atomicity and resource limits matter here. Separate the existing observation from the intended contract. Record suspected bugs separately. A new accepted input, changed precision, removed public name or new retry is a behavior change. Keep fixes, optimizations and new features independently verifiable.
3. **Choose the smallest useful move.** Compare leaving the code alone with the best local change and its costs. Show one example of a future edit or failure through both designs. Explain the gain in terms of who owns the decision, what becomes easier to verify, or what dependency disappears. Prefer keeping cohesive code to introducing a speculative boundary.
4. **Protect the behavior.** Run the relevant baseline before editing. Add focused characterization tests where exposure warrants them. Include a discriminating boundary or failure. Compare old and new on isolated state, fake time and recorded effects. Never duplicate a live effect for comparison. If baseline checks fail, isolate what already failed. State uncertainty and shrink the step when tests are unavailable.
5. **Take one reversible step.** Introduce a compatible entry, move one responsibility or caller, run focused checks and inspect the diff. On a new failure, isolate or undo only your last change and retry smaller. Retire the old path only after accounting for external consumers. Finish with the broader relevant suite. Stop when the concrete problem is resolved or another move no longer pays for its complexity.

## Match the request

- **Research** — Separate author guidance, observed local facts and predictions. Explain when the opposite move wins and how to falsify the proposed benefit.
- **Design** — Show the current and target dependencies, intermediate working states, rollback point and an example contract check for each risky transition.
- **Development** — Prepare the smallest seam under existing tests. Make the requested feature or fix separately observable with its own tests. Clean up after both behaviors are understood.
- **Refactoring** — Carry out the sequence above, preserving unrelated work. Report the concrete improvement, checks actually run and remaining gaps. For a snippet give the requested code and a test in chat.
- **Review** — Prioritize observable regressions. Give location, counterexample, impact, minimal correction and a test. Separate demonstrated defects from maintenance risks and preferences. Say when keeping the implementation is justified.

## Read selectively

- Unknown problem → [22 smells](references/smells.md). Start with an observation and follow a candidate link.
- Known operation → [bilingual catalog](references/catalog.md). Open only the relevant cards. Each has a Go and a Rust before/after test.
- Difficult migration → [worked sequences](references/walkthroughs.md) for boundaries, ownership, compatibility, cleanup, algorithm changes and tests.
- Language mismatch → [adaptations](references/adaptation.md) for identity, inheritance, errors and example execution.
- Readability or source question → [chapter guide](references/chapters.md), including the practical techniques from *The Art of Readable Code* and the rationale behind Fowler’s catalog.

Consult [Clean Code](../clean-code/SKILL.md) for a local quality judgment, [Clean Architecture](../clean-architecture/SKILL.md) for where a rule belongs, or [Design Patterns](../design-patterns/SKILL.md) for what should vary independently. Use the resulting decision here to plan or execute the transition. None is a prerequisite.
