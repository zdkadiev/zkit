# Self Encapsulate Field

Самоинкапсуляция поля · [Fowler, ch. 8](../chapters.md#f8) · p. 190

Several internal reads depend on the representation of consumed slots. A private query creates one place to change it.

**Steps.** Identify raw reads, add a side-effect-free accessor and redirect internal calculations through it. Keep initialization direct if the query requires complete state.

**Check and reconsider.** Full capacity leaves zero. Avoid virtual calls during construction and retain direct access for uncomplicated stable fields.

**Compare** [Encapsulate Field](encapsulate-field.md), [Move Field](move-field.md).

## Go

```go
package example

import "testing"

type pool struct{ used int }

func (p pool) free() int { return 10 - p.used }

func before(used int) int { return pool{used}.free() }

func (p pool) consumed() int  { return p.used }
func (p pool) remaining() int { return 10 - p.consumed() }

func after(used int) int { return pool{used}.remaining() }

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 10}, {3, 7}, {10, 0}} {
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
struct Pool {
    used: i32,
}

impl Pool {
    fn free(&self) -> i32 {
        10 - self.used
    }
}

fn before(used: i32) -> i32 {
    Pool { used: used }.free()
}

impl Pool {
    fn consumed(&self) -> i32 {
        self.used
    }
    fn remaining(&self) -> i32 {
        10 - self.consumed()
    }
}

fn after(used: i32) -> i32 {
    Pool { used: used }.remaining()
}

#[test]
fn behavior() {
    for (input, want) in [(0, 10), (3, 7), (10, 0)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
