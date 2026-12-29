# Push Down Method

Опускание метода · [Fowler, ch. 11](../chapters.md#f11) · p. 345

Only printable files have pages. Keeping page calculations on every file invites invalid calls.

**Steps.** Check all callers actually have printable inputs. Introduce a printable role, move the operation there and remove it from the generic contract.

**Check and reconsider.** An empty printable file still has zero sheets. Stop if generic consumers rely on a legitimate fallback for nonprintable files.

**Compare** [Pull Up Method](pull-up-method.md), [Extract Subclass](extract-subclass.md).

## Go

```go
package example

import "testing"

type oldFile int

func (f oldFile) sides() int { return int(f) * 2 }

func before(pages int) int { return oldFile(pages).sides() }

type file struct{ pages int }
type printable struct{ source file }

func (p printable) sides() int { return p.source.pages * 2 }

func after(pages int) int { return printable{file{pages}}.sides() }

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 0}, {1, 2}, {7, 14}} {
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
struct OldFile(i32);

impl OldFile {
    fn sides(&self) -> i32 {
        self.0 * 2
    }
}

fn before(pages: i32) -> i32 {
    OldFile(pages).sides()
}

struct File {
    pages: i32,
}
struct Printable(File);

impl Printable {
    fn sides(&self) -> i32 {
        self.0.pages * 2
    }
}

fn after(pages: i32) -> i32 {
    Printable(File { pages }).sides()
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (1, 2), (7, 14)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
