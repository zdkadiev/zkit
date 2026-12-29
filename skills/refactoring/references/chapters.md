# Chapter guide

Use [Fowler](#f1) for the change process, [the catalog](catalog.md) for a specific move and [Boswell and Foucher](#r1) for the cost of reading. **Source** summarizes the named chapter. **Apply** gives original examples, qualifications and modern adaptations. Follow the links for executable cases. Page numbers below use the printed books.

## Refactoring — Martin Fowler and contributors

*Рефакторинг. Улучшение проекта существующего кода*, Диалектика, 2019, ISBN 978-5-9909445-1-0. Translation of the 1999 Java edition. Add one to the printed number for this PDF. The front matter (pp. 21–30) offers several reading paths. For a live problem start at the symptom and consult the catalog selectively.

### F1

**First example · pp. 31–68.** Source — introducing another statement format exposes duplicate pricing logic. First capture output. Separate the per-rental amount, move it toward the data, isolate points, then share totals across presentations. The category can change over a film’s lifetime, which favors a replaceable pricing policy over permanent film subclasses. Even a small numeric type change during extraction can alter the bill.

**Apply** — For a delivery report, pin each line, total and order, including fractional boundaries. [Extract](catalog/extract-method.md) the cost, [move](catalog/move-method.md) it, then let both formats call it. If replacing a temporary with a query adds repeated scans, compare the cost on real report sizes. Stop before adding a strategy when only the presentation varies.

### F2

**Principles · pp. 69–91.** Source — alternate between restructuring and adding behavior. Refactor to understand, prepare a change, isolate a defect or explain a review. Repetition is evidence to inspect. Published interfaces and persisted data can outlive a commit. Profile the system before tuning hot spots.

**Apply** — For an overdue-payment bug first characterize the current date boundary. Isolate time selection under those tests, then introduce the failing expectation for the corrected rule separately. A third copy of similar text does not force sharing across independent policies. Defer a broad migration when the release cannot absorb its compatibility window.

### F3

**Bad smells with Kent Beck · pp. 93–108.** Source — use symptoms to find where a change is costly. One class serving many unrelated changes and one change scattered over many classes call for different moves. Comments can reveal missing names but can also preserve intent.

**Apply** — Compare a tariff edit touching five renderers with one renderer edited for tax, locale and persistence. Consolidate the first rule and separate the latter actors. Use the [22 diagnoses](smells.md) and check a counterexample before acting. The book’s index is on pp. 437–438.

### F4

**Building tests · pp. 109–123.** Source — automate verdicts and group fast checks around risky edits. Distinguish small tests that locate a fault from end-to-end checks that establish the feature. Verify a test can fail. Include expected failures and edge conditions even when exhaustive coverage is impractical.

**Apply** — For a buffered reader check empty input, exactly one buffer and a short final read. Inject a failure after a prefix and verify both bytes delivered and the error position. Temporarily alter one expected boundary in isolation to check sensitivity. A green test that observes only successful construction is weak evidence.

### F5

**Using the catalog · pp. 125–130.** Source — distinguish motivation, mechanics and examples. Small moves compose. Check symbol identity, overloads and reflective calls. Examples simplify surrounding code and sometimes omit mechanics considered obvious.

**Apply** — When renaming a job handler, inspect typed references plus string registries, configuration and serialized jobs. Preserve an old key while queued work drains. The [72 cards](catalog.md) use the first-edition names, with original tests and risk checks. Their small integer fixtures assume bounded inputs. Preserve the project’s actual numeric and error contracts.

### F6

**Composing methods · pp. 131–160.** Source — extraction depends on the flow of locals. Read-only inputs become arguments, a changed local can be returned, several live outputs can indicate tangled responsibilities. A method object can provide a temporary home for a complex calculation. Inlining can clear the way for better extraction.

**Apply** — Split a variable reused for length and weight before extracting shipping cost. Keep a running sum intact. A named intermediate explains one expression, a [query](catalog/replace-temp-with-query.md) shares a pure calculation, and a snapshot preserves a single read. Compare algorithms under the same corpus. [Nine moves](catalog.md#composing-methods).

### F7

**Moving features · pp. 161–187.** Source — move behavior to the most relevant data, then reconsider where fields live. A wrapper protects clients from a volatile path until it becomes pure forwarding. Small gaps in a foreign API may need a helper, larger ones a local extension.

**Apply** — Put gross weight with the parcel, keep negotiated prices with the account. Preserve the old call during migration. A wrapper around a date library must preserve identity, time zone and mutability expectations. Compare [hiding](catalog/hide-delegate.md) with [removing](catalog/remove-middle-man.md) a delegate. [Eight moves](catalog.md#moving-responsibilities).

### F8

**Organizing data · pp. 189–253.** Source — choose value versus reference by identity and observed updates. Name positional structures, restrict collection mutation, synchronize duplicate view state and assign one owner to two-way links. Distinguish codes representing labels, fixed behavior and changing policy.

**Apply** — Copy a currency amount by value, resolve a customer by stable identity. Returning a copied slice of pointers still exposes element mutation. On reassignment verify both old and new inverse links. Keep external codes stable during internal type changes. [Sixteen moves](catalog.md#organizing-data).

### F9

**Simplifying conditions · pp. 255–288.** Source — expose intent, consolidate equivalent exits and isolate exceptional paths. Remove flags when a direct control transfer communicates the stopping condition. Substitute a neutral object only for a consistent absence policy. Assertions state assumptions.

**Apply** — A missing discount can be worth zero while a failed lookup must still fail. Test those paths separately. Hoisting common work across an early return can send an extra notification. Verify the event trace. [Eight moves](catalog.md#simplifying-conditions).

### F10

**Making calls simpler · pp. 289–335.** Source — name the caller’s intention. Add, remove or group parameters according to who holds the information. Separate observation from mutation while preserving atomic combinations (p. 299). Classify failure before changing its representation.

**Apply** — A payment claim can use a pure eligibility predicate inside one transaction. Two public operations would allow both claimants to succeed. Preserve old sentinel behavior at the compatibility boundary and test error precedence. [Fifteen moves](catalog.md#making-calls-clearer).

### F11

**Generalization · pp. 337–374.** Source — push unique members toward their users, pull up genuinely common behavior, split interface from shared implementation and remove empty levels. Align algorithms before extracting a template. Check constructor order and methods calling other methods on the receiver.

**Apply** — Share report traversal across output formats only when skip, error and finalization rules agree. A forwarded self-call can recurse after removing an intermediate delegate. Test through each consumer and run a failure halfway through output. [Twelve moves](catalog.md#generalization) and [language differences](adaptation.md).

### F12

**Large refactorings with Kent Beck · pp. 375–394.** Source — long migrations compose smaller changes and may span feature work. Separate independent axes, bring behavior to records, decouple domain and presentation and expose variants incrementally. Reassess the model as new cases reveal exceptions.

**Apply** — For a shipping form keep parsing in the adapter, introduce a price calculation and migrate one screen before the next. Tabulate size × service levels including forbidden combinations. Retain the old route until comparisons cover the matrix. [Four moves](catalog.md#large-transformations) and [worked sequences](walkthroughs.md).

### F13

**Reuse and reality · William Opdyke · pp. 395–418.** Source — technically feasible transformations can fail to spread when costs are immediate and reuse benefits speculative. Reason about preconditions, language semantics, available tools and feedback from actual users. A property proved for a restricted model may miss a real dependency.

**Apply** — Before merging two parsers, replay one change in escaping rules against both formats. If only one should change, share tokenization at most. Compare maintenance work, migration effort and failure exposure. Evidence of reuse in another team alone cannot justify the edit.

### F14

**Tools · Don Roberts and John Brant · pp. 419–426.** Source — useful automation depends on accurate program knowledge, syntax, binding and precondition checks. Speed, undo and integration affect whether small changes are practical.

**Apply** — Prefer a symbol-aware rename for a method shared in name with an unrelated function. Inspect the resulting diff, include alternate build configurations and search strings separately. Test a real registration path. Fall back to a narrower manual edit if tooling cannot resolve dynamic references.

### F15

**Putting it together · Kent Beck · pp. 427–430.** Source — regain control by shrinking the step, returning to a known state, asking a partner to follow the reasoning and keeping unrelated ideas for later.

**Apply** — If moving a method forces a schema change and three unrelated rewrites, back out only that experiment. Introduce a private delegate and test a single call instead. Record the schema issue separately. A reviewer should be able to describe the preserved behavior and why this is a sensible stopping point.

## The Art of Readable Code — Dustin Boswell and Trevor Foucher

*Читаемый код, или Программирование как искусство*, Питер, 2012, ISBN 978-5-459-01188-3. This scan skips some leaves. Each heading gives printed pages followed by one-based PDF pages. The practical moves below complement Fowler’s named catalog.

### R1

**Understanding · pp. 19–22 · PDF 18–21.** Source — judge the time needed to understand, change and find defects in a piece of code. Shortness helps only while meaning stays accessible.

**Apply** — Compare `cache[key] || fetch(key)` with an explicit presence check. Ask a reader to predict behavior for a cached zero. If the original uses truthiness, switching to presence can fix a defect and change the contract. Preserve the observed branch during extraction and settle the fix separately.

### R2

**Information in names · pp. 25–40 · PDF 23–38.** Source — choose precise verbs, specific nouns and information about units, encoding, safety or scope. Generic temporaries can be adequate in tiny conventional roles. Use the project’s conventions to signal structure.

**Apply** — Replace `get` with `fetchRemoteProfile` for a network read and `delay` with `retryDelayMs` when the type lacks units. Prefer a duration type internally if compatible. Keep a short loop index local. Distinguish raw and escaped text by where escaping actually happens. [Rename safely](catalog/rename-method.md).

### R3

**Misleading names · pp. 41–49 · PDF 39–47.** Source — actively seek the wrong interpretation. Does filter keep matches or remove them? Does a limit count bytes or characters? Signal inclusive limits, half-open ranges, boolean polarity and surprising cost.

**Apply** — Replace `filterExpired` with `removeExpired` if expired entries disappear. Rename `last` to `endExclusive` after testing equality at the boundary. For `disableCache` → `useCache`, check omitted configuration and default polarity. A public configuration key needs migration even when an internal variable can simply be renamed.

### R4

**Layout · pp. 51–62 · PDF 48–59.** Source — make analogous operations look alike, preserve a meaningful order, group related declarations, use logical paragraphs and prefer consistent conventions over personal formatting.

**Apply** — Replace three differently shaped assertions with rows ordered as input, expected result and expected error. Put setup, action and observation in separate paragraphs. Let the formatter set spacing. Never reorder effectful calls to obtain visual symmetry. If one row needs its own lifecycle, keep a separate test.

### R5

**Comment selection · pp. 63–75 · PDF 60–72.** Source — remove narration that repeats the code. Record design rationale, defects, tradeoffs, surprising costs, constant origins, likely reader questions and the large-scale organization a local expression cannot convey.

**Apply** — Replace “subtract two” with “Reserve two slots for the terminal frames required by the reader.” Name the constant too. Retain the protocol constraint even when the arithmetic is clear. Draft the explanation freely, cut obvious parts, then verify the remaining claim against the reader or specification.

### R6

**Precise comments · pp. 77–83 · PDF 73–79.** Source — name the subject, remove ambiguous pronouns and make behavior concrete with boundary examples. Explain intent, clarify opaque parameters and use precise vocabulary.

**Apply** — “Normalize it” becomes “Trim ASCII spaces from the account ID. Preserve internal spaces and leading zeros.” Include `" 01 2 " → "01 2"` as a test if that is the observed rule. For consecutive boolean arguments, try an explicit operation or named options before maintaining positional annotations. [Explicit calls](catalog/replace-parameter-with-explicit-methods.md).

### R7

**Control flow · pp. 87–100 · PDF 81–94.** Source — put the changing subject in the natural position, prefer a positive or important case, keep short choices compact and expose execution order. Watch tail-tested loops, jumps, nested success cases and implicit callbacks. Early exits can reduce nesting.

**Apply** — Change `if ready { if valid { emit() } }` to returning guards only if nothing else must run afterward. Keep shared cleanup outside the extracted operation. A do-while loop executes once even on an initially false condition. Trace that first iteration, callbacks and cancellation. [Guard clauses](catalog/replace-nested-conditional-with-guard-clauses.md).

### R8

**Expressions · pp. 101–109 · PDF 95–103.** Source — give a name to an unfamiliar subexpression or to the whole decision. Use De Morgan’s laws, separate assignments from tests and consider solving the complement. Short-circuiting controls execution as well as truth.

**Apply** — For nonempty half-open intervals overlap is `!(a.end <= b.start || b.end <= a.start)`. Check touching, nested, equal and separated ranges. The shortcut alone treats an empty interval inside a larger interval as overlapping. Clarify empty or reversed input first. Keep a conditional lookup lazy when naming it. [Explaining variables](catalog/introduce-explaining-variable.md).

### R9

**Variables · pp. 111–124 · PDF 104–117.** Source — reduce the number of simultaneous meanings, shorten lifetimes, move definitions near first use and prefer a single assignment. Remove scratch values, intermediate results and loop flags when they add bookkeeping.

**Apply** — A `found` variable followed by a second scan can become a first-match return. Keep the chosen record if an audit must run after the loop. Moving a lock guard inward also moves its release. Check the protected operation still occurs inside the scope. [Split lifetimes](catalog/split-temporary-variable.md).

### R10

**Unrelated subproblems · pp. 127–137 · PDF 119–129.** Source — state the primary purpose, then isolate independent detail. General helpers, project-specific helpers and thin adapters for awkward foreign APIs have different audiences. Excess extraction disperses the story.

**Apply** — In “choose the nearest available depot”, separate distance calculation from availability and tie-breaking. Keep the coordinate unit explicit. Test equal distances and input order. Avoid a generic geometry package until reuse genuinely requires it. [Foreign helper](catalog/introduce-foreign-method.md).

### R11

**One task at a time · pp. 139–149 · PDF 130–140.** Source — list the tasks interleaved inside an operation. Isolate value extraction, precedence, transformation and formatting. Separate paragraphs or bindings often suffice.

**Apply** — For a delivery address first pick town over city, then choose region according to country, then join the parts. Test missing town, missing country and an explicit empty field. Eagerly fetching every fallback may introduce extra reads. Keep dependent work lazy. [Decompose the choice](catalog/decompose-conditional.md).

### R12

**From words to code · pp. 151–159 · PDF 141–149.** Source — explain the rule in everyday language and turn its key verbs into operations. Repeat for difficult parts. A library may already express one of them.

**Apply** — “Align the three sorted feeds. Emit when all keys agree. Otherwise advance the earliest feed.” Separate selecting the key from advancing the iterator. Fix the tie rule from observed behavior. Test repeated keys, one empty feed and exhaustion during advancement. A set intersection might discard duplicates and ordering.

### R13

**Less code · pp. 161–168 · PDF 150–157.** Source — challenge speculative requirements, look for a smaller existing capability, remove obsolete maintenance obligations and learn the standard library and system tools.

**Apply** — A manual split at the first equals sign can use Go’s `strings.Cut` or Rust’s `split_once`. Compare no delimiter, empty suffix and repeated delimiters. Preserve bytes when arbitrary input is allowed. Removing a promised feature or changing normalization requires a distinct decision. [Algorithm substitution](catalog/substitute-algorithm.md).

### R14

**Readable tests · pp. 171–186 · PDF 159–174.** Source — make each case cheap to add and easy to diagnose. Small builders or compact input/output notation can expose the behavior. Use simple distinguishing values, descriptive names and useful failure messages. Testability can reveal coupling.

**Apply** — Separate “negative scores are removed” from “ties preserve input order”. Use `[-1, 0, 2] → [0, 2]` for filtering and two named equal-score records for stability. Print the input, expected and actual order. Avoid a private test language if its parser becomes another implementation of the rule. [Test migration](walkthroughs.md#tests).

### R15

**Minute and hour counter · pp. 187–203 · PDF 175–191.** Source — define what a trailing window means before implementing it. Compare an event log scanned on reads, queues maintaining running totals and a bounded time-bucket representation. Separate the public counter, time advancement and bounded aggregation. Table 15.1 on p. 202 compares costs at 100 additions per second. Its figures describe the book’s scenario.

**Apply** — Sample the clock once per operation, pass that timestamp inward and test exact expiry, long idle gaps and repeated additions in one tick. The first two designs already have timestamp granularity. Minute buckets for an hour change which events near the oldest boundary count. One bucket of time uncertainty does not bound the percentage error in the count under bursty traffic. [Counterexample and migration](walkthroughs.md#counter).
