# Choosing a style for the change at hand

Hombergs, ch. 1 (pp. 4–10), ch. 11 (pp. 93–99) and ch. 12 (pp. 100–101). These examples apply his discussion of layers, shortcuts and architectural fit to individual decisions.

## Find the cost in a real change

A layered application can work well. Follow one feature from entry to effect and back. Where did the last change spread, and why? Where would a plausible next change go? Separate that prediction from defects already observed.

| Observation | Risk to investigate | Small response worth trying |
|---|---|---|
| A schema tweak changes eligibility logic | Lazy loading, nulls or row shape now decide a business outcome | Pass the facts the rule needs as plain values. Translate at the storage edge if meanings differ. |
| A second entry point bypasses a handler check | Callers disagree about a valid transition | Make both reach one operation that protects the transition. Verify that shortcuts cannot bypass the guard. |
| Adding a feature always touches a broad service and its mocks | Unrelated changes compete for the same file, and tests need unrelated dependencies | Name the operation, isolate its dependencies and keep related behavior nearby. |
| A shared utility moved into storage because everyone could import it | Other packages now pull in the database or depend on hidden initialization order | Put the behavior with its real owner. A small pure function may suffice. |

A large file alone establishes none of these failures. A team waiting for a schema before it can work in parallel may need agreement on operation semantics. Adding separate repositories for every contributor increases coordination if the contract is still moving.

## Try a smaller alternative first

A route that looks up room names can query and return the same two fields directly. A forwarding service and three identical models add more places to edit. Keep the path simple while callers have the same meaning, permissions and lifetime. Direct access still has to honor any required access checks, error behavior and consistency.

When several entry points enforce changing reservation rules, a domain-centered design can pay off. Put the decision in one place. Let a web request and a background task drive it. Introduce a port where the decision would otherwise depend on the storage client. This local use of hexagonal architecture can coexist with the direct lookup.

**A separate responsibility does not require a separate deployment.** A pure receipt formatter can change independently inside the booking process. A network service would introduce latency, partial failure, retries and another release to operate. Revisit that choice for a concrete isolation, ownership or scaling need. Check whether a local module or a separate worker already meets it. This deployment comparison is an engineering application beyond the book's examples.

## Keep deliberate shortcuts local

A precedent can spread without its rationale. If the tradeoff matters to the next maintainer, explain the scope and the signal for reconsideration where the team already records decisions. Avoid creating a document just to justify simplicity.

- **Sharing inputs or outputs** works when consumers should evolve together. Reconsider when changing one operation forces unrelated optional fields or validation branches on another.
- **Passing the entity itself** can work for a trusted, direct edit of the complete state. A public subset, partial update or extra presentation field can require a narrower model.
- **Calling a concrete function directly** can leave the entry point perfectly clear. A named input port helps when callers cannot tell which operations are supported or must be restricted to a stable subset.
- **Omitting an application service** saves forwarding code on simple queries. When an operation begins coordinating policy or multiple effects, give that coordination a visible owner.

If the choice is uncertain, try one representative change in a small area within the agreed scope. Compare the behavior preserved, unrelated edits avoided, new wiring and testing burden, and the team's ability to follow the result. A successful local experiment says little about unrelated features. A shortcut that remains harmless can stay indefinitely.
