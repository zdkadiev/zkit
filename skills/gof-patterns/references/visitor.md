# Visitor · Посетитель

GoF pp. 382–386 · Head First pp. 633–634 · Shvets pp. 402–405

**Evidence.** The set of report elements is stable, while new operations such as indexing and estimating display width keep appearing. Each new operation currently scatters edits across all element types.

**Collaboration.** The structure determines what is visited and in what order. Each element dispatches to the visitor’s operation for its kind. In Go, a small visitor interface captures the cases. Rust can replace double dispatch with an exhaustive match in each operation over a closed enum. A new operation stays local. A new element requires every operation to decide how to handle it. Avoid a silent catch-all where omissions matter.

**Simplify when** one function covers the only operation, or element kinds change faster than operations. Move behavior to the elements when most additions are new kinds. [Iterator](iterator.md) is sufficient for uniform traversal. [Composite](composite.md) is useful only when the structure itself nests. Limit exposed fields so independent operations do not freeze internal representation.

**Refactor.** Capture the old output, including repeated elements and empty input. Extract one operation and keep the original traversal. Compare results before moving a second operation. Add a temporary new element to check for silent omission. Here literals contribute their byte lengths and fields have a fixed width. The index maintains encounter order.

```go
package layout

import (
	"slices"
	"testing"
)

type visitor interface {
	literal(string)
	field(string, int)
}
type element interface{ accept(visitor) }
type literal string
type field struct {
	name  string
	width int
}

func (s literal) accept(v visitor) { v.literal(string(s)) }
func (f field) accept(v visitor)   { v.field(f.name, f.width) }

type size int

func (s *size) literal(text string)       { *s += size(len(text)) }
func (s *size) field(_ string, width int) { *s += size(width) }

type index []string

func (*index) literal(string)             {}
func (i *index) field(name string, _ int) { *i = append(*i, name) }

func TestOperations(t *testing.T) {
	row := []element{field{"day", 2}, literal("/"), field{"year", 4}, field{"day", 2}}
	var width size
	var keys index
	for _, item := range row {
		item.accept(&width)
		item.accept(&keys)
	}
	if width != 9 || !slices.Equal(keys, []string{"day", "year", "day"}) {
		t.Fatal(width, keys)
	}
}
```

```rust
enum Element<'a> {
    Literal(&'a str),
    Field(&'a str, usize),
}

fn width(row: &[Element<'_>]) -> usize {
    row.iter()
        .map(|e| match e {
            Element::Literal(s) => s.len(),
            Element::Field(_, n) => *n,
        })
        .sum()
}

fn index<'a>(row: &[Element<'a>]) -> Vec<&'a str> {
    row.iter()
        .filter_map(|e| match e {
            Element::Literal(_) => None,
            Element::Field(name, _) => Some(*name),
        })
        .collect()
}

#[test]
fn operations() {
    use Element::*;
    let row = [
        Field("day", 2),
        Literal("/"),
        Field("year", 4),
        Field("day", 2),
    ];
    assert_eq!(width(&row), 9);
    assert_eq!(index(&row), ["day", "year", "day"]);
    assert_eq!(width(&[]), 0);
    assert!(index(&[]).is_empty());
}
```
