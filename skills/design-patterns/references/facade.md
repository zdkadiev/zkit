# Facade · Фасад

GoF pp. 223–225 · Head First pp. 291–295 · Shvets pp. 212–216

**Evidence.** Several clients repeat the same sequence of calls to a subsystem. One forgets to release a scanner when reading fails. Clients want a reading and a precise failure, with no reason to choose the acquisition sequence.

**Collaboration.** Offer a task-level operation that acquires, reads and releases. Keep device mechanics with the subsystem. State what is returned when acquisition, use or cleanup fails. Here releasing cannot fail. Rust uses a scoped guard and Go defers release after a successful acquisition. The simpler client now relies on the facade to handle the full resource lifetime.

**Simplify when** there is only one direct call or each caller needs different control. A helper function can be the whole facade. [Adapter](adapter.md) satisfies an existing contract, [Mediator](mediator.md) coordinates interactions among peers. Split or remove a facade that merely republishes the entire subsystem or accumulates unrelated policies.

**Refactor.** Capture call order on success and each failure. Move the repeated sequence unchanged behind one operation. Migrate one caller and check release runs exactly once after a successful acquisition and never after refusal. Leave specialist workflows on the lower-level API if the contract allows it.

```go
package scanner

import (
	"errors"
	"testing"
)

type device struct {
	acquire func() error
	read    func() (int, error)
	release func()
}

func sample(d device) (int, error) {
	if err := d.acquire(); err != nil {
		return 0, err
	}
	defer d.release()
	return d.read()
}

func TestSample(t *testing.T) {
	busy, offline := errors.New("busy"), errors.New("offline")
	for _, tc := range []struct {
		acquire, read error
		trace         string
		want          int
		err           error
	}{{busy, nil, "A", 0, busy}, {nil, offline, "ARX", 0, offline}, {nil, nil, "ARX", 7, nil}} {
		trace := ""
		d := device{
			acquire: func() error { trace += "A"; return tc.acquire },
			read: func() (int, error) {
				trace += "R"
				if tc.read != nil {
					return 0, tc.read
				}
				return 7, nil
			},
			release: func() { trace += "X" },
		}
		n, err := sample(d)
		if trace != tc.trace || err != tc.err || n != tc.want {
			t.Fatal(trace, n, err)
		}
	}
}
```

```rust
use std::cell::Cell;

struct Lease<'a>(&'a Cell<usize>);
impl Drop for Lease<'_> {
    fn drop(&mut self) {
        self.0.set(self.0.get() + 1);
    }
}

type Sample = Result<i32, &'static str>;

fn sample<'a>(
    acquire: impl FnOnce() -> Result<Lease<'a>, &'static str>,
    read: impl FnOnce(&Lease<'a>) -> Sample,
) -> Sample {
    let lease = acquire()?;
    read(&lease)
}

#[test]
fn lease_lifetime() {
    let releases = Cell::new(0);
    let open = || Ok(Lease(&releases));
    assert_eq!(
        sample(|| Err("busy"), |_| panic!("read without lease")),
        Err("busy")
    );
    assert_eq!(releases.get(), 0);
    assert_eq!(sample(open, |_| Err("offline")), Err("offline"));
    assert_eq!(releases.get(), 1);
    assert_eq!(sample(open, |_| Ok(7)), Ok(7));
    assert_eq!(releases.get(), 2);
}
```
