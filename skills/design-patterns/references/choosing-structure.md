# What does the caller get?

## Adapter versus Facade

Write down the caller’s existing operation and its promised result. Imagine the underlying subsystem changes tomorrow.

- A new device uses another unit and a different frame layout. Existing callers still require a reading for the original registration. An [Adapter](adapter.md) translates the incoming representation and errors into that established contract. If a necessary identifier is missing, show the indistinguishable histories that require different outcomes. Recover it from a trustworthy binding or reject the substitution.
- Each client repeats discovery, acquisition, read and release. A [Facade](facade.md) gives them one operation and owns that sequence, including cleanup. A variant that needs raw streaming can still use the lower layer if permitted. One function may be enough.
- Both needs can coexist. Put conversion beside each device and coordination above them. Change units to test translation, then make acquisition succeed and reading fail to test cleanup. Counting wrapped objects does not distinguish these intents.

Two independently changing families designed to work together may justify a [Bridge](bridge.md). Check that new operations work with the old implementations before introducing another interface.

## Decorator versus Proxy

Both can keep the caller’s interface. Ask why the wrapper is allowed to change the call.

| Question | [Decorator](decorator.md) | [Proxy](proxy.md) |
|---|---|---|
| What varies? | Optional behavior composed around a call | Access, location or lifetime of the subject |
| What proves it? | Add or remove one layer without changing the others’ contracts | Show when the subject must never be reached or created |
| What can break? | An inner failure skips a promised action, or a retry repeats one | A cached response bypasses authorization or hides staleness |

**Trace the stack from outside in.** Suppose a report read retries one transient error. A counter around retry sees one user request. The same counter inside sees two attempts. Put access checks before a shared cache can return anything, and include every visibility dimension in the key or avoid sharing. A denied caller must not see a warmed value. Test hit, denial, miss then success, and final failure. If retries could repeat a committed effect, settle the replay guarantee before enabling them.

Keep one explicit call sequence when order is mandatory and the layers never vary. Removing a wrapper still requires preserving its observable errors, resource release and any counters clients rely on.

GoF pp. 258–261. Head First pp. 291–295 and 478–480. Shvets pp. 156–157, 203–205 and 242–243.
