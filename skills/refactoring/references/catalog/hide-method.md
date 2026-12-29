# Hide Method

Сокрытие метода · [Fowler, ch. 10](../chapters.md#f10) · p. 320

A preparation step is only valid inside submit. Limiting visibility prevents other packages relying on it.

**Steps.** Search downstream clients, generated bindings and interface satisfaction. Move uses behind submit before narrowing visibility to the smallest workable scope.

**Check and reconsider.** Check the public path still works. Compile real consumers across package boundaries. A published entry needs a compatibility period.

**Compare** [Rename Method](rename-method.md), [Encapsulate Field](encapsulate-field.md).

## Go

```go
package example

import "testing"

type oldQueue struct{}

func (oldQueue) Prepare(n int) int  { return n + 1 }
func (q oldQueue) Submit(n int) int { return q.Prepare(n) }

func before(priority int) int { return oldQueue{}.Submit(priority) }

type queue struct{}

func (queue) prepare(n int) int  { return n + 1 }
func (q queue) Submit(n int) int { return q.prepare(n) }

func after(priority int) int { return queue{}.Submit(priority) }

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 1}, {1, 2}, {9, 10}} {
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
mod old {
    pub fn prepare(n: i32) -> i32 {
        n + 1
    }
    pub fn submit(n: i32) -> i32 {
        prepare(n)
    }
}

fn before(priority: i32) -> i32 {
    old::submit(priority)
}

mod new {
    fn prepare(n: i32) -> i32 {
        n + 1
    }
    pub fn submit(n: i32) -> i32 {
        prepare(n)
    }
}

fn after(priority: i32) -> i32 {
    new::submit(priority)
}

#[test]
fn behavior() {
    for (input, want) in [(0, 1), (1, 2), (9, 10)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
