# Diagnose a symptom before proposing a change

*Clean Code*, ch. 17 (pp. 285–315) and appendix C (pp. 409–410).

Use a family or ID to investigate one symptom. Follow the affected call and try to construct a failure or a plausible change a maintainer could get wrong. Explain the cost of the smallest repair and what evidence favors leaving it alone. Do not score a codebase or open a review thread just because an ID matches.

**Reading the index.** Page is the printed start of the chapter 17 entry. Tagged pages are the distinct printed pages carrying that bracketed ID in chapters 1–17. A dash means no such marker. Appendix C identifies the families, but its locators are unreliable. For example, it sends G22 to page 322 in appendix A. The definition starts on p. 298. For G23 the first marker is on p. 39 in chapter 3. The tables use the verified headings and markers throughout. The diagnoses and responses are adaptations.

## Comments, environment and functions

| ID | Page | Tagged pages | Signal | Check and response |
|---|---|---|---|---|
| C1 | 286 | 270, 272 | Change history in source | Use version history for the editing trail. Retain required notices and decision context that the diff cannot explain. |
| C2 | 286 | 272, 276, 283 | A note conflicts with behavior | Try the documented case. Fix the contract or implementation according to the agreed behavior before deleting evidence of a mismatch. |
| C3 | 286 | 275, 276, 278 | A paraphrase can drift | Remove narration already clear from the operation. Keep public guarantees and reasons for surprising choices. |
| C4 | 287 | — | A warning is hard to act on | Name the affected operation, trigger and consequence. A concise warning can save more time than a long background story. |
| C5 | 287 | — | Disabled implementation in a comment | Check whether it records an unresolved case. Recover the requirement as a test or issue, then remove the abandoned path. Preserve real examples. |
| E1 | 287 | — | Building depends on unwritten steps | Reproduce from a clean checkout. Encode the supported build and prerequisites once. Distinct target platforms may legitimately have different commands. |
| E2 | 287 | — | Checks depend on manual preparation | Provide a repeatable test entry point with isolated setup and cleanup. Keep expensive or environment-dependent suites identifiable. |
| F1 | 288 | 231 | Callers swap or repeatedly reconstruct inputs | Group values that form one concept or split distinct operations. Leave natural tuples and conventional context arguments clear. |
| F2 | 288 | — | A parameter changes unexpectedly | Return a value or name the mutating receiver. Keep explicit writers, reusable buffers and exclusive mutable borrows when they express the contract. |
| F3 | 288 | — | A boolean selects a second job | Name the two commands if callers cannot tell which effects will run. A boolean value being recorded is ordinary data. |
| F4 | 288 | 268, 277 | A function has no apparent users | Check public consumers, registrations, generated references and build variants before removal. Deprecate a supported entry point deliberately. |

## General — contract and structure

| ID | Page | Tagged pages | Signal | Check and response |
|---|---|---|---|---|
| G1 | 288 | 270 | Embedded languages obscure each other | Separate substantial queries or templates when escaping and tooling suffer. A short query near its bindings can clarify the contract. |
| G2 | 288 | 268, 269 | A natural case surprises a caller | Check examples, names and the documented domain. Add the supported behavior or explicitly narrow the promise. Keep ambiguous cases open. |
| G3 | 289 | 269 | An edge produces a different outcome | Try equality and its neighbors, empty input and the last representable value. Establish inclusive or exclusive semantics before changing a comparison. |
| G4 | 289 | 272 | A guard or check is disabled | Reproduce what it caught and restore protection. For a justified suppression, limit its scope and record equivalent coverage or the removal condition. |
| G5 | 289 | 124, 272, 276, 280, 283 | One rule has to be fixed in several places | Make one implementation authoritative if both must evolve together. Similar text under different policies can stay separate. |
| G6 | 290 | 99, 273, 275, 279, 282, 283 | A general API leaks a particular implementation | Move variant-specific details to that variant. Keep the shared promise visible where all consumers rely on it. |
| G7 | 291 | 273 | A stable abstraction must import its special cases | Move assembly or selection to the caller when implementations vary independently. A closed enum deliberately owns its variants. |
| G8 | 291 | 275 | Callers must know too many internals | Expose the smallest useful operation and hide mutation rights. Keep fields visible on intentional exchange records when consumers need them. |
| G9 | 292 | 262, 275, 276, 277, 278 | A branch appears unreachable | Prove the state impossible under supported inputs. Remove the branch or model the missing case. Lack of test coverage alone proves neither. |

## General — locality and responsibility

