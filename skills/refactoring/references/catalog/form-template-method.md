# Form Template Method

Формирование шаблонного метода · [Fowler, ch. 11](../chapters.md#f11) · p. 361

Two processing sequences share preparation and finalization but vary in encoding. One skeleton fixes order.

**Steps.** Align the stages, extract the differing operation as a hook and move the shared sequence to one owner. Retain the old entry points until clients migrate.

**Check and reconsider.** Check the alternate hook too. A noncommuting operation exposes order mistakes. Avoid a template when phases can be skipped or reordered independently.

**Compare** [Pull Up Method](pull-up-method.md), [Replace Type Code with State or Strategy](replace-type-code-with-state-or-strategy.md).

## Go

```go
package example

import "testing"

func fast(n int) int {
	v := n + 1
	return v*2 - 1
}
func slow(n int) int {
	v := n + 1
	return v*3 - 1
}

func before(value int) int {
	if slow(value) != 3*value+2 {
		panic("slow")
	}
	return fast(value)
}

func process(n int, encode func(int) int) int {
	v := n + 1
	return encode(v) - 1
}

func after(value int) int {
	if process(value, func(v int) int { return v * 3 }) != slow(value) {
		panic("slow")
	}
	return process(value, func(v int) int { return v * 2 })
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 1}, {1, 3}, {4, 9}} {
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
fn fast(n: i32) -> i32 {
    let v = n + 1;
    v * 2 - 1
}
fn slow(n: i32) -> i32 {
    let v = n + 1;
    v * 3 - 1
}

fn before(value: i32) -> i32 {
    assert_eq!(slow(value), 3 * value + 2);
    fast(value)
}

fn process(n: i32, encode: impl FnOnce(i32) -> i32) -> i32 {
    let v = n + 1;
    encode(v) - 1
}

fn after(value: i32) -> i32 {
    assert_eq!(process(value, |v| v * 3), slow(value));
    process(value, |v| v * 2)
}

#[test]
fn behavior() {
    for (input, want) in [(0, 1), (1, 3), (4, 9)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
