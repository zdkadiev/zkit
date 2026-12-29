# Translating the Java catalog

These are language adaptations and limits of the examples. Preserve the observed contract in the target language. The card represents the mechanism in isolation. Its test is a starting point for the caller’s real cases.

## Executing a card

Each Go fence is one complete `example_test.go`. Use Go 1.21+ and `go test -count=1 example_test.go`. Each Rust fence is one `example.rs`. Use Rust 1.73+ and `rustc --edition=2021 --test -Dwarnings example.rs -o example && ./example`. Run in an empty scratch directory. The repository test runs all fences in separate Go packages and Rust modules. Only the standard libraries are used.

Both versions observe the same inputs and are checked against explicit expected results. Some cards also assert internal properties, such as shared identity or synchronization. Those checks explain the new representation. They do not prove equivalence for every possible input. The fixtures use small counts and integer units. For production paths pin numeric widths, overflow policy, rounding, encoding, absence, external representation and limits. A replacement must work with the project’s supported language versions.

## Responsibilities and representation

- **Move a method or field.** Java binds methods to classes. In Go the receiver type must be local and pointer versus value changes copying and method sets. Avoid copying a lock. Rust inherent methods belong to local types. Borrow for observation, borrow mutably for exclusive updates and consume only when transfer is intended. A local helper or newtype can adapt external types. Check existing aliases before shifting ownership.
- **Value or reference.** Java assignment can share an object. A Go struct copy can still share backing storage through maps, slices or pointers. A Rust clone may copy data or share a handle. Test a mutation through a second client. Use stable IDs for persistent identity, explicit equality and hashing for values, immutable snapshots when historical observations must survive updates. Scope registries and caches. A thread-local reference counter is unsuitable for cross-thread use.
- **One-way or two-way links.** Make one operation own both updates. Cover failed transfer, deletion, duplicate insertion and repeated reassignment. Stable keys avoid pointer cycles. Index maintenance can require transaction protection even when each container is concurrency-safe.
- **Visibility.** Java access modifiers, Go package exports and Rust module visibility differ. A single-file test can demonstrate the public use path. Only an external consumer build or API comparison can establish that a previous name is hidden or still compatible. Inspect tags, reflection and generated clients too.

## Inheritance and dispatch

| Java intent | Go | Rust | Check before committing |
|---|---|---|---|
| Share state or base implementation | Compose a private struct. Embed only for intentional promotion | Compose a struct and use explicit methods | Initialization order, copying, method conflicts and accidental exports |
| Share an algorithm | Pass a function for the varying step or use a narrow interface | Generic function, closure or trait default | Hook order, early errors, self-calls and cleanup |
| Specialize permanent variants | Distinct receiver types behind a capability | Exhaustive enum for closed alternatives, trait for independent implementations | All previously legal variants and invalid tags |
| Change behavior during a lifetime | Replace the strategy inside the stable owner | Replace a state value or strategy through a controlled transition | Shared identity, active readers and legal transitions |
| Remove inherited authority | Replace embedding with a named private field | Remove implicit access through a wrapper and expose selected operations | Former consumers, method sets and compatibility |
| Remove mechanical forwarding | Promote a safe capability or share implementation | Implement a small trait with a default | Future additions to a promoted API, no reliance on virtual dispatch |

Go embedding does not make the outer object a subtype of its field. A call from an embedded receiver to its own method does not dispatch to a same-named outer method. Rust has no class inheritance. Avoid adding `Deref` just to imitate it. The delegation cards show analogous restructuring and its limits. A trait that exposes the complete inner value may defeat encapsulation. Keep explicit delegation when the restriction matters.

## Results and effects

Java exceptions unwind control. Go error values and Rust `Result` make propagation explicit. Use Go’s comma-ok or Rust’s `Option` for expected absence where appropriate. Preserve recoverability, error type, wrapping, precedence, partial results and the point where resources are released. Broad recovery in the “before” example on p. 332 illustrates legacy behavior. Rust panic hooks can run even when caught, and aborting panics cannot be caught. Only the numeric outcome is compared there. Production migrations must account for diagnostics too.

A Java assertion may be disabled. Go has no equivalent language assertion. Keep diagnostic checks in tests or deliberate internal guards, and keep Rust debug assertions free of necessary work. Never rely on either for validation. For concurrent code separate the pure decision inside the existing lock or transaction. A check followed by a write in another critical section can change behavior even with race-free primitives.
