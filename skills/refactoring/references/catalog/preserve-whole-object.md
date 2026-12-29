# Preserve Whole Object

Сохранение всего объекта · [Fowler, ch. 10](../chapters.md#f10) · p. 305

Clients unpack an existing span to compute length. Passing the span keeps endpoint selection together.

**Steps.** Confirm both arguments come from the same snapshot. Add a whole-value entry, read fields inside and migrate one client at a time.

**Check and reconsider.** An empty span has length zero. Avoid coupling an inner rule to a transport object or a live mutable view.

**Compare** [Introduce Parameter Object](introduce-parameter-object.md), [Replace Parameter with Method](replace-parameter-with-method.md).

## Go

```go
package example

import "testing"

type span struct{ start, end int }

func length(a, b int) int { return b - a }

func before(width int) int {
	s := span{2, 2 + width}
	return length(s.start, s.end)
}

func size(s span) int { return s.end - s.start }

func after(width int) int { return size(span{2, 2 + width}) }

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 0}, {1, 1}, {7, 7}} {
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
struct Span {
    start: i32,
    end: i32,
}
fn length(a: i32, b: i32) -> i32 {
    b - a
}

fn before(width: i32) -> i32 {
    let s = Span {
        start: 2,
        end: 2 + width,
    };
    length(s.start, s.end)
}

fn size(s: &Span) -> i32 {
    s.end - s.start
}

fn after(width: i32) -> i32 {
    size(&Span {
        start: 2,
        end: 2 + width,
    })
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (1, 1), (7, 7)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