| ID | Page | Tagged pages | Signal | Check and response |
|---|---|---|---|---|
| G10 | 292 | 80, 275 | Definitions are far from their use | Shorten variable scope and group related helpers. Preserve a clear resource lifetime and the project’s reading order. |
| G11 | 292 | 259, 275, 278, 281 | Similar operations use different conventions | Check whether the difference carries meaning. Align accidental variation without silently changing supported behavior. |
| G12 | 293 | 276, 277, 278, 283 | Scaffolding distracts from the decision | Remove empty indirection, stale imports and obsolete defaults after checking hooks and generated entry points. |
| G13 | 293 | 277, 278 | Unrelated modules change or build together | Locate the incidental shared symbol or dependency. Move it to its real owner without creating a catch-all utilities package. |
| G14 | 293 | 278, 281 | A function repeatedly reaches into another type | Move a rule to the state owner when it protects an invariant. A formatter or projection may properly consume plain records. |
| G15 | 294 | 278 | A selector hides different operations | Trace each mode’s preconditions and effects. Offer named entry points when they differ. Keep a domain choice explicit if the caller really selects it. |
| G16 | 295 | 279 | A compact expression hides policy | Name the decision and units, then walk a counterexample. Retain a familiar idiom if expanding it obscures the calculation. |
| G17 | 295 | 279, 299 | A change lands in an unexpected module | Ask who knows the rule and who would have to change it. Prefer that owner to whichever utility is easiest to import. |
| G18 | 296 | 279, 280 | A fixed global call prevents variation | Pass a dependency or make it a method if behavior depends on state or environment. Leave stable, pure calculations as free functions. |

## General — intent and decisions

| ID | Page | Tagged pages | Signal | Check and response |
|---|---|---|---|---|
| G19 | 296 | 279, 280, 281 | A reader must evaluate the whole expression mentally | Give meaningful intermediate results names. Preserve short-circuit evaluation when a later operation can fail or has effects. |
| G20 | 297 | 280 | The verb promises less than the function does | Expose creation, mutation, units and return semantics in the call. A public rename may need a migration. |
| G21 | 297 | 280 | A patch adds another unexplained special case | State the invariant, trace a small failing example and compare against a simple model. Preserve a verified optimization until its cost is known. |
| G22 | 298 | 282 | One module guesses another’s limit or order | Have the owner supply the value, capability or type explicitly. Test that changing it reaches the consumer. |
| G23 | 299 | 39, 231, 282 | The same dispatch recurs for each new variant | Consider a small interface or trait for open variation. Keep a single exhaustive match for closed choices and account for unknown wire values. |
| G24 | 299 | 283 | Local spelling or layout surprises the team | Follow the project’s formatter and idioms. Separate broad mechanical migration from a behavior change. |
| G25 | 300 | 283 | A literal carries hidden meaning | Name a protocol tag, unit conversion or business limit at its owner. A conventional zero in an emptiness test can stand alone. |
| G26 | 301 | — | Code relies on an approximation | Specify cardinality, rounding, overflow and concurrent updates where relevant. Test the smallest input that violates the assumption. |
| G27 | 301 | — | A rule survives only if everyone remembers it | Encode a costly invariant in a type, restricted operation or constraint. Weigh enforcement cost against a low-risk convention. |

## General — control flow and dependencies

| ID | Page | Tagged pages | Signal | Check and response |
|---|---|---|---|---|
| G28 | 301 | 257 | A compound predicate hides a domain rule | Name the decision if that reveals policy. Keep a direct comparison close to the use when it already reads clearly. |
| G29 | 302 | 258 | Negation reverses the reader’s reasoning twice | Use the positive concept or an early guard. Keep familiar error checks such as `err != nil`. |
| G30 | 302 | 258 | Independent tasks share one function | Split work that changes for unrelated reasons. Keep a coherent sequence visible when extracting steps would hide their ordering. |
| G31 | 302 | 259 | Success depends on a remembered call sequence | Pass the result of preparation into use, combine the calls or model the state. Keep valid protocols explicit, especially cancellation and cleanup. |
| G32 | 303 | 260 | A structure looks interchangeable but is not | Expose the reason for the grouping or order, preferably through dependencies. Drop distinctions with no consequence. |
| G33 | 304 | 261 | Off-by-one corrections recur in several branches | Choose one interval convention and translate at a single edge. Verify both endpoints, the empty range and overflow. |
| G34 | 304 | 36, 99 | Workflow and byte-level details alternate | Keep peer steps together and give necessary detail a lower-level name. Inline an extraction that only adds a jump. |
| G35 | 306 | 83 | Policy defaults are buried in infrastructure | Choose configurable values where the policy is known and pass them down. Fixed format constants can live with the decoder. |
| G36 | 306 | 98 | A consumer traverses a collaborator’s internals | Request the operation from the owner. Distinguish a deliberate value record or fluent pipeline from knowledge of a mutable object graph. |

## Java advice translated to Go and Rust

| ID | Page | Tagged pages | Signal | Check and response |
|---|---|---|---|---|
| J1 | 307 | 270 | Imports dominate the file | The Java text favors wildcard imports. Prefer clear provenance and local tooling in Go and Rust. Avoid importing an entire namespace just to shorten a list. |
| J2 | 307 | 271 | A type relationship exists only to acquire constants | Put constants beside the concept and qualify them where used. A trait constant is appropriate when each implementation supplies a capability. |
| J3 | 308 | 275, 276 | Integers stand for a finite set of states | Use a Rust enum with exhaustive matching or a named Go type with validation. Go constants alone do not close the set. Handle unknown external values. |

