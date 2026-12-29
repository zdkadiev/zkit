# Push Down Field

Опускание поля · [Fowler, ch. 11](../chapters.md#f11) · p. 346

Only delayed jobs need a timer. Move timing data into the delayed variant so immediate jobs cannot observe stale delays.

**Steps.** Locate all uses including persistence. Move initialization and reads into the delayed case, then remove the generic field.

**Check and reconsider.** Zero selects immediate delivery in this fixture. Preserve a distinct scheduled-zero state if the caller can observe it.

**Compare** [Pull Up Field](pull-up-field.md), [Extract Subclass](extract-subclass.md).

## Go

```go
package example

import "testing"

type job struct {
	delayed bool
	delay   int
}

func before(delay int) int {
	j := job{delay > 0, delay}
	if j.delayed {
		return j.delay
	}
	return 0
}

type immediate struct{}
type delayed struct{ delay int }

func (immediate) wait() int { return 0 }
func (d delayed) wait() int { return d.delay }

func after(delay int) int {
	if delay > 0 {
		return delayed{delay}.wait()
	}
	return immediate{}.wait()
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 0}, {1, 1}, {4, 4}} {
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
struct Job {
    delayed: bool,
    delay: i32,
}

fn before(delay: i32) -> i32 {
    let j = Job {
        delayed: delay > 0,
        delay: delay,
    };
    if j.delayed {
        j.delay
    } else {
        0
    }
}

enum Delivery {
    Now,
    Later(i32),
}

fn after(delay: i32) -> i32 {
    let j = if delay > 0 {
        Delivery::Later(delay)
    } else {
        Delivery::Now
    };
    match j {
        Delivery::Now => 0,
        Delivery::Later(delay) => delay,
    }
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (1, 1), (4, 4)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
