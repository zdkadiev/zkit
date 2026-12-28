# Adapter · Адаптер

GoF pp. 173–177 · Head First pp. 272–275 · Shvets pp. 154–157

**Evidence.** A replacement supplier speaks a different protocol but carries enough information to satisfy the caller. List the meanings of identity, units, errors, acknowledgement and ordering on both sides. A matching signature can conceal lost information.

**Collaboration.** In zkit’s sensor example, suppose a second sampler reports millidegrees. Translate its activation token, counter and value into the I-1 reading. B-2 still owns MC-1. Check the active registration before comparing sequences, then replace sequence and temperature together. Gaps are legal. Removal or restart discards the old reading, and reset or rollover requires a fresh registration. Keep the existing shared registration limit (DC-1) and preallocated receive path (DC-2).

**Reject a lossy fit.** A physical sensor ID alone cannot distinguish a delayed R7 frame from an R8 frame. Looking up today’s registration would relabel stale data. Require a trustworthy activation binding or reject the source. Use a [Facade](facade.md) for a simpler workflow. Remove translation when contracts converge and compatibility tests still pass.

**Refactor.** Capture the native path’s accept decisions and current readings. Translate one input format at the edge, then replay delayed, reordered and duplicate deliveries against both paths. Keep one acceptance rule. The examples model one serialized slot and an already decoded frame. Actual allocation and concurrency guarantees need target-side checks.

```go
package sensor

import "testing"

type frame struct {
	activation, counter uint64
	milliC              int32
}
type reading struct {
	registration, sequence uint64
	celsius                float64
}

func adapt(f frame) reading {
	return reading{f.activation, f.counter, float64(f.milliC) / 1000}
}

type slot struct {
	active  uint64
	current reading
	seen    bool
}

func (s *slot) accept(r reading) bool {
	if r.registration != s.active {
		return false
	}
	if s.seen && r.sequence <= s.current.sequence {
		return false
	}
	s.current, s.seen = r, true
	return true
}

func TestDeliveries(t *testing.T) {
	s := slot{active: 8}
	for _, tc := range []struct {
		input  frame
		accept bool
		want   reading
	}{
		{frame{8, 1, 20000}, true, reading{8, 1, 20}},
		{frame{8, 3, 21000}, true, reading{8, 3, 21}},
		{frame{7, 99, 30000}, false, reading{8, 3, 21}},
		{frame{8, 2, 19000}, false, reading{8, 3, 21}},
		{frame{8, 3, 21000}, false, reading{8, 3, 21}},
		{frame{8, 3, 99000}, false, reading{8, 3, 21}},
	} {
		if s.accept(adapt(tc.input)) != tc.accept || s.current != tc.want {
			t.Fatal(tc.input, s)
		}
	}
	s = slot{active: 9}
	if s.accept(adapt(frame{8, 4, 30000})) || s.seen {
		t.Fatal("retired first frame")
	}
	if !s.accept(adapt(frame{9, 0, -500})) || s.current != (reading{9, 0, -0.5}) {
		t.Fatal(s)
	}
}
```

```rust
#[derive(Debug, PartialEq)]
struct Reading {
    registration: u64,
    sequence: u64,
    celsius: f64,
}

fn adapt((activation, counter, milli_c): (u64, u64, i32)) -> Reading {
    Reading {
        registration: activation,
        sequence: counter,
        celsius: f64::from(milli_c) / 1000.0,
    }
}

struct Slot {
    active: u64,
    current: Option<Reading>,
}

impl Slot {
    fn accept(&mut self, r: Reading) -> bool {
        if r.registration != self.active {
            return false;
        }
        if let Some(old) = &self.current {
            if r.sequence <= old.sequence {
                return false;
            }
        }
        self.current = Some(r);
        true
    }
}

#[test]
fn deliveries() {
    let mut s = Slot {
        active: 8,
        current: None,
    };
    for (input, accepted, sequence, celsius) in [
        ((8, 1, 20000), true, 1, 20.0),
        ((8, 3, 21000), true, 3, 21.0),
        ((7, 99, 30000), false, 3, 21.0),
        ((8, 2, 19000), false, 3, 21.0),
        ((8, 3, 21000), false, 3, 21.0),
        ((8, 3, 99000), false, 3, 21.0),
    ] {
        assert_eq!(s.accept(adapt(input)), accepted);
        assert_eq!(
            s.current,
            Some(Reading {
                registration: 8,
                sequence,
                celsius
            })
        );
    }
    s = Slot {
        active: 9,
        current: None,
    };
    assert!(!s.accept(adapt((8, 4, 30000))));
    assert_eq!(s.current, None);
    assert!(s.accept(adapt((9, 0, -500))));
    assert_eq!(
        s.current,
        Some(Reading {
            registration: 9,
            sequence: 0,
            celsius: -0.5
        })
    );
}
```
