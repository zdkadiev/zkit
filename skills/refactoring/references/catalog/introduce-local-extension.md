# Introduce Local Extension

Введение локального расширения · [Fowler, ch. 7](../chapters.md#f7) · p. 183

Several duration helpers live on different clients. A local wrapper supplies whole minutes and remaining seconds together.

**Steps.** Wrap the foreign value at ingress, implement missing queries and migrate clients. Unwrap only at the library boundary.

**Check and reconsider.** For these short intervals the test encodes minutes and seconds as MMSS so both components are checked. Preserve equality, units and conversion precision. One extra helper rarely pays for a wrapper.

**Compare** [Introduce Foreign Method](introduce-foreign-method.md), [Replace Inheritance with Delegation](replace-inheritance-with-delegation.md).

## Go

```go
package example

import (
	"testing"
	"time"
)

func before(seconds int) int {
	d := time.Duration(seconds) * time.Second
	return 100*int(d/time.Minute) + int(d%time.Minute/time.Second)
}

type span struct{ d time.Duration }

func (s span) minutes() int { return int(s.d / time.Minute) }
func (s span) seconds() int { return int(s.d % time.Minute / time.Second) }

func after(seconds int) int {
	s := span{time.Duration(seconds) * time.Second}
	return 100*s.minutes() + s.seconds()
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 0}, {59, 59}, {60, 100}, {61, 101}} {
		if got := before(tc.input); got != tc.want {
			t.Errorf("before(%d) = %d, want %d", tc.input, got, tc.want)
		}
		if got := after(tc.input); got != tc.want {
			t.Errorf("after(%d) = %d, want %d", tc.input, got, tc.want)
		}
	}
}
```

## Rust

```rust
use std::time::Duration;

fn before(seconds: i32) -> i32 {
    let d = Duration::from_secs(seconds as u64);
    (100 * (d.as_secs() / 60) + d.as_secs() % 60) as i32
}

struct Span(Duration);

impl Span {
    fn minutes(&self) -> i32 {
        (self.0.as_secs() / 60) as i32
    }
    fn seconds(&self) -> i32 {
        (self.0.as_secs() % 60) as i32
    }
}

fn after(seconds: i32) -> i32 {
    let s = Span(Duration::from_secs(seconds as u64));
    100 * s.minutes() + s.seconds()
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (59, 59), (60, 100), (61, 101)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
