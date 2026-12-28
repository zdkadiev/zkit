# Factory Method · Фабричный метод

GoF pp. 136–139 · Head First pp. 167–168 · Shvets pp. 78–84

**Evidence.** A stable operation creates a fresh product at a particular point, but extensions know which concrete product to supply. Each report needs a new, empty page. Reusing an injected page leaks the previous report.

**Collaboration.** The creator’s operation calls a creation hook and works with the result through its product contract. A concrete creator decides the implementation. A Rust trait can supply the common operation. Go can pass a creator to a shared function, avoiding an embedded base type whose methods cannot dispatch back to an outer type. The hook adds a call and a lifetime contract.

**Simplify when** callers already own the product or a single constructor suffices. Passing a value is clearer if reuse is safe. A standalone switch that returns a type is a simple factory. Use [Abstract Factory](abstract-factory.md) if several products must match, [Template Method](template-method.md) if the question concerns the whole sequence.

**Refactor.** Test two consecutive reports and the empty case. Extract only construction, keep the old default and its cleanup, and move the varying choice to the extension. Delete the hook if nobody needs to override creation. The Rust example adds a layout that measures the body without building a string.

```go
package report

import (
	"strings"
	"testing"
)

type page interface {
	write(string)
	text() string
}
type layout interface{ newPage() page }

func report(l layout, body string) string {
	p := l.newPage()
	p.write(body)
	return p.text()
}

type sheet struct{ lines []string }

func (s *sheet) write(line string) { s.lines = append(s.lines, line) }
func (s *sheet) text() string      { return strings.Join(s.lines, "\n") }

type titled string

func (title titled) newPage() page { return &sheet{lines: []string{string(title)}} }

func TestFreshPage(t *testing.T) {
	l := titled("Jobs")
	if got := report(l, "one"); got != "Jobs\none" {
		t.Fatal(got)
	}
	if got := report(l, ""); got != "Jobs\n" {
		t.Fatal(got)
	}
}
```

```rust
use std::fmt::Write;

trait Layout {
    type Page: Write;
    fn new_page(&self) -> Self::Page;

    fn report(&self, body: &str) -> Result<Self::Page, std::fmt::Error> {
        let mut page = self.new_page();
        page.write_str(body)?;
        Ok(page)
    }
}

struct Titled(&'static str);
impl Layout for Titled {
    type Page = String;

    fn new_page(&self) -> String {
        format!("{}\n", self.0)
    }
}

struct Measure;
struct Bytes(usize);

impl Write for Bytes {
    fn write_str(&mut self, text: &str) -> std::fmt::Result {
        self.0 += text.len();
        Ok(())
    }
}

impl Layout for Measure {
    type Page = Bytes;

    fn new_page(&self) -> Bytes {
        Bytes(0)
    }
}

#[test]
fn fresh_page() {
    let layout = Titled("Jobs");
    assert_eq!(layout.report("one").unwrap(), "Jobs\none");
    assert_eq!(layout.report("").unwrap(), "Jobs\n");
    assert_eq!(Measure.report("one").unwrap().0, 3);
    assert_eq!(Measure.report("").unwrap().0, 0);
}
```
