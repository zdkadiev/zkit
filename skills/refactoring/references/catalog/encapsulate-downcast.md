# Encapsulate Downcast

Инкапсуляция нисходящего приведения типа · [Fowler, ch. 10](../chapters.md#f10) · p. 325

Every caller inspects an untyped payload for an integer. A typed reader localizes the check.

**Steps.** Collect actual runtime shapes, introduce a typed accessor with the same failure channel, move the cast inside and redirect callers.

**Check and reconsider.** A negative selector supplies text. Verify wrong type and zero separately. Keep generic access for genuinely heterogeneous consumers.

**Compare** [Extract Interface](extract-interface.md), [Replace Error Code with Exception](replace-error-code-with-exception.md).

## Go

```go
package example

import "testing"

func payload(n int) any {
	if n < 0 {
		return "bad"
	}
	return n
}

func before(selector int) int {
	v, ok := payload(selector).(int)
	if !ok {
		return -1
	}
	return v
}

func number(n int) (int, bool) {
	v, ok := payload(n).(int)
	return v, ok
}

func after(selector int) int {
	v, ok := number(selector)
	if !ok {
		return -1
	}
	return v
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{-1, -1}, {0, 0}, {2, 2}} {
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
use std::any::Any;
fn payload(n: i32) -> Box<dyn Any> {
    if n < 0 {
        Box::new("bad")
    } else {
        Box::new(n)
    }
}

fn before(selector: i32) -> i32 {
    payload(selector)
        .downcast_ref::<i32>()
        .copied()
        .unwrap_or(-1)
}

fn number(n: i32) -> Option<i32> {
    payload(n).downcast_ref::<i32>().copied()
}

fn after(selector: i32) -> i32 {
    number(selector).unwrap_or(-1)
}

#[test]
fn behavior() {
    for (input, want) in [(-1, -1), (0, 0), (2, 2)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
