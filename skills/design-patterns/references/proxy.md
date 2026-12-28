# Proxy · Заместитель

GoF pp. 248–251 · Head First pp. 478–480 · Shvets pp. 239–243

**Evidence.** A preview pane keeps a reference to a large document, yet most panes never open. Constructing the document dominates startup. The existing read contract already permits a load failure, and readers can share an immutable document.

**Collaboration.** A stand-in implements the client operation and controls access to the actual subject. Here the first successful load supplies subsequent reads. Failure leaves it unloaded so another read can retry. Moving the work changes latency and when errors surface. Decide whether initialization may overlap, how long data remains fresh and who releases the subject. These examples have one sequential owner and immutable contents.

**Simplify when** eager creation is cheap or every caller must load immediately. Expose an explicit load operation if callers need to control timing. Compare [Decorator](decorator.md) for optional behavior on an existing subject and [Adapter](adapter.md) for an incompatible interface. Remove a proxy that only forwards, after checking lifetime and access rules.

**Refactor.** Pin the direct subject’s result and errors. Introduce a forwarding stand-in at construction. Defer creation, then test an unopened pane, a failed load and two successful reads. Keep failures distinct from empty documents. A cache without a freshness guarantee can silently change the contract.

```go
package preview

import (
	"errors"
	"testing"
)

type document interface{ read() (string, error) }
type text string

func (d text) read() (string, error) { return string(d), nil }

type lazy struct {
	load    func() (document, error)
	current document
}

func (p *lazy) read() (string, error) {
	if p.current == nil {
		d, err := p.load()
		if err != nil {
			return "", err
		}
		p.current = d
	}
	return p.current.read()
}

func TestLazyRead(t *testing.T) {
	calls := 0
	busy := errors.New("busy")
	var d document = &lazy{load: func() (document, error) {
		calls++
		if calls == 1 {
			return nil, busy
		}
		return text("page"), nil
	}}
	if calls != 0 {
		t.Fatal("eager load")
	}
	if _, err := d.read(); err != busy {
		t.Fatal(err)
	}
	for i := 0; i < 2; i++ {
		if got, err := d.read(); err != nil || got != "page" {
			t.Fatal(got, err)
		}
	}
	if calls != 2 {
		t.Fatal(calls)
	}
}
```

```rust
use std::cell::Cell;

trait Document {
    fn read(&mut self) -> Result<&str, &'static str>;
}
impl Document for String {
    fn read(&mut self) -> Result<&str, &'static str> {
        Ok(self.as_str())
    }
}

struct Lazy<F> {
    load: F,
    current: Option<String>,
}
impl<F: FnMut() -> Result<String, &'static str>> Document for Lazy<F> {
    fn read(&mut self) -> Result<&str, &'static str> {
        let doc = match &mut self.current {
            Some(doc) => doc,
            slot @ None => slot.insert((self.load)()?),
        };
        doc.read()
    }
}

#[test]
fn lazy_read() {
    let calls = Cell::new(0);
    let mut doc = Lazy {
        load: || {
            calls.set(calls.get() + 1);
            if calls.get() == 1 {
                Err("busy")
            } else {
                Ok("page".to_owned())
            }
        },
        current: None,
    };
    assert_eq!(calls.get(), 0);
    assert_eq!(doc.read(), Err("busy"));
    assert_eq!(doc.read(), Ok("page"));
    assert_eq!(doc.read(), Ok("page"));
    assert_eq!(calls.get(), 2);
}
```
