# Write the test that could expose the mistake

*Clean Code*, ch. 9 (pp. 121–133).

## Choose the observation first

Turn a promise into a setup, one meaningful action and an observable result. A test for a refused operation should often assert both the refusal and the absence of an effect. One concept can require several assertions (pp. 130–132). Split independent reasons for failure or give cases names so a failure tells the reader what broke.

For new behavior, the chapter’s TDD discipline (p. 122) alternates a small failing example, just enough implementation to pass, then cleanup under a green suite. Confirm the failure is about the intended behavior. For an existing feature, first write a passing characterization. For a bug, reproduce the failure separately before repairing it. A documentation-only edit may need a link or example check instead of a new unit test.

Keep the test readable as the production API changes (pp. 123–130). Prefer domain terms, visible inputs and literal expected values. Hide uninteresting setup, keep consequential defaults in sight and avoid reimplementing the algorithm in the assertion. A test-only helper may favor clarity over throughput. It must still be correct enough to catch the defect.

## Go — a test double that observes one effect

The risk is writing an invalid key. Returning an error after writing it would pass a test that only inspected the error. A local callback captures the effect without requiring a storage framework.

```go
package imports

import (
	"errors"
	"testing"
)

var errEmptyKey = errors.New("empty key")

func saveKey(key string, write func(string) error) error {
	if key == "" {
		return errEmptyKey
	}
	return write(key)
}

func TestSaveKey(t *testing.T) {
	offline := errors.New("offline")
	for _, tc := range []struct {
		name, key         string
		writeErr, wantErr error
		writes            int
	}{
		{"reject before writing", "", nil, errEmptyKey, 0},
		{"persist once", "k", nil, nil, 1},
		{"propagate write failure", "k", offline, offline, 1},
	} {
		t.Run(tc.name, func(t *testing.T) {
			calls := 0
			err := saveKey(tc.key, func(key string) error {
				calls++
				if key != tc.key {
					t.Fatalf("wrote %q, want %q", key, tc.key)
				}
				return tc.writeErr
			})
			if !errors.Is(err, tc.wantErr) || calls != tc.writes {
				t.Fatalf("error %v, writes %d", err, calls)
			}
		})
	}
}
```

Calling the writer unconditionally should fail the first case. Suppressing its error should fail the last. These observations cannot establish durability, isolation or rollback in a database. Test those promises at the real [boundary](boundaries.md).

## Rust — deterministic time at a boundary

A lease is valid up to, but excluding, its deadline. Pass both times in the same unit and time domain. Advancing a real clock in the test makes equality hard to reach and a scheduler delay can change the outcome.

```rust
use std::time::Duration;

fn valid_at(elapsed: Duration, ttl: Duration) -> bool {
    elapsed < ttl
}

#[test]
fn expires_at_the_first_disallowed_instant() {
    let ttl = Duration::from_secs(2);
    let tick = Duration::from_nanos(1);
    assert!(valid_at(ttl - tick, ttl));
    assert!(!valid_at(ttl, ttl));
    assert!(!valid_at(ttl + tick, ttl));
}

#[test]
fn zero_lifetime_never_admits_work() {
    assert!(!valid_at(Duration::ZERO, Duration::ZERO));
}
```

A change from `<` to `<=` is caught at equality. These tests do not validate how production computes elapsed time or which timestamp it starts from.

## Keep the feedback trustworthy

F.I.R.S.T. (pp. 132–133) translates into fast routine checks, independence, repeatability, self-validating results and tests written while they can still influence the design.

- Give each run its own state. Inject time or randomness where it changes the outcome. For generated cases, retain a failing input or reproducible seed. For races, control the relevant interleaving and verify the invariant.
- Keep a small fast path for local iteration and run slower integration tests where assumptions meet real components. Isolating a test by mocking the very behavior at risk removes its value.
- Use coverage to find unvisited conditions. Try a wrong sign, an omitted cleanup or a second call. A covered line without a discriminating assertion can remain wrong. Report skipped checks and investigate flakes instead of rerunning until green.
