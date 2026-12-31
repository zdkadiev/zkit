# Bridge · Мост

GoF pp. 187–189 · Head First pp. 617–618 · Shvets pp. 169–173

**Evidence.** A print engine supports independent changes to the marks it draws and the devices it drives. New shapes require editing each device driver and each new device duplicates every shape. Verify that all four combinations of two shapes and two devices make sense.

**Collaboration.** The higher level defines a shape in terms of primitive operations. A selected implementation realizes those primitives. Here the same bounded four-column mark can be rendered as coordinates or a bit mask. A single function is enough for the device side. For multiple related operations a small interface or trait keeps their semantics together. A poorly chosen primitive can force many remote calls or hide device-specific limits.

**Simplify when** only one axis changes. Use [Strategy](strategy.md) for a replaceable algorithm inside a fixed operation or [Adapter](adapter.md) for compatibility with an existing driver. Remove the bridge if valid pairings are fixed one-to-one. Do not promise combinations the device cannot support.

**Refactor.** Characterize current output, coordinate origin and clipping. Extract the lowest common drawing operation from one device. Express two shapes using it. Add a second implementation and compare both outputs across the matrix before retiring pair-specific code. Check out-of-range behavior if coordinates become caller inputs.

```go
package plot

import (
	"slices"
	"testing"
)

type dot func(int)
type mark func(dot)

func ends(draw dot)   { draw(0); draw(3) }
func middle(draw dot) { draw(1); draw(2) }

func coordinates(shape mark) []int {
	var points []int
	shape(func(x int) { points = append(points, x) })
	return points
}

func bitmap(shape mark) byte {
	var bits byte
	shape(func(x int) { bits |= 1 << x })
	return bits
}

func TestBothDevices(t *testing.T) {
	for _, tc := range []struct {
		shape  mark
		points []int
		bits   byte
	}{{ends, []int{0, 3}, 9}, {middle, []int{1, 2}, 6}} {
		if got := coordinates(tc.shape); !slices.Equal(got, tc.points) {
			t.Fatal(got)
		}
		if got := bitmap(tc.shape); got != tc.bits {
			t.Fatal(got)
		}
	}
}
```

```rust
trait Display {
    fn dot(&mut self, x: u8);
}

#[derive(Default)]
struct Bitmap(u8);
impl Display for Bitmap {
    fn dot(&mut self, x: u8) {
        self.0 |= 1 << x;
    }
}
impl Display for Vec<u8> {
    fn dot(&mut self, x: u8) {
        self.push(x);
    }
}

enum Mark {
    Ends,
    Middle,
}
impl Mark {
    fn draw(&self, output: &mut impl Display) {
        let columns = match self {
            Self::Ends => [0, 3],
            Self::Middle => [1, 2],
        };
        for x in columns {
            output.dot(x);
        }
    }
}

#[test]
fn both_devices() {
    for (mark, points, bits) in [(Mark::Ends, [0, 3], 9), (Mark::Middle, [1, 2], 6)] {
        let mut list = Vec::new();
        let mut bitmap = Bitmap::default();
        mark.draw(&mut list);
        mark.draw(&mut bitmap);
        assert_eq!(list, points);
        assert_eq!(bitmap.0, bits);
    }
}
```
