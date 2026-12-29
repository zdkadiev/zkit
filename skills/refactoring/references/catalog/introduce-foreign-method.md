# Introduce Foreign Method

Введение внешнего метода · [Fowler, ch. 7](../chapters.md#f7) · p. 181

A library duration lacks one project-specific query. A local helper gathers rounding rules without changing its provider.

**Steps.** Check for an existing operation, pass the foreign value first, isolate the conversion and redirect duplicate uses.

**Check and reconsider.** Exact minutes stay exact. This formula assumes small nonnegative seconds. If many related helpers emerge, wrap the value.

**Compare** [Introduce Local Extension](introduce-local-extension.md), [Extract Method](extract-method.md).

## Go

```go
package example

import (
	"testing"
	"time"
)

func before(seconds int) int {
	d := time.Duration(seconds) * time.Second
	return int((d + time.Minute - 1) / time.Minute)
}

func minutesUp(d time.Duration) int { return int((d + time.Minute - 1) / time.Minute) }

func after(seconds int) int { return minutesUp(time.Duration(seconds) * time.Second) }

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 0}, {1, 1}, {59, 1}, {60, 1}, {61, 2}} {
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
use std::time::Duration;

fn before(seconds: i32) -> i32 {
    let d = Duration::from_secs(seconds as u64);
    d.as_secs().div_ceil(60) as i32
}

fn minutes_up(d: Duration) -> i32 {
    d.as_secs().div_ceil(60) as i32
}

fn after(seconds: i32) -> i32 {
    minutes_up(Duration::from_secs(seconds as u64))
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (1, 1), (59, 1), (60, 1), (61, 2)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
