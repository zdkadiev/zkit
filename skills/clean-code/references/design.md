# Find the responsibility and the cost of changing it

*Clean Code*, ch. 10 (pp. 135–151) and ch. 11 (pp. 153–170).

## Map a change before drawing a boundary

1. **Name the decision and its owner.** Trace a successful request and a failure. Record who validates, who decides, who mutates state and who releases it. Name one invariant that must hold across the calls. Independent actors changing unrelated rules inside the same module suggest a split (pp. 136–140).
2. **Check cohesion.** Group operations that use the same state to uphold the same promise. If most operations touch disjoint subsets of fields, try moving one responsibility and its tests together (pp. 140–147). If the split needs a shared writable record or a required call sequence, it may have distributed the invariant. A stateless function can already be a cohesive unit.
3. **Locate real variation.** Walk a plausible second implementation or new policy through callers (pp. 147–151). Compare a direct call, a parameter, a small interface or trait, and a closed enum. Keeping the current representation is reasonable when the proposed variation is imaginary. For broader dependency decisions see [Clean Architecture](../../clean-architecture/SKILL.md).
4. **Separate assembly from operation.** Open clients, choose settings and wire collaborators at an entry point when building them inside the decision hides dependencies (pp. 154–157). If lifetime is per request, inject a factory only where creating and releasing that resource really belongs. Avoid a global registry that turns explicit inputs into ambient dependencies.

## Go — a consumer needs one coherent observation

A route planner needs a distance estimate. An SDK session that opens inside the rule makes failure and tests depend on networking. A small consumer interface works when there are real provider implementations. A single function parameter would work for one operation too.

```go
package routes

import (
	"errors"
	"testing"
)

type estimator interface {
	DistanceMeters(destination string) (uint64, error)
}

func inRange(source estimator, destination string, maxMeters uint64) (bool, error) {
	meters, err := source.DistanceMeters(destination)
	if err != nil {
		return false, err
	}
	return meters <= maxMeters, nil
}

type estimate struct {
	meters uint64
	err    error
}

func (e estimate) DistanceMeters(string) (uint64, error) {
	return e.meters, e.err
}

func TestInRange(t *testing.T) {
	offline := errors.New("offline")
	if ok, err := inRange(estimate{err: offline}, "pier", 500); ok || !errors.Is(err, offline) {
		t.Fatalf("unavailable estimate: %t, %v", ok, err)
	}
	if ok, err := inRange(estimate{meters: 500}, "pier", 500); !ok || err != nil {
		t.Fatalf("at limit: %t, %v", ok, err)
	}
	if ok, err := inRange(estimate{meters: 501}, "pier", 500); ok || err != nil {
		t.Fatalf("outside: %t, %v", ok, err)
	}
}
```

Construct the real estimator once at the lifetime its client supports. If callers already have the distance, a pure comparison suffices. The test verifies local policy. A real adapter still has to convert units and preserve provider failures.

## Rust — compose independent changes

Packing rules vary between partners. One accepts weights up to and including a cap. Another requires a positive whole number of standard packs. Output formats are a fixed pair. A trait lets another module supply a rule without editing the planner. An enum gives each format a visible branch. Putting both dimensions in a hierarchy would multiply the combinations.

```rust
trait Packing {
    fn accepts(&self, grams: u32) -> bool;
}

struct MaxWeight(u32);

impl Packing for MaxWeight {
    fn accepts(&self, grams: u32) -> bool {
        grams <= self.0
    }
}

struct WholePacks(std::num::NonZeroU32);

impl Packing for WholePacks {
    fn accepts(&self, grams: u32) -> bool {
        grams > 0 && grams.is_multiple_of(self.0.get())
    }
}

enum Format {
    Plain,
    Tagged,
}

fn label(rule: &impl Packing, grams: u32, format: Format) -> Option<String> {
    if !rule.accepts(grams) {
        return None;
    }
    Some(match format {
        Format::Plain => grams.to_string(),
        Format::Tagged => format!("weight_g={grams}"),
    })
}

#[test]
fn formats_share_one_admission_decision() {
    let rule = MaxWeight(50);
    assert_eq!(label(&rule, 50, Format::Plain).as_deref(), Some("50"));
    assert_eq!(
        label(&rule, 50, Format::Tagged).as_deref(),
        Some("weight_g=50")
    );
    assert_eq!(label(&rule, 51, Format::Plain), None);
    assert_eq!(label(&rule, 51, Format::Tagged), None);
}

#[test]
fn partner_can_require_complete_packs() {
    let rule = WholePacks(std::num::NonZeroU32::new(25).unwrap());
    assert_eq!(label(&rule, 0, Format::Plain), None);
    assert_eq!(label(&rule, 24, Format::Plain), None);
    assert_eq!(label(&rule, 75, Format::Plain).as_deref(), Some("75"));
}
```

Use a typed parameter alone if every known partner differs only in the weight limit. The trait buys something when the *calculation* varies. Borrow the rule for the call. Sharing it across workers or selecting it dynamically introduces different lifetime and dispatch choices.

## Evolve the system without hiding its behavior

The discussion of persistence, proxies and aspects (pp. 157–166) raises a practical question. If a decorator provides tracing, retries or transactions, can a caller bypass it? Order matters. Retrying around a committed effect can duplicate it. Test the assembled path as well as the isolated rule. Keep correctness-critical ordering explicit.

Start with a working slice through the real boundaries (pp. 166–169). Delay reversible technology choices until evidence favors one, and address expensive compatibility or ownership decisions before consumers depend on them. Prefer team standards and domain vocabulary where they clarify behavior. A dedicated language or framework needs enough recurring decisions to justify tooling, migration and training. A package split alone gives no reason for a new process.
