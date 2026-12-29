# Separate Query from Modifier

Разделение запроса и модификатора · [Fowler, ch. 10](../chapters.md#f10) · p. 296

Reading the next ticket consumes it. Separate internal observation and advance so inspection is safe.

**Steps.** Extract a pure query, implement the modifier without a return value and migrate reads. Keep one atomic claim operation around both when concurrent callers share the counter.

**Check and reconsider.** Verify two reads agree and exactly one increment occurs. Never expose a check-then-act race by splitting an atomic reservation. See Fowler p. 299.

**Compare** [Replace Parameter with Method](replace-parameter-with-method.md), [Hide Method](hide-method.md).

## Go

```go
package example

import "testing"

type dispenser int

func (d *dispenser) take() int {
	v := int(*d)
	(*d)++
	return v
}

func before(initial int) int {
	d := dispenser(initial)
	v := d.take()
	if int(d) != initial+1 {
		panic("advance")
	}
	return v
}

func (d dispenser) peek() int { return int(d) }
func (d *dispenser) advance() { (*d)++ }

func after(initial int) int {
	d := dispenser(initial)
	v := d.peek()
	if d.peek() != v {
		panic("read")
	}
	d.advance()
	if d.peek() != initial+1 {
		panic("advance")
	}
	return v
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 0}, {1, 1}, {5, 5}} {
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
struct Dispenser(i32);

impl Dispenser {
    fn take(&mut self) -> i32 {
        let v = self.0;
        self.0 += 1;
        v
    }
}

fn before(initial: i32) -> i32 {
    let mut d = Dispenser(initial);
    let v = d.take();
    assert_eq!(d.0, initial + 1);
    v
}

impl Dispenser {
    fn peek(&self) -> i32 {
        self.0
    }
    fn advance(&mut self) {
        self.0 += 1;
    }
}

fn after(initial: i32) -> i32 {
    let mut d = Dispenser(initial);
    let v = d.peek();
    assert_eq!(v, d.peek());
    d.advance();
    assert_eq!(d.peek(), initial + 1);
    v
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (1, 1), (5, 5)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
