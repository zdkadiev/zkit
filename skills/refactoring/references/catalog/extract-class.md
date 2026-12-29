# Extract Class

Извлечение класса · [Fowler, ch. 7](../chapters.md#f7) · p. 169

A manifest mixes destination and packaging. Weight and tare vary together under packaging rules.

**Steps.** Draw the split around the invariant, compose a package value, move its fields then its calculations. Keep external callers behind the manifest until ownership is clear.

**Check and reconsider.** An empty parcel still has tare. If each operation bounces between both owners, revisit the cut.

**Compare** [Inline Class](inline-class.md), [Move Field](move-field.md).

## Go

```go
package example

import "testing"

type manifest struct{ net, tare, zone int }

func before(weight int) int {
	m := manifest{weight, 2, 1}
	return m.net + m.tare
}

type parcel struct{ net, tare int }

func (p parcel) gross() int { return p.net + p.tare }

type dispatch struct {
	box  parcel
	zone int
}

func after(weight int) int { return dispatch{parcel{weight, 2}, 1}.box.gross() }

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 2}, {1, 3}, {8, 10}} {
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
struct Manifest {
    net: i32,
    tare: i32,
    _zone: i32,
}

fn before(weight: i32) -> i32 {
    let m = Manifest {
        net: weight,
        tare: 2,
        _zone: 1,
    };
    m.net + m.tare
}

struct Parcel {
    net: i32,
    tare: i32,
}

impl Parcel {
    fn gross(&self) -> i32 {
        self.net + self.tare
    }
}

struct Dispatch {
    parcel: Parcel,
    _zone: i32,
}

fn after(weight: i32) -> i32 {
    Dispatch {
        parcel: Parcel {
            net: weight,
            tare: 2,
        },
        _zone: 1,
    }
    .parcel
    .gross()
}

#[test]
fn behavior() {
    for (input, want) in [(0, 2), (1, 3), (8, 10)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
