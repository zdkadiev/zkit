# Replace Method with Method Object

Замена метода объектом методов · [Fowler, ch. 6](../chapters.md#f6) · p. 155

A quote passes evolving totals between several phases. A short-lived calculation object owns intermediate state for one invocation.

**Steps.** Create a fresh context with the original inputs. Move the body into its run operation. Extract phases that read the context and retire redundant parameters.

**Check and reconsider.** Check two independent calls and the discount boundary. Sharing the context across requests leaks totals. Prefer a local function for one simple phase.

**Compare** [Extract Method](extract-method.md), [Split Temporary Variable](split-temporary-variable.md), [Inline Class](inline-class.md).

## Go

```go
package example

import "testing"

func before(units int) int {
	sum := units * 2
	if sum > 4 {
		sum--
	}
	return sum
}

type quote struct{ sum int }

func (q *quote) discount() {
	if q.sum > 4 {
		q.sum--
	}
}
func (q *quote) run() int {
	q.discount()
	return q.sum
}

func after(units int) int {
	q := quote{2 * units}
	return q.run()
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 0}, {2, 4}, {3, 5}, {5, 9}} {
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
fn before(units: i32) -> i32 {
    let mut sum = units * 2;
    if sum > 4 {
        sum -= 1;
    }
    sum
}

struct Quote {
    sum: i32,
}

impl Quote {
    fn discount(&mut self) {
        if self.sum > 4 {
            self.sum -= 1;
        }
    }
    fn run(mut self) -> i32 {
        self.discount();
        self.sum
    }
}

fn after(units: i32) -> i32 {
    Quote { sum: 2 * units }.run()
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (2, 4), (3, 5), (5, 9)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
