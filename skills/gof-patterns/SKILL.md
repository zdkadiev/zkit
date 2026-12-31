---
name: gof-patterns
description: Research, design, implement, refactor or review how software components collaborate, vary or get created. Use for concrete choices even without a pattern name, e.g. adding providers touches several switches, wrappers change call order, «как расширить без переписывания», «какой паттерн выбрать» or «убрать лишнюю абстракцию». Compare GoF patterns with simpler alternatives. Skip mechanical edits, naming alone and unrelated project stages.
---

# GoF patterns

**What should we be able to change independently, and what must remain true when we change it?**

Use `/zkit:gof-patterns` on a question, design, codebase or diff. Answer in the developer’s language, including English or Russian. Advice and review stay read-only. Implement only when requested, in the requested medium. The helper requires no project setup or report and leaves the stage counter unchanged. A calling stage keeps its document ownership, scope and approvals. For explicit profile requests follow [conversation preferences](../swe-design-flow/references/profile.md).

## Make the decision

1. **Trace one real case.** Check requirements, callers, current collaborators, tests and relevant change history when available. Locate who selects behavior, owns state and commits effects. Identify observable promises such as identity, order, errors and resource limits. Label assumptions. With missing evidence, give a conditional recommendation and name the observation that would settle it.
2. **Separate changes.** Try changing just one algorithm, dependency, construction rule, state transition or interaction. Which other edits are required for correctness? Files touched together may reflect duplication or release timing. Check a counterexample where only one rule changes.
3. **Compare on the same case.** Include keeping the design, the smallest viable change and the strongest competing design. A value, table, function or exhaustive match may suffice. Open only relevant guides below. For combined patterns justify each independently and trace the order of calls, failures and retries.
4. **Recommend one path.** Show before and after in domain terms, who gains a simpler change and who pays in wiring, runtime work or lost checks. For a new representation, account for malformed input and migration of saved data. Say what would reverse the choice. Simplify or remove an existing abstraction when its remaining contract can be preserved more directly.
5. **Try to break it.** Walk a plausible next change and a failure through both designs. Give a test that would catch the wrong choice. Report checks actually run and remaining uncertainty. Fit this reasoning to the request, without forcing a design report.

## Match the request

- **Research** — Distinguish the books’ rationale, local evidence and predicted benefit. Compare the same change against the baseline. Explain how to disprove the claim. Use [research](../research/SKILL.md) for a requested zkit investigation.
- **Design** — Sketch the collaboration and extension point. Show exactly what a new variant would touch and which combinations must remain impossible.
- **Development** — Test the required outcome and a failure, implement in the local idiom and run relevant checks. Prefer a Go function or closure for one operation, a small consumer interface for related operations, a Rust enum for closed alternatives or a trait for independently supplied behavior.
- **Refactoring** — Capture current behavior with characterization tests before moving it. Include errors, ordering and side effects. Switch one caller or branch at a time, compare results after each step and keep a way back. Never replay a real effect just to compare paths. Separate intentional behavior changes.
- **Review** — Lead with findings by impact, giving the location, a concrete failing case, consequence, smallest fix and regression test. Distinguish defects from predicted maintenance costs. A different pattern preference alone warrants no finding.

Use [Clean Architecture](../clean-architecture/SKILL.md) when responsibility or dependency direction is at stake and, when available, `/zkit:clean-code` for local expression and test clarity. Keep the answer focused on the decision.

## Read by what changes

**Creational patterns.** [Compare creation choices](references/choosing-creation.md) for Factory Method versus Abstract Factory and the billing provider walkthrough.

- [Abstract Factory](references/abstract-factory.md) — products that must agree as a family.
- [Builder](references/builder.md) — assembly steps and final representations.
- [Factory Method](references/factory-method.md) — the product constructed inside a stable operation.
- [Prototype](references/prototype.md) — a configured starting instance.
- [Singleton](references/singleton.md) — scope, uniqueness and access.

**Structural patterns.** [Compare boundaries and wrappers](references/choosing-structure.md) for Adapter versus Facade, Decorator versus Proxy and ordering.

- [Adapter](references/adapter.md) — an incompatible protocol or representation.
- [Bridge](references/bridge.md) — two independently evolving dimensions.
- [Composite](references/composite.md) — the shape of recursive groups.
- [Decorator](references/decorator.md) — optional, stackable behavior.
- [Facade](references/facade.md) — a client’s view of a subsystem.
- [Flyweight](references/flyweight.md) — shared data across many occurrences.
- [Proxy](references/proxy.md) — control over access to a service.

**Behavioral patterns.** [Compare control and interaction](references/choosing-behavior.md) for Strategy versus State, fixed steps, routing and notification.

- [Chain of Responsibility](references/chain-of-responsibility.md) — which handler takes a request.
- [Command](references/command.md) — when and by whom a request is executed.
- [Interpreter](references/interpreter.md) — a small composable language.
- [Iterator](references/iterator.md) — traversal and cursor ownership.
- [Mediator](references/mediator.md) — coordination among peers.
- [Memento](references/memento.md) — what can be restored.
- [Observer](references/observer.md) — who reacts to a change.
- [State](references/state.md) — what past events permit next.
- [Strategy](references/strategy.md) — interchangeable algorithms.
- [Template Method](references/template-method.md) — varying steps of a fixed workflow.
- [Visitor](references/visitor.md) — operations over stable variants.

## Sources and examples

Page numbers count PDF pages from 1, including covers. The guides and executable examples are original and stand alone.

- **GoF** — Gamma, Helm, Johnson and Vlissides, *Паттерны объектно-ориентированного проектирования*, Питер, 2020, ISBN 978-5-4461-1595-2. See sections 1.6–1.8, pp. 29–55, especially causes of redesign on pp. 46–48 and variation on pp. 53–54.
- **Head First** — Freeman, Robson, Sierra and Bates, *Head First. Паттерны проектирования*, 2nd edition, Питер, 2022, ISBN 978-5-4461-1819-9. PDF page = printed page + 1. See composition on pp. 59–61, combinations on pp. 537–540 and restraint on pp. 599–603.
- **Shvets** — Александр Швец, *Погружение в Паттерны Проектирования*, v2018-1.5. Practical steps and relationships for 22 patterns. Interpreter is covered by the first two books.

Run a single block in an empty directory with `go test example_test.go` (Go 1.21+) or `rustc --edition=2021 --test example.rs -o example && ./example` (Rust 1.70+).
