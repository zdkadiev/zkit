# Decide who may know and change the representation

*Clean Code*, ch. 6 (pp. 93–101).

## Trace an invariant through the public surface

Private fields with a getter and setter for every field still expose the storage model. Ask what callers really need to do (pp. 93–95). If a caller reads a balance, changes two counters and sets both back, the caller has to know every invariant and every possible intermediate state. Give the owner an operation with a defined result, including what happens on rejection. Inspect returned maps, slices, mutable references and retained input buffers for other ways to bypass it.

The trade-off on pp. 95–97 is about the direction of change.

| Likely change | Representation to try | Price to consider |
|---|---|---|
| Add calculations over a stable set of records | Plain values and functions or an exhaustive match | A new variant may require updating several consumers. |
| Add implementations of a stable behavior | A small Go interface or Rust trait implemented by each variant | A new required method affects every implementation. |
| Carry a fixed shape across a boundary | An explicit transfer record with the promised fields | A field added for persistence could become visible on the wire. Test the actual encoder. |
| Protect a transition involving multiple fields | A type with a cohesive operation and limited mutation rights | Creating wrappers for independent fields adds ceremony without protecting a rule. |

A record that validates itself but also exposes writable state can be misleading. A persistence helper on a record does not make that record the owner of all business policy (pp. 99–101).

## Go — a snapshot cannot rewrite history

The consumer wants the chosen labels and may sort them locally. Returning a slice directly exposes the backing array. Taking ownership on input and returning a copy on output protects both directions.

```go
package labels

import "testing"

type selection struct{ labels []string }

func selectLabels(labels []string) selection {
	return selection{labels: append([]string(nil), labels...)}
}

func (s selection) snapshot() []string {
	return append([]string(nil), s.labels...)
}

func TestSelectionDoesNotShareMutableStorage(t *testing.T) {
	input := []string{"north", "south"}
	s := selectLabels(input)
	input[0] = "west"
	out := s.snapshot()
	out[1] = "east"
	got := s.snapshot()
	if got[0] != "north" || got[1] != "south" {
		t.Fatalf("selection changed: %v", got)
	}
}
```

This shallow copy is enough for strings. Nested maps or buffers need a different ownership decision. A nil and an empty slice collapse here. If the wire distinguishes them, preserve that distinction. Where copies are costly and only a count is needed, expose the count.

## Rust — keep a state transition together

Two public fields for `available` and `held` would let a consumer change one without the other. Here capacity is fixed, only the held count changes and the module controls construction. No lock is required for this exclusive borrow.

```rust
mod stock {
    pub struct Stock {
        capacity: u32,
        held: u32,
    }

    impl Stock {
        pub fn new(capacity: u32) -> Self {
            Self { capacity, held: 0 }
        }

        pub fn available(&self) -> u32 {
            self.capacity - self.held
        }

        pub fn try_hold(&mut self, units: u32) -> bool {
            if units == 0 || units > self.available() {
                return false;
            }
            self.held += units;
            true
        }
    }
}

#[test]
fn refusal_leaves_the_last_unit_available() {
    let mut stock = stock::Stock::new(u32::MAX);
    assert!(stock.try_hold(u32::MAX - 1));
    assert!(!stock.try_hold(2));
    assert_eq!(stock.available(), 1);
    assert!(stock.try_hold(1));
    assert_eq!(stock.available(), 0);
    assert!(!stock.try_hold(0));
}
```

Use a typed error if callers handle a zero request differently from exhaustion. An exclusive reference protects this one value. Replicas of the same stock still need coordination.

## Inspect navigation by meaning

The navigation warning on pp. 97–100 concerns knowledge of collaborators’ internals. If a caller visits `session.store.pool.connection` to renew a lease, replacing the chain with four locals still couples it to the pool. Ask the owner to renew. Reading `event.address.city` from a deliberate transfer format or composing iterator transformations is different. Adding forwarders at every hop would make those paths harder to follow.