## Names

| ID | Page | Tagged pages | Signal | Check and response |
|---|---|---|---|---|
| N1 | 309 | 259, 271, 272, 274, 277, 278, 279, 282, 283 | A reader has to follow assignments to discover meaning | Name the role and any necessary unit. Avoid length that merely restates the enclosing type. |
| N2 | 311 | 271 | An interface name commits to storage details | Use the consumer’s vocabulary for a capability. Name a concrete adapter for the technology when that distinction helps. |
| N3 | 311 | 276, 278 | The team already has a term for this | Use established domain or technical language. Verify the semantics before borrowing a pattern name. |
| N4 | 312 | 258, 280 | Two plausible interpretations lead to different calls | Contrast roles such as requested and granted, or bytes and characters. Use different types for consequential swaps. |
| N5 | 312 | 23, 214 | A short name outlives its context | Use searchable names across long scopes. Keep familiar short indices and receivers where meaning stays local. |
| N6 | 312 | 257 | A name encodes a representation that may change | Drop stale type prefixes. Keep units and protocol distinctions that affect correct use. |
| N7 | 313 | 258 | A harmless-sounding query performs an effect | Name the effect or separate the operation. Keep atomic read-modify-write semantics together where splitting would race. |

## Tests

| ID | Page | Tagged pages | Signal | Check and response |
|---|---|---|---|---|
| T1 | 313 | 268, 269 | A supported outcome has no check | Enumerate meaningful decisions, including refusal and partial success. Add the smallest test that observes each risky outcome. |
| T2 | 313 | 268 | The team cannot tell which paths run | Inspect branch or statement coverage to find gaps. Try a broken implementation before treating an executed line as protected. |
| T3 | 313 | 269 | A simple case was dismissed | Add a cheap example when it documents a promise or catches a likely mistake. Avoid restating private assignments. |
| T4 | 313 | — | A skipped check hides a disputed expectation | Identify the unresolved rule or environment issue. Settle it, restore the check or track a specific reason it cannot run. |
| T5 | 314 | 269 | Only middle values are tested | Try below, equal and above, first and last, zero and empty. Use representable neighbors in the domain’s units. |
| T6 | 314 | 269 | A patch addresses one observed failing value | Probe adjacent values, symmetric cases and other callers of the same rule. Add a bounded enumeration where useful. |
| T7 | 314 | 269 | Several failures move together | Group by input shape, state or schedule and isolate the smallest common cause. Check that shared setup is not the source. |
| T8 | 314 | 269 | Coverage has an unexpected gap or pattern | Compare reached branches with failure cases. An impossible condition, weak fixture or changed denominator can explain the result. |
| T9 | 314 | — | A slow suite is frequently bypassed | Measure the slow path, isolate shared setup and keep fast checks handy. Preserve slower integration evidence for real boundary risks. |

## From a signal to a finding

**Go — G22, G26, G33 and T5.** The renderer supplies the page height. A paginator using a second default drifts when that height changes. Even with the correct height, adding `height - 1` before division can overflow. Check the last representable count and an invalid height. Keep the arithmetic local when it is used once.

```go
package layout

import (
	"math"
	"testing"
)

func pageCount(rows, height uint64) (uint64, bool) {
	if height == 0 {
		return 0, false
	}
	pages := rows / height
	if rows%height != 0 {
		pages++
	}
	return pages, true
}

func TestPageBoundaries(t *testing.T) {
	for _, tc := range []struct {
		rows, height, want uint64
		valid              bool
	}{
		{0, 5, 0, true},
		{4, 5, 1, true},
		{5, 5, 1, true},
		{6, 5, 2, true},
		{6, 3, 2, true},
		{1, 0, 0, false},
		{math.MaxUint64, 2, 1 << 63, true},
	} {
		got, ok := pageCount(tc.rows, tc.height)
		if got != tc.want || ok != tc.valid {
			t.Errorf("%+v: got %d, valid %t", tc, got, ok)
		}
	}
}
```

**Rust — J3, G23 and G27.** An internal state machine has two commands. A new external tag must never activate the fallback action. Reject it at the boundary, then match the closed set inside. A trait per command would make this two-case decision harder to inspect.

```rust
enum Command {
    Pause,
    Resume,
}

fn decode(tag: u8) -> Result<Command, u8> {
    match tag {
        1 => Ok(Command::Pause),
        2 => Ok(Command::Resume),
        unknown => Err(unknown),
    }
}

fn running_after(tag: u8) -> Result<bool, u8> {
    Ok(match decode(tag)? {
        Command::Pause => false,
        Command::Resume => true,
    })
}

#[test]
fn unknown_commands_do_not_resume_work() {
    assert_eq!(running_after(1), Ok(false));
    assert_eq!(running_after(2), Ok(true));
    assert_eq!(running_after(3), Err(3));
}
```
