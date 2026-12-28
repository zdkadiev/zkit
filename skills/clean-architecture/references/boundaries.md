# How much separation does this decision need?

Martin, ch. 15 (PDF pp. 161–167), ch. 16 (PDF pp. 174–186), ch. 17 (PDF pp. 194–204), ch. 18 (PDF pp. 205–212), ch. 24 (PDF pp. 247–251), ch. 25 (PDF pp. 257–261), ch. 27 (PDF pp. 269–278), ch. 30 (PDF pp. 309–316), ch. 31 (PDF pp. 317–322) and ch. 32 (PDF pp. 323–327).

## Identify the independence worth buying

Ask what should be possible after the change. A different mechanism is needed for each promise.

| Desired outcome | A way to check it | Cost to consider |
|---|---|---|
| Change a rule without touching its consumers | Modify one rule and rerun the callers' observable behavior tests. Inspect imports and shared representations. | Extra types, conversions and navigation |
| Build or publish a component independently | Build it in isolation. Change one dependency and see which artifacts consumers actually have to replace. | Dependency management, versions and compatibility |
| Upgrade or roll back independently | Exercise both old and new consumers against the contract and persisted states they can encounter during the rollout. | Migration windows, support for mixed versions and recovery |
| Isolate failures or scale one workload | Verify the critical path when the proposed worker stalls or disappears, or measure contention under realistic load. | Scheduling, partial failure, latency, retries and operations |

These choices can vary by feature. Follow a change across the whole use case, including entry, decision, writes and output. A process per technical layer can still require every team to release together. A local module can be enough when only the code needs to evolve separately.

## Choose a partial boundary deliberately

Suppose a catalog currently renders locally. A second renderer is plausible. Keeping the decision in a pure function may already protect it. If more separation has value, compare the cost of maintaining it now with the edits that would be needed if the second renderer arrived.

- A **facade** can give callers one obvious operation. Its implementation can still pull all its dependencies into the build. Check whether callers can bypass it.
- A **one-sided contract** can let the catalog ask for rendering without importing a specific renderer. It leaves other access paths unconstrained. If the catalog can just return a result to its caller, even this contract may be unnecessary.
- **Separate source modules shipped together** can enforce import direction while keeping one artifact. Packaging and compatibility work remain if independent delivery later becomes necessary.

Choose the least separation that protects the real promise. Revisit when a provider change repeatedly edits policy, unrelated releases become mandatory, or a measured operational limit changes. Removing an unused boundary is reasonable too.

Sometimes a code boundary is insufficient. If a native renderer can terminate the process and the catalog must stay available, a facade or another thread still shares that failure. A supervised local process can isolate the crash. Bound outstanding work, handle a lost reply and verify that catalog requests still succeed when rendering stops. A network deployment would need its own justification.

## A network boundary can leave the coupling intact

A search indexer and a publisher may run separately and still interpret the same publication status differently. Trace the first change from `draft → live` to `draft → scheduled → live`. Can an older consumer accidentally expose a scheduled article? Does every writer enforce the transition? Who can repair inconsistent state?

Give the rule an authoritative owner. Where mixed versions must interoperate, update readers to handle the new meaning safely before writers emit it. Test a delayed event and a rollback with new data already present. If an old reader cannot safely handle that data, constrain rollback or change the migration. Merely moving raw field access behind RPC leaves the semantic problem in place. These rollout checks apply the book's argument to a concrete failure.

## Keep a choice open without postponing a guarantee

A database, transport or framework can be a replaceable implementation detail while its **required guarantees** shape the design from the start. State what the application relies on, such as uniqueness under contention, recoverability, ordering, response time or offline operation. Verify a risky guarantee against a realistic candidate early. Defer a choice only while doing so remains affordable.

For example, the meaning of a confirmed appointment can stay independent of SQL. If two writers must never confirm the same slot, establish how the store arbitrates that conflict before relying on it. A generic repository with separate `exists` and `save` calls adds no such guarantee.

Keep framework lifecycle, transport sessions and generated records at the edge when they distort the policy. If a framework already provides the needed mechanism reliably and the cost of adopting its conventions is understood, use it directly where appropriate. Replicating an entire framework API in local interfaces makes switching expensive in its own way.
