# Pull Up Field

Подъем поля · [Fowler, ch. 11](../chapters.md#f11) · p. 338

Two job variants store the same retry limit. A shared embedded component records one definition.

**Steps.** Verify units, defaults and lifetime match. Introduce common storage, migrate both constructors then replace reads and remove the copies.

**Check and reconsider.** Exercise both variants. Each instance still needs its own value. Keep fields separate when one counts attempts and another counts retries.

**Compare** [Push Down Field](push-down-field.md), [Extract Superclass](extract-superclass.md).

## Go

```go
package example

import "testing"

type read struct{ limit int }
type write struct{ limit int }

func before(limit int) int {
	r, w := read{limit}, write{limit}
	if r.limit != w.limit {
		panic("limits")
	}
	return r.limit
}

type policy struct{ limit int }
type reader struct{ policy }
type writer struct{ policy }

func after(limit int) int {
	r, w := reader{policy{limit}}, writer{policy{limit}}
	if r.limit != w.limit {
		panic("limits")
	}
	return r.limit
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 0}, {2, 2}, {8, 8}} {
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
struct Read {
    limit: i32,
}

struct Write {
    limit: i32,
}

fn before(limit: i32) -> i32 {
    let r = Read { limit: limit };
    let w = Write { limit: limit };
    assert_eq!(r.limit, w.limit);
    r.limit
}

struct Policy {
    limit: i32,
}

struct Reader(Policy);

struct Writer(Policy);

fn after(limit: i32) -> i32 {
    let r = Reader(Policy { limit: limit });
    let w = Writer(Policy { limit: limit });
    assert_eq!(r.0.limit, w.0.limit);
    r.0.limit
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (2, 2), (8, 8)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
