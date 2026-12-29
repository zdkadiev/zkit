# Pull Up Method

Подъем метода · [Fowler, ch. 11](../chapters.md#f11) · p. 339

Two protocols compute frame size with an identical header rule. Sharing the operation keeps overhead consistent.

**Steps.** Align signatures and establish equivalent inputs. Move the body to a common component or default method, switch both consumers and delete duplicate bodies.

**Check and reconsider.** Verify both protocols. Similar text can hide different future header versions. Separate them if the contracts diverge.

**Compare** [Push Down Method](push-down-method.md), [Form Template Method](form-template-method.md).

## Go

```go
package example

import "testing"

type a int
type b int

func (v a) size() int { return int(v) + 1 }
func (v b) size() int { return int(v) + 1 }

func before(payload int) int {
	if a(payload).size() != b(payload).size() {
		panic("sizes")
	}
	return a(payload).size()
}

type frame int

func (f frame) size() int { return int(f) + 1 }

type alpha struct{ frame }
type beta struct{ frame }

func after(payload int) int {
	p, q := alpha{frame(payload)}, beta{frame(payload)}
	if p.size() != q.size() {
		panic("sizes")
	}
	return p.size()
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 1}, {1, 2}, {5, 6}} {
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
struct A(i32);

struct B(i32);

impl A {
    fn size(&self) -> i32 {
        self.0 + 1
    }
}

impl B {
    fn size(&self) -> i32 {
        self.0 + 1
    }
}

fn before(payload: i32) -> i32 {
    assert_eq!(A(payload).size(), B(payload).size());
    A(payload).size()
}

trait Frame {
    fn payload(&self) -> i32;
    fn total(&self) -> i32 {
        self.payload() + 1
    }
}

impl Frame for A {
    fn payload(&self) -> i32 {
        self.0
    }
}

impl Frame for B {
    fn payload(&self) -> i32 {
        self.0
    }
}

fn after(payload: i32) -> i32 {
    assert_eq!(A(payload).total(), B(payload).total());
    A(payload).total()
}

#[test]
fn behavior() {
    for (input, want) in [(0, 1), (1, 2), (5, 6)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
