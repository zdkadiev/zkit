# Replace Constructor with Factory Method

Замена конструктора фабричным методом · [Fowler, ch. 10](../chapters.md#f10) · p. 321

Repeated construction encodes a unit conversion. A named creation function makes the accepted unit explicit.

**Steps.** Add a factory forwarding to the current constructor. Move conversion into it and migrate clients. Restrict direct creation only where compatible.

**Check and reconsider.** Preserve defaults, allocation identity and overflow behavior. A factory with no creation decision may add noise.

**Compare** [Remove Setting Method](remove-setting-method.md), [Change Value to Reference](change-value-to-reference.md).

## Go

```go
package example

import "testing"

type duration struct{ seconds int }

func before(minutes int) int { return duration{minutes * 60}.seconds }

func fromMinutes(n int) duration { return duration{seconds: n * 60} }

func after(minutes int) int { return fromMinutes(minutes).seconds }

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 0}, {1, 60}, {5, 300}} {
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
struct Duration {
    seconds: i32,
}

fn before(minutes: i32) -> i32 {
    Duration {
        seconds: minutes * 60,
    }
    .seconds
}

impl Duration {
    fn from_minutes(n: i32) -> Self {
        Self { seconds: n * 60 }
    }
}

fn after(minutes: i32) -> i32 {
    Duration::from_minutes(minutes).seconds
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (1, 60), (5, 300)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
