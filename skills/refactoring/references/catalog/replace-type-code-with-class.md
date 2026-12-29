# Replace Type Code with Class

Замена кода типа классом · [Fowler, ch. 8](../chapters.md#f8) · p. 236

A transport integer can be confused with other codes. A constrained type records which status values are known.

**Steps.** Create named values, convert once at ingress and map back at egress. Keep the original fallback for unknown codes.

**Check and reconsider.** Reject code two as before. Go named integers still permit arbitrary conversions. If behavior varies by code, consider moving dispatch too.

**Compare** [Replace Type Code with Subclasses](replace-type-code-with-subclasses.md), [Replace Type Code with State or Strategy](replace-type-code-with-state-or-strategy.md).

## Go

```go
package example

import "testing"

func before(code int) int {
	if code == 0 || code == 1 {
		return code
	}
	return -1
}

type status int

const (
	idle status = iota
	busy
)

func parse(n int) (status, bool) {
	s := status(n)
	return s, s == idle || s == busy
}

func after(code int) int {
	s, ok := parse(code)
	if !ok {
		return -1
	}
	return int(s)
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 0}, {1, 1}, {2, -1}} {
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
fn before(code: i32) -> i32 {
    match code {
        0 | 1 => code,
        _ => -1,
    }
}

enum Status {
    Idle = 0,
    Busy = 1,
}

fn after(code: i32) -> i32 {
    let s = match code {
        0 => Status::Idle,
        1 => Status::Busy,
        _ => return -1,
    };
    s as i32
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (1, 1), (2, -1)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
