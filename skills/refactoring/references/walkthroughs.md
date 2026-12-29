# Worked sequences

Original applications of [F1–F15](chapters.md#f1) and [R1–R15](chapters.md#r1). Use the shortest sequence that fixes the observed problem. Each numbered state should compile and pass focused tests before the next change. Preserve unrelated edits when returning to the last working state.

## Checkout

**Before.** A POST handler and CSV import both parse quantities, calculate a bulk discount, save a reservation and emit a confirmation. Both price three items at 270 cents, two at 200. Only the HTTP path formats currency. A proposed move into a generic utilities package would leave the discount without a clear owner.

1. Capture both entry points. Pin malformed input, two and three items, storage failure, and the order and number of saves and confirmations. Record effects using a fake, with a failing mode. Compare the exact existing error mappings.
2. [Extract the calculation](catalog/extract-method.md) from the handler. Keep integer representation, operation order and rounding. Leave parsing, formatting, clock access and storage where they are. Route the second entry through the calculation after confirming one business owner and identical eligibility.
3. [Move the rule](catalog/move-method.md) to the pricing value or policy. The decision accepts typed facts and returns a price. Keep it independent of the request, database row and renderer. A new display format should require no change to pricing.
4. [Separate presentation](catalog/separate-domain-from-presentation.md). If both paths share the same write protocol, let an application operation coordinate it against a small consumer-owned capability. The adapter implements storage and maps its errors. Wire concrete dependencies at construction. If only the pure decision is shared, stop at step 3.

**After.** HTTP and CSV → reserve operation → price decision. Storage implements the operation’s requirement. Test the decision without infrastructure and both adapters with recorded writes. A failed save must retain the old confirmation behavior. If a failure used to send a confirmation, report that defect separately. Roll back by switching one entry point to its last verified implementation. Never write twice for comparison.

## Inventory

**Before.** Three callers mutate available and reserved counts on a record under an existing transaction. A proposed getter/setter split would let a second caller enter between test and update.

1. Record success, refusal and repeated calls. For available 3, reserve 2 succeeds and leaves 1. A second request for 2 fails and leaves 1. Verify the total and the caller’s original input on both paths.
2. [Replace the record internally](catalog/replace-record-with-data-class.md). Keep a mapper at the database boundary. Move the predicate first, then [the update](catalog/convert-procedural-design-to-objects.md) to a single owner. Preserve transaction, isolation level and write timing.
3. [Separate the query internally](catalog/separate-query-from-modifier.md) while retaining the atomic public command. Migrate writers one by one. Remove raw mutation routes only after checking imports, bulk updates and tests.

**After.** One reservation command owns both fields. Exercise two contenders for the last unit with a controlled interleaving. Expect one success only if that was the original guarantee. A per-instance lock around independently loaded snapshots cannot establish database atomicity. If the original already overbooks, isolate the concurrency fix. Keep the existing transaction wrapper as the fallback.

## Compatibility

**Before.** A published lookup accepts two indexes. Its end is exclusive and no match differs from an empty match. An old consumer persists calls for later retry.

1. Characterize adjacent, empty, missing and invalid ranges and the serialized envelope using an old client. Establish whether the stored key is also a method name.
2. [Introduce a range](catalog/introduce-parameter-object.md) internally and name the end explicitly. Keep the original entry and its serialized fields. Forward its arguments once and translate errors back to the original shape.
3. Move owned callers individually. Test old client/new provider, and new client/old provider if deployment order permits that combination. Keep old data readable. For a representation change, add read support first and verify rollback compatibility before switching writers.

**After.** The range owns interpretation. The old entry remains as long as independent consumers, queued jobs or rollback versions require it. Removing a published name requires its own migration decision. Caller search alone cannot demonstrate that no external user exists.

## Remove a layer

**Before.** A report service forwards to a manager, which forwards to a reader. The manager looks redundant.

1. Compare success, cancellation, timeout, empty data and failure paths. Inspect registration, interception, metrics and resource lifetime. A timeout applied by registration belongs to the contract even if the body only forwards.
2. When no guarantee would disappear, [inline a single forwarding call](catalog/inline-method.md) or [remove the middle man](catalog/remove-middle-man.md). Let the service consume the existing narrow read capability. Check whether this introduces an import of a concrete driver.
3. Move remaining callers and remove obsolete wiring. Compare the same trace and run an external consumer build. Revert to the bridge if the service now knows SQL, gains write access or loses cancellation.

**After.** One reader dependency replaces two hops. If an adapter actually translates storage errors, retain it and remove only the redundant manager. The benefit is fewer places to change one query, with no new infrastructure dependency.

## Conditions and variation

**Before.** Three export formats use a nested conditional for access, format choice and footer generation. If validation fails, the writer must remain unopened.

1. Record invalid input, denial, each supported format, unknown tag and mid-write failure. Extract the eligibility predicate after identifying short-circuit effects. [Lift exceptional exits](catalog/replace-nested-conditional-with-guard-clauses.md) without moving cleanup or opening the writer earlier.
2. Keep one exhaustive selection when only the label varies. Use a table for constant data. If every added format requires coordinated edits to independent header, row and footer switches, [move one branch](catalog/replace-conditional-with-polymorphism.md) behind a format capability at a time.
3. Share traversal via a [template](catalog/form-template-method.md) only if error, cancellation and footer policies coincide. Otherwise share pure row encoding at most. Keep the previous dispatch for unmigrated formats.

**After.** Verify byte-for-byte output and the event trace. For validation failure the trace is empty. If a later format streams differently, reassess shared traversal before adding flags. An exhaustive local match can be the final design.

## Counter

**Before.** A trailing-hour counter scans an event log. Readers want lower memory use. For this example the contract counts events with timestamps in `(now − 3600, now]` at integer-second resolution. This is a declared example contract. Check an existing counter’s actual endpoints first.

1. Move clock access to the boundary without changing how often time is observed. Introduce deterministic observations and replay a log into isolated old and new implementations. Exercise simultaneous events, no events, exactly 3600 seconds, long idle gaps and the existing handling of backward time.
2. For ordered events and a monotone clock, try a queue with a running total. Append on input, expire every timestamp at or before the cutoff on read, subtract expired weights. If moving expiration to writes, check later reads cannot ask about an earlier time. Validate against the scan. The queue still grows with the number of events in the window.
3. To bound storage **at the same resolution**, consider a ring of 3600 second slots tagged by absolute second. Reset a slot before reuse, exclude stale tags and handle a full-window gap. Verify wraparound, integer overflow and same-second updates. A full ring scan trades bounded read cost for a simpler invariant. Measure before optimizing further.

**Counterexample.** At second 3630, events at seconds 30 and 31 occupy the same minute bucket. Only the second belongs in the declared window. A bucket total cannot distinguish them. A burst at second 30 can account for almost the entire count. Moving to 60 minute buckets requires a separate precision decision. Keep the exact algorithm as fallback and compare the same workload for memory, read time, update time and errors.

## Tests

**Before.** A long integration test constructs many entities and checks only that a sorted result contains two items.

1. Keep that test running. Add a minimal independent case for negative filtering and another for stable tie order. Use two distinct IDs with equal scores and assert the resulting IDs in sequence.
2. [Extract setup](catalog/extract-method.md) with neutral defaults. Keep every input that determines the expected result visible in the test. Report the case name, input and expected and actual output. Try reversing equal-score records in an isolated copy. The tie case should fail and the filtering case should still pass.
3. Move cases into a table when they share one assertion and lifecycle. Keep a separate integration case for serialization, errors or cleanup that small tests cannot observe. Remove superseded setup after confirming equivalent fault detection.

**After.** The tests explain the rules and localize failures. Preserve the old integration path if the replacement checks only an internal helper. A suite passing on both versions is evidence for its cases, not a proof over all inputs.
