# Dependencies, organization and assembly

Hombergs, ch. 2 (pp. 11–18), ch. 3 (pp. 19–25), ch. 9 (pp. 77–84) and ch. 10 (pp. 85–92). For interface segregation see also ch. 6 (pp. 48–50).

Martin, ch. 5 (PDF pp. 64–67), ch. 8 (PDF pp. 90–96), ch. 9 (PDF pp. 97–102), ch. 10 (PDF pp. 103–106), ch. 11 (PDF pp. 107–112), ch. 26 (PDF pp. 262–268) and Simon Brown's ch. 34 (PDF pp. 350–359).

## Trace two different directions

Suppose a dispatcher offers a parcel to a carrier. The carrier SDK changes often. The dispatch policy needs only a quote with agreed units, expiry and failure semantics.

| Question | Dispatch example |
|---|---|
| Who calls whom at runtime? | HTTP handler → dispatch operation → carrier adapter → SDK |
| Which code knows which types? | Handler uses the dispatch API. Dispatch defines the quote it needs. The adapter translates from the SDK to that contract. |
| Who selects the implementation? | Startup passes the configured adapter to dispatch and connects the handler. |

A driving adapter initiates a use case through an **input port**, the supported operation. A public function can express that entry point. An **output port** describes a capability the application needs from a driven adapter. A function parameter, Go interface or Rust trait can do this. One adapter can play both roles, as with receiving a command and later pushing a notification.

The dependency rule concerns source knowledge. With Go's structural interfaces the adapter can satisfy the caller's interface implicitly. The useful test is whether the rule can be built and understood without importing the SDK. An injected interface returning `sdk.Quote` still binds policy to the SDK. Moving the interface into a package called `core` changes nothing about that leak. An adapter absorbs representational changes, while a genuine change to the meaning of a quote can still require a policy change.

## Go example — a port that earns its place

Two carriers publish local timetables in different units. Dispatch tries routes in preference order and stops at the first one within the time budget. A function supplies transit times on demand. The adapter below handles a carrier's whole-minute feed. A missing route has no service. The inputs are already loaded, so this contract has no network errors to hide.

```go
package dispatch

import (
	"testing"
	"time"
)

type transitTime func(route string) (time.Duration, bool)

func firstOnTime(routes []string, budget time.Duration, lookup transitTime) (string, bool) {
	for _, route := range routes {
		if d, ok := lookup(route); ok && d <= budget {
			return route, true
		}
	}
	return "", false
}

func fromMinutes(feed map[string]uint16) transitTime {
	return func(route string) (time.Duration, bool) {
		minutes, ok := feed[route]
		return time.Duration(minutes) * time.Minute, ok
	}
}

func TestFirstOnTime(t *testing.T) {
	lookup := fromMinutes(map[string]uint16{"rail": 61, "road": 60, "air": 15})
	got, ok := firstOnTime([]string{"sea", "rail", "road", "air"}, time.Hour, lookup)
	if !ok || got != "road" {
		t.Fatalf("got (%q, %t), want road at the exact limit", got, ok)
	}
}
```

The test would catch treating missing service as zero duration, confusing units, excluding the exact limit or choosing the fastest route over the first eligible one. If both feeds are already normalized before this decision, pass the values directly and omit the callback.

## Choose a contract by its client

A report that must open and release a consistent snapshot needs that lifetime guaranteed. A single scoped operation or a pair of related methods can express it. Giving the reader delete and migration methods ties its tests to unrelated changes. Splitting every method into its own interface can obscure which operations must use the same snapshot. One implementation can satisfy multiple clients.

Look beyond method lists. If a reader brings in a full reporting framework and its image library just to get a date, an unrelated rendering update can still force a rebuild. Inspect the [component dependencies](components.md) as well as the interface. Inverting a dependency pays most when the implementation is volatile. Wrapping a stable duration type behind an interface rarely changes what a future edit costs.

Hombergs names the following principles in chapter 2, footnote 11. Martin develops both at architectural scale.

- **Open–Closed.** Identify the specific variation worth isolating. New carrier integrations can supply the same quote contract without changing the selection rule. For a fixed set of dispatch outcomes, an exhaustive match can be preferable because a new outcome should force each caller to consider it. See Robert C. Martin, [An Open and Closed Case](https://blog.cleancoder.com/uncle-bob/2013/03/08/AnOpenAndClosedCase.html).
- **Liskov Substitution.** A replacement cannot demand more from a valid caller or promise less in return. Preserve invariants and behavior over time, including errors and effects the client relies on. A cache returning expired quotes breaks a promise of validity even when the fields match. Test a quote exactly at expiry through both providers. If the promise really differs, expose that difference instead of substituting silently. See Liskov and Wing, [A Behavioral Notion of Subtyping](https://www.cs.cmu.edu/~wing/publications/LiskovWing94.pdf), section 5.2, figure 4.

The same applies across services. If every caller branches on a provider name to interpret a successful response, isolate the translation at the adapter. If that provider cannot meet the promise, give callers an explicit capability choice. No translator can make a provisional quote binding.

## Make the code easy to find and hard to misuse

Grouping by layer makes technical conventions visible, but can scatter a feature across wide packages. Grouping by feature keeps changes local, but can hide which dependencies cross the boundary. A hybrid can name a feature and its few distinct adapters. Use operation names a maintainer would search for. Choose the shallowest arrangement that makes ownership and permitted access clear.

Start with visibility. Keep implementation details unexported in Go or private to a Rust module. Use Go's `internal` for subtree import restrictions or Rust's `pub(crate)` for crate-wide access where appropriate. Neither prevents all unwanted dependencies within its allowed scope. If a violation keeps recurring, a focused dependency check can help. Ensure it selects real modules after a rename and fails on a forbidden import. Separate build modules can enforce a stable dependency graph and allow isolated builds at the cost of more configuration, public surfaces and conversions.

## Assemble at the edge

A composition root such as `main` can read configuration, construct clients, inject collaborators, register routes and own cleanup. It naturally knows several concrete implementations. Moving that knowledge into business logic to shorten startup code makes tests and changes harder.

Injection supplies a collaborator. Inversion determines who defines the contract. Passing a concrete SDK client into a constructor accomplishes the first. A CLI, server and test harness can each assemble the same policy with different adapters. Keep their configuration choices out of the rule.

Plain constructors make the graph visible. Framework discovery saves wiring when conventions are reliable, but can silently load an unwanted adapter in a test. Explicit configuration per feature gives more control at the cost of maintenance. Use the existing mechanism when it is clear which implementation will run. Injecting a clock value or a function may solve the entire problem.
