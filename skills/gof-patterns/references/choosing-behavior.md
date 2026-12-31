# Who decides what happens next?

## Strategy versus State

Replay the same input twice. Change only the selected policy in one run and only the preceding events in another.

- For the same parcel, choosing fastest or cheapest routing changes the result. The caller or configuration selects a [Strategy](strategy.md). A function, closure or small table can carry it.
- After the parcel ships, the same cancellation request becomes illegal. The lifecycle owner changes what is permitted in response to events. Model [State](state.md) with a transition table or exhaustive match if the states are closed. A family of objects is useful only when state-specific behavior warrants it.
- They can coexist. The shipment decides **whether** rerouting is legal. Only then may a routing policy decide **how**. Replace the policy after delivery and verify a refused request calls neither policy nor carrier. A policy held in a field does not by itself imply State.

If one invariant sequence always runs, e.g. validate → compute → commit, keep that order in one operation. [Template Method](template-method.md) gives the workflow control of its hooks. An injected strategy can implement the compute step. Test a failed calculation with zero commits. Drop generic hooks that let a caller reorder mandatory steps.

## One request or several reactions?

| Intent | Candidate | Failure that distinguishes it |
|---|---|---|
| Try handlers in priority order until one accepts | [Chain of Responsibility](chain-of-responsibility.md) | A handler fails after claiming the work. Falling through may repeat an effect. |
| Queue a specific request for later | [Command](command.md) | Mutating the caller’s buffer changes queued work, or redelivery repeats it. |
| Tell an evolving set of subscribers about an outcome | [Observer](observer.md) | Removing a subscriber during dispatch changes the recipients of the current event. |
| Coordinate peers under one interaction rule | [Mediator](mediator.md) | Two independent reactions each release the same reservation. |

If one operation must succeed before another is allowed, make that dependency visible. A notification alone cannot guarantee successful completion. For undo, a [Memento](memento.md) can retain local state. Reversing effects in another system requires a separate protocol.

## Structure, traversal or interpretation?

A [Composite](composite.md) models nesting. An [Iterator](iterator.md) chooses traversal and owns a cursor. A [Visitor](visitor.md) lets new operations cover a stable set of variants. An [Interpreter](interpreter.md) defines what expressions in a grammar mean. Change the traversal order, then add a node kind. See which code and tests each change disturbs. A single recursive function can cover a small closed tree.

GoF pp. 395–401. Head First pp. 337–338, 429–431 and 537–540. Shvets pp. 314–316, 362–363 and 374–376.
