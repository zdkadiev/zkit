# Replace Record with Data Class

Замена записи классом данных · [Fowler, ch. 8](../chapters.md#f8) · p. 235

A storage record leaks field names into calculations. A typed record confines decoding to one boundary.

**Steps.** List schema fields and defaults, introduce a typed representation, translate at ingress and move reads gradually. Keep storage compatibility tests.

**Check and reconsider.** This fixture guarantees both keys. Specify missing and malformed data before adopting typed defaults. Keep a plain transport record if no domain use exists.

**Compare** [Replace Array with Object](replace-array-with-object.md), [Convert Procedural Design to Objects](convert-procedural-design-to-objects.md).

## Go

```go
package example

import "testing"

func before(base int) int {
	row := map[string]int{"base": base, "tax": 2}
	return row["base"] + row["tax"]
}

type line struct{ base, tax int }

func decode(row map[string]int) line { return line{row["base"], row["tax"]} }

func after(base int) int {
	l := decode(map[string]int{"base": base, "tax": 2})
	return l.base + l.tax
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 2}, {3, 5}, {10, 12}} {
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
use std::collections::HashMap;

fn before(base: i32) -> i32 {
    let row = HashMap::from([("base", base), ("tax", 2)]);
    row["base"] + row["tax"]
}

struct Line {
    base: i32,
    tax: i32,
}
fn decode(row: HashMap<&str, i32>) -> Line {
    Line {
        base: row["base"],
        tax: row["tax"],
    }
}

fn after(base: i32) -> i32 {
    let l = decode(HashMap::from([("base", base), ("tax", 2)]));
    l.base + l.tax
}

#[test]
fn behavior() {
    for (input, want) in [(0, 2), (3, 5), (10, 12)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
