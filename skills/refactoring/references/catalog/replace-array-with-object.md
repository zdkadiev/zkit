# Replace Array with Object

Замена массива объектом · [Fowler, ch. 8](../chapters.md#f8) · p. 204

Positions in a fixed range tuple encode different roles. Named fields prevent endpoint confusion.

**Steps.** Document the index map, convert at one boundary and migrate readers before changing writers. Keep the external layout stable.

**Check and reconsider.** A zero start still yields the same exclusive end. Preserve arrays for homogeneous samples or when callers require contiguous storage.

**Compare** [Replace Record with Data Class](replace-record-with-data-class.md), [Replace Data Value with Object](replace-data-value-with-object.md).

## Go

```go
package example

import "testing"

func before(start int) int {
	bounds := [2]int{start, start + 3}
	return bounds[1]
}

type interval struct{ start, end int }

func after(start int) int {
	bounds := interval{start: start, end: start + 3}
	if bounds.start != start {
		panic("start")
	}
	return bounds.end
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 3}, {2, 5}, {8, 11}} {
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
fn before(start: i32) -> i32 {
    let bounds = [start, start + 3];
    bounds[1]
}

struct Interval {
    start: i32,
    end: i32,
}

fn after(start: i32) -> i32 {
    let bounds = Interval {
        start: start,
        end: start + 3,
    };
    assert_eq!(bounds.start, start);
    bounds.end
}

#[test]
fn behavior() {
    for (input, want) in [(0, 3), (2, 5), (8, 11)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
