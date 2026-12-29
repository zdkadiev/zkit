# Rename Method

Переименование метода · [Fowler, ch. 10](../chapters.md#f10) · p. 290

A generic conversion name hides output units. A precise name prevents accidental double conversion.

**Steps.** Find implementers and indirect references. Introduce the new name, forward from the old API, migrate callers and remove the bridge only when permitted.

**Check and reconsider.** Verify a minute becomes sixty seconds. Check reflection, generated bindings and downstream interfaces before retiring a published name.

**Compare** [Hide Method](hide-method.md), [Extract Method](extract-method.md).

## Go

```go
package example

import "testing"

func convert(n int) int { return n * 60 }

func before(minutes int) int { return convert(minutes) }

func secondsFromMinutes(n int) int { return n * 60 }

func after(minutes int) int { return secondsFromMinutes(minutes) }

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 0}, {1, 60}, {3, 180}} {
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
fn convert(n: i32) -> i32 {
    n * 60
}

fn before(minutes: i32) -> i32 {
    convert(minutes)
}

fn seconds_from_minutes(n: i32) -> i32 {
    n * 60
}

fn after(minutes: i32) -> i32 {
    seconds_from_minutes(minutes)
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (1, 60), (3, 180)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
