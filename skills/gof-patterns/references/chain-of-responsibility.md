# Chain of Responsibility · Цепочка обязанностей

GoF pp. 266–268 · Head First pp. 621–622 · Shvets pp. 261–266

**Evidence.** A request may be handled by several providers in priority order. Which ones are present varies by installation. A local override may be absent, explicitly empty or unreadable. Only absence permits trying a lower-priority source.

**Collaboration.** The sender hands off to the first candidate. Each handler claims the request or declines it. A loop can own forwarding and the final unhandled outcome. Make failure distinct from decline. Reordering handlers changes behavior, and a handler that already performed an effect cannot safely fall through by default.

**Simplify when** a key names the exact handler. Use a map or a direct branch. If every listener should react, compare [Observer](observer.md). If every step must succeed in order, use a fixed [workflow](template-method.md). Remove a configurable chain whose order is mandatory and whose members never change.

**Refactor.** Capture precedence for two matches, an explicit empty value, a broken source and no match. Extract the first handler with a distinct decline result. Move forwarding to a single loop, then migrate the rest in order. Verify that a later source is never touched once an earlier one claims or fails.

```go
package settings

import (
	"errors"
	"testing"
)

type source func(string) (string, bool, error)

var errMissing = errors.New("missing")

func resolve(key string, chain ...source) (string, error) {
	for _, lookup := range chain {
		value, ok, err := lookup(key)
		if err != nil {
			return "", err
		}
		if ok {
			return value, nil
		}
	}
	return "", errMissing
}

func TestPrecedence(t *testing.T) {
	broken := errors.New("unreadable")
	skip := func(string) (string, bool, error) { return "", false, nil }
	empty := func(string) (string, bool, error) { return "", true, nil }
	found := func(key string) (string, bool, error) { return "Report", key == "title", nil }
	fail := func(string) (string, bool, error) { return "", false, broken }
	unexpected := func(string) (string, bool, error) { panic("continued after decision") }
	if v, err := resolve("title", skip, empty, unexpected); err != nil || v != "" {
		t.Fatal(v, err)
	}
	if v, err := resolve("title", skip, found, unexpected); err != nil || v != "Report" {
		t.Fatal(v, err)
	}
	if _, err := resolve("title", fail, unexpected); err != broken {
		t.Fatal(err)
	}
	if _, err := resolve("title", skip); err != errMissing {
		t.Fatal(err)
	}
}
```

```rust
type Source = fn(&str) -> Result<Option<&'static str>, &'static str>;

fn resolve(key: &str, chain: &[Source]) -> Result<&'static str, &'static str> {
    for lookup in chain {
        if let Some(value) = lookup(key)? {
            return Ok(value);
        }
    }
    Err("missing")
}

#[test]
fn precedence() {
    let skip: Source = |_| Ok(None);
    let empty: Source = |_| Ok(Some(""));
    let found: Source = |key| Ok((key == "title").then_some("Report"));
    let fail: Source = |_| Err("unreadable");
    let unexpected: Source = |_| panic!("continued after decision");
    assert_eq!(resolve("title", &[skip, empty, unexpected]), Ok(""));
    assert_eq!(resolve("title", &[skip, found, unexpected]), Ok("Report"));
    assert_eq!(resolve("title", &[fail, unexpected]), Err("unreadable"));
    assert_eq!(resolve("title", &[skip]), Err("missing"));
}
```
