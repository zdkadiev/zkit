# Choosing a style for the change at hand

Hombergs, ch. 1 (pp. 4–10), ch. 11 (pp. 93–99) and ch. 12 (pp. 100–101).

Martin, ch. 1 (PDF pp. 20–30), ch. 2 (PDF pp. 31–37), ch. 7 (PDF pp. 82–89), ch. 16 (PDF pp. 178–183), ch. 21 (PDF pp. 226–230) and ch. 33 (PDF pp. 329–334).

## Find the cost in a real change

Judge both the behavior delivered today and the cost of changing it. A layered application can work well. Follow one feature from entry to effect and back. Where did the last change spread, and why? Count the affected decisions, tests and releases. Compare similar changes before blaming the architecture for a slowdown. Separate predictions from observed defects.

| Observation | Risk to investigate | Small response worth trying |
|---|---|---|
| A schema tweak changes eligibility logic | Lazy loading, nulls or row shape now decide a business outcome | Pass the facts the rule needs as plain values. Translate at the storage edge if meanings differ. |
| A second entry point bypasses a handler check | Callers disagree about a valid transition | Make both reach one operation that protects the transition. Verify that shortcuts cannot bypass the guard. |
| Adding a feature always touches a broad service and its mocks | Unrelated changes compete for the same file, and tests need unrelated dependencies | Name the operation, isolate its dependencies and keep related behavior nearby. |
| A shared utility moved into storage because everyone could import it | Other packages now pull in the database or depend on hidden initialization order | Put the behavior with its real owner. A small pure function may suffice. |

A large file alone establishes none of these failures. A team waiting for a schema before it can work in parallel may need agreement on operation semantics. Try locating a use case such as `reschedule visit` from the names in the code. A reader who must first understand a framework's directory conventions may benefit more from an explicit operation name than a package migration.

## Find the actor behind the change

An actor in the Single Responsibility Principle is a group with authority over a policy. Several callers can represent the same actor. One screen can answer to several actors. Ask whose decision would legitimately change each result.

For example, the warehouse and a shop both use the same parcel weight limit to accept a return. A marketing campaign happens to use that limit to offer free pickup. If marketing changes the offer, should either return channel start refusing parcels? Keep the shared acceptance rule and give the offer its own decision. A test between the two limits shows the distinction. Copying the acceptance rule per channel would create real duplication.

Look across both dimensions of the change. A new pickup rule can affect one use case from UI to storage. A change to the barcode format can affect many use cases at the input edge. Group by the change that should stay local, and preserve a common invariant wherever callers must agree.

## Try a smaller alternative first

A route that looks up room names can query and return the same two fields directly. A forwarding service and three identical models add more places to edit. Keep the path simple while callers have the same meaning, permissions and lifetime. Direct access still has to honor any required access checks, error behavior and consistency.

When several entry points enforce changing reservation rules, a domain-centered design can pay off. Put the decision in one place. Let a web request and a background task drive it. Introduce a port where the decision would otherwise depend on the storage client. This local use of hexagonal architecture can coexist with the direct lookup.

A pure receipt formatter can change independently inside the booking process. A network service would introduce latency, partial failure, retries and another release to operate. For a concrete isolation or scaling need, compare [degrees of separation](boundaries.md).

## Keep deliberate shortcuts local

A precedent can spread without its rationale. If the tradeoff matters to the next maintainer, explain the scope and the signal for reconsideration where the team already records decisions. Avoid creating a document just to justify simplicity.

- **Sharing inputs or outputs** works when consumers should evolve together. Reconsider when changing one operation forces unrelated optional fields or validation branches on another.
- **Passing the entity itself** can work for a trusted, direct edit of the complete state. A public subset, partial update or extra presentation field can require a narrower model.
- **Calling a concrete function directly** can leave the entry point perfectly clear. A named input port helps when callers cannot tell which operations are supported or must be restricted to a stable subset.
- **Omitting an application service** saves forwarding code on simple queries. When an operation begins coordinating policy or multiple effects, give that coordination a visible owner.

If the choice is uncertain, try one representative change in a small area within the agreed scope. Compare the behavior preserved, unrelated edits avoided, new wiring and testing burden, and the team's ability to follow the result. A successful local experiment says little about unrelated features. A shortcut that remains harmless can stay indefinitely.
