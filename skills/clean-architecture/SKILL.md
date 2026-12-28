---
name: clean-architecture
description: Apply Clean Architecture and SOLID when researching software designs, deciding where business rules belong, implementing or refactoring a feature across boundaries, or reviewing code for coupling and correctness. Use for dependency direction, interface design, layers, ports and adapters, «куда положить логику» or «нужна ли абстракция». Skip mechanical edits and unrelated design stages.
---

# Clean Architecture

Use `/zkit:clean-architecture` directly on a question, code, diff or design. Work within the requested scope. Advice and review stay read-only. No zkit project, document or stage change is required. For explicit zkit profile requests only, follow [conversation preferences](../flow/references/profile.md).

Start with a concrete behavior the system must preserve. Trace who calls it, who makes the decision, who owns the state and what can change independently. Consider the existing design first. **Before adding an abstraction**, identify the problem it solves, the new obligations it creates and whether a simpler solution suffices. Keeping the current design can be the best answer.

## Fundamental principles

Keep business rules understandable and testable independently of delivery, storage and framework details. Separate concerns where they change independently. Aim for high cohesion by grouping code that implements the same rule. Look for hidden coupling in shared data, required call order and knowledge of internals. Encapsulate state with the operations that protect its invariants. Organize code so a maintainer can find and change a behavior locally. Layers express which dependencies are allowed, even inside one process.

Use SOLID to reason about consequences. Apply the relevant principles without scoring compliance.

- **Single Responsibility** — Group things that change for the same reason. Separate independent policy decisions when they interfere.
- **Open–Closed** — For a likely variation, let new behavior extend stable code without repeatedly editing it. Leave speculative variations alone.
- **Liskov Substitution** — A replacement must accept valid calls and preserve promised results, errors, invariants and effects across calls. Matching signatures alone prove little.
- **Interface Segregation** — Give consumers the capabilities they need. Operations used as a unit can share one contract.
- **Dependency Inversion** — Let policy define what it needs. Keep source dependencies pointing toward that contract even when runtime calls go out to infrastructure.

## Apply judgment in the current task

- **Research** — Explain why an approach works, where it breaks and how a simpler alternative compares. Separate evidence from predictions about this system.
- **Design** — Identify responsibilities, likely changes and failure cases. Distinguish a code boundary from a deployment decision.
- **Development** — Follow local idioms, keep decisions visible, limit changes to the task and test the behavior at risk.
- **Review** — Point to the affected path, a concrete consequence and the smallest sufficient improvement. Distinguish a demonstrated defect from a possible future problem. A different pattern alone warrants no finding.

## Read only what helps this decision

Hexagonal architecture, use cases, domain models, transactions, dependency injection and testing strategies are contextual tools. Package trees, separate models, mappings, controller or interface counts and build splits are optional techniques.

- [Choosing a style](references/style.md) for layered systems, shortcuts, service splits and when to leave code alone.
- [Dependencies and organization](references/dependencies.md) for ports, assembly, extension, substitution, enforcement and a Go adapter.
- [Use cases and adapters](references/use-cases.md) for validation, policy, transactions and a Go example.
- [Mapping](references/mapping.md) for shared models, incompatible meanings and a Rust example.
- [Testing](references/testing.md) for deciding what a test can establish and where a fake falls short.

Chapter and printed page numbers refer to Tom Hombergs, *Get Your Hands Dirty on Clean Architecture*, revision 1.2 (2019-09-30). The references distinguish the SOLID supplements and original examples from the book's Java implementation.
