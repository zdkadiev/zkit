# Iterator · Итератор

GoF pp. 304–305 · Head First pp. 363–364 · Shvets pp. 298–301

**Evidence.** Callers each skip vacant slots in a sparse board. A second traversal started inside the first resets a shared index, or a zero-valued item is mistaken for the end.

**Collaboration.** The collection supplies a cursor per traversal. The cursor holds progress and yields live values in a defined order. The consumer controls when to stop. A Go closure can own the index. Rust can return an iterator over a borrow. Decide whether callers see a snapshot, concurrent changes or an error on mutation. For external resources, define release on early exit and distinguish end from read failure.

**Simplify when** ordinary range or iteration already expresses the order. Prefer composing standard iterators to a custom cursor type. [Composite](composite.md) determines what is nested and [Visitor](visitor.md) what operation to perform. Remove an iterator that only re-exposes a slice unless it protects a representation or lifetime.

**Refactor.** Capture output for gaps, zero, empty and final elements. Move the loop state off the collection. Run two cursors interleaved, exhaust one twice and resume the other. Replace callers once order and termination agree. The Go board is read-only during traversal. A Rust shared borrow enforces that constraint for this slice.

```go
package board

import "testing"

type slot struct {
	value int
	live  bool
}

func scan(slots []slot) func() (int, bool) {
	i := 0
	return func() (int, bool) {
		for i < len(slots) {
			s := slots[i]
			i++
			if s.live {
				return s.value, true
			}
		}
		return 0, false
	}
}

func TestIndependentCursors(t *testing.T) {
	slots := []slot{{}, {0, true}, {}, {9, true}}
	a, b := scan(slots), scan(slots)
	for _, next := range []func() (int, bool){a, b} {
		if v, ok := next(); !ok || v != 0 {
			t.Fatal(v, ok)
		}
	}
	if v, ok := a(); !ok || v != 9 {
		t.Fatal(v, ok)
	}
	for _, next := range []func() (int, bool){a, a, scan(nil)} {
		if _, ok := next(); ok {
			t.Fatal("past end")
		}
	}
	if v, ok := b(); !ok || v != 9 {
		t.Fatal(v, ok)
	}
}
```

```rust
fn scan(slots: &[Option<i32>]) -> impl Iterator<Item = i32> + '_ {
    slots.iter().flatten().copied()
}

#[test]
fn independent_cursors() {
    let slots = [None, Some(0), None, Some(9)];
    let (mut a, mut b) = (scan(&slots), scan(&slots));
    assert_eq!(a.next(), Some(0));
    assert_eq!(b.next(), Some(0));
    assert_eq!(a.next(), Some(9));
    assert_eq!(a.next(), None);
    assert_eq!(a.next(), None);
    assert_eq!(b.next(), Some(9));
    assert_eq!(scan(&[]).next(), None);
}
```
