# Flyweight · Легковес (приспособленец)

GoF pp. 235–238 · Head First pp. 623–624 · Shvets pp. 227–230

**Evidence.** A memory profile shows many visible markers sharing the same large raster. Count live occurrences N and distinct styles K. Compare N copies of the raster with K rasters plus N handles, lookup storage and retention overhead. Measure peak and steady memory and lookup time. If almost all keys are unique, interning can cost more.

**Collaboration.** A pool owns intrinsic, immutable raster data keyed by every rendering input. Each occurrence supplies extrinsic data such as position. Moving one marker must not mutate others. Share within a scene so closing it can reclaim unused entries. Coordinate a pool accessed from multiple threads or keep it local.

**Simplify when** small values already copy cheaply or the platform shares them. A plain array indexed by style may suffice. Unlike [Singleton](singleton.md), many distinct shared values can coexist. Remove the pool if retention outweighs savings or if clients need independently mutable rasters.

**Refactor.** Capture rendered output for overlapping positions and two styles. Extract a pure raster constructor, introduce a scene-local lookup and migrate one marker type. Repeat the measurement with a high-cardinality workload. These examples use solid 8×8 tiles, where color alone determines the pixels.

```go
package scene

import "testing"

type tile [64]byte
type palette map[byte]*tile

func (p palette) lookup(color byte) *tile {
	if t := p[color]; t != nil {
		return t
	}
	var t tile
	for i := range t {
		t[i] = color
	}
	p[color] = &t
	return &t
}

type marker struct {
	x     int
	image *tile
}

func TestSharedPixels(t *testing.T) {
	p := make(palette)
	a, b := marker{0, p.lookup(7)}, marker{5, p.lookup(7)}
	a.x = 2
	if a.image != b.image || a.x != 2 || b.x != 5 || b.image[63] != 7 {
		t.Fatal(a, b)
	}
	if other := p.lookup(8); other == a.image || other[0] != 8 || len(p) != 2 {
		t.Fatal(other)
	}
}
```

```rust
use std::{collections::HashMap, rc::Rc};
type Tile = Rc<[u8; 64]>;

fn lookup(palette: &mut HashMap<u8, Tile>, color: u8) -> Tile {
    Rc::clone(palette.entry(color).or_insert_with(|| Rc::new([color; 64])))
}

struct Marker {
    x: i32,
    image: Tile,
}

#[test]
fn shared_pixels() {
    let mut p = HashMap::new();
    let mut a = Marker {
        x: 0,
        image: lookup(&mut p, 7),
    };
    let b = Marker {
        x: 5,
        image: lookup(&mut p, 7),
    };
    a.x = 2;
    assert_eq!((a.x, b.x), (2, 5));
    assert!(Rc::ptr_eq(&a.image, &b.image));
    assert_eq!(b.image[63], 7);
    let other = lookup(&mut p, 8);
    assert!(!Rc::ptr_eq(&a.image, &other));
    assert_eq!((other[0], p.len()), (8, 2));
}
```
