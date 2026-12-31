---
name: clean-architecture
description: Apply Clean Architecture and SOLID when researching software designs, deciding where business rules belong, implementing or refactoring across boundaries, or reviewing code for coupling and correctness. Use for dependency direction, cycles, component and release boundaries, interfaces, layers, ports and adapters, «куда положить логику» or «нужна ли абстракция». Skip mechanical edits and unrelated design stages.
---

# Clean Architecture

Use `/zkit:clean-architecture` directly on a question, code, diff or design. Work within the requested scope. Advice and review stay read-only. No zkit project, document or stage change is required. For explicit zkit profile requests only, follow [conversation preferences](../swe-design-flow/references/profile.md).

Start with a behavior to preserve and a plausible change. Who can request that change? Trace the callers, decision and state owner. What else would need editing, retesting or redeploying? **Before adding an abstraction**, name the problem it solves and the complexity it adds. Compare a simpler option and the cost of waiting. Keeping the current design can be the best answer.

## Fundamental principles

Keep business rules understandable and testable independently of delivery, storage and framework details. Distinguish rules that would survive a different application from the workflow specific to this one. Organize code around recognizable operations. Separate concerns that change independently. Keep the operations enforcing one invariant together and encapsulate the state they protect. Look for hidden coupling in shared data, required call order and knowledge of internals. Layers express allowed dependencies even inside one process.

Use SOLID to reason about consequences. Apply the relevant principles without scoring compliance.

- **Single Responsibility** — Group changes driven by the same actor, meaning people responsible for the same policy. Identical code can serve independent decisions.
- **Open–Closed** — For a likely variation, let new behavior extend stable code without repeatedly editing it. Leave speculative variations alone.
- **Liskov Substitution** — A replacement must accept valid calls and preserve promised results, errors, invariants and effects across calls. Matching signatures alone prove little.
- **Interface Segregation** — Give consumers the capabilities they need. Operations used as a unit can share one contract.
- **Dependency Inversion** — Let policy define what it needs. Source dependencies point toward that contract even when runtime calls go out to infrastructure. Use stable concrete values directly when sufficient.

## Apply judgment in the current task

- **Research** — Explain why an approach works, where it breaks and how a simpler alternative compares. Separate evidence from predictions about this system.
- **Design** — Separate the need to change, release or run independently. Test the proposed boundary against an actual failure or change.
- **Development** — Follow local idioms, keep decisions visible, limit changes to the task and test the behavior at risk.
- **Review** — Point to the affected path, a concrete consequence and the smallest sufficient improvement. Distinguish a demonstrated defect from a possible future problem. A different pattern alone warrants no finding.

## Read only what helps this decision

When a boundary is clear but the collaboration is open, use [`/zkit:gof-patterns`](../gof-patterns/SKILL.md) to compare ways to construct, adapt or coordinate its participants. Verify that a new variant preserves the owner’s guarantees and dependency direction. Keep a direct call where it suffices.

Hexagonal architecture, use cases, domain models, transactions, dependency injection and testing strategies are contextual tools. Package trees, separate models, mappings, controller or interface counts and build splits are optional techniques.

- [Choosing a style](references/style.md) for layers, actors, apparent duplication and deliberate shortcuts.
- [Components](references/components.md) for release grouping, cycles, dependency stability and optional metrics.
- [Boundaries](references/boundaries.md) for partial separation, service splits, independent upgrades and decisions worth deferring.
- [Dependencies and organization](references/dependencies.md) for ports, assembly, extension, substitution, enforcement and a Go adapter.
- [Use cases and adapters](references/use-cases.md) for validation, policy, transactions and a Go example.
- [Mapping](references/mapping.md) for shared models, incompatible meanings and a Rust example.
- [Testing](references/testing.md) for evidence, presenters, test interfaces and device boundaries.

Hombergs references use printed pages of *Get Your Hands Dirty on Clean Architecture*, rev. 1.2 (2019-09-30). Martin references use one-based PDF pages of Robert C. Martin, *Чистая архитектура. Искусство разработки программного обеспечения* (Питер, 2018, ISBN 978-5-4461-0772-8). The Go and Rust examples are original.
