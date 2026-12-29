# Pull Up Constructor Body

Подъем тела конструктора · [Fowler, ch. 11](../chapters.md#f11) · p. 342

Two constructors normalize the same priority. A shared initializer keeps future defaults aligned.

**Steps.** Isolate the common prefix, pass its inputs into a private initializer and invoke it before variant-specific work. Remove duplicate normalization.

**Check and reconsider.** Test both constructors with negative priority. Do not reorder registration, validation failures or calls that require a fully initialized variant.

**Compare** [Pull Up Field](pull-up-field.md), [Replace Constructor with Factory Method](replace-constructor-with-factory-method.md).

## Go

```go
package example

import "testing"

type inbound struct{ priority int }
type outbound struct{ priority int }

func incoming(n int) inbound  { return inbound{max(n, 0)} }
func outgoing(n int) outbound { return outbound{max(n, 0)} }

func before(priority int) int {
	if incoming(priority).priority != outgoing(priority).priority {
		panic("priority")
	}
	return incoming(priority).priority
}

func priority(n int) int    { return max(n, 0) }
func receive(n int) inbound { return inbound{priority(n)} }
func send(n int) outbound   { return outbound{priority(n)} }

func after(priority int) int {
	if receive(priority).priority != send(priority).priority {
		panic("priority")
	}
	return receive(priority).priority
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{-1, 0}, {0, 0}, {4, 4}} {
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
struct In(i32);

struct Out(i32);
fn incoming(n: i32) -> In {
    In(n.max(0))
}
fn outgoing(n: i32) -> Out {
    Out(n.max(0))
}

fn before(priority: i32) -> i32 {
    assert_eq!(incoming(priority).0, outgoing(priority).0);
    incoming(priority).0
}

fn priority(n: i32) -> i32 {
    n.max(0)
}
fn receive(n: i32) -> In {
    In(priority(n))
}
fn send(n: i32) -> Out {
    Out(priority(n))
}

fn after(priority: i32) -> i32 {
    assert_eq!(receive(priority).0, send(priority).0);
    receive(priority).0
}

#[test]
fn behavior() {
    for (input, want) in [(-1, 0), (0, 0), (4, 4)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
