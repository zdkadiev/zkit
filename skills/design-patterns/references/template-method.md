# Template Method · Шаблонный метод

GoF pp. 375–377 · Head First pp. 318–321 · Shvets pp. 386–389

**Evidence.** Every importer must decode one row, reject a blank key and store only a valid result. Decoding varies by format. One importer has started writing before validation. Check whether the order is a true invariant across formats.

**Collaboration.** The workflow owns the sequence and calls narrow hooks for the variable steps. The classic design uses an overridable method. A composed function can protect mandatory ordering in Go or Rust without inheritance. Pass a decoder its input alone. Giving it the store would let it circumvent the sequence. Limit hooks because each adds another place that could fail or reorder effects.

**Simplify when** formats differ only in a separator. Pass a value instead of a decoder. Compare [Strategy](strategy.md) when whole algorithms are interchangeable. [Factory Method](factory-method.md) can supply a product created inside the fixed flow. Remove the template if variants need incompatible orders and flags now control most steps.

**Refactor.** Capture call order on success, malformed input, missing key and failed storage. Extract the common sequence with the current decoder. Substitute another decoder and check that failure skips the write. A storage error is returned unchanged. Replaying a write still needs an independent safety decision.

```go
package ingest

import (
	"errors"
	"strings"
	"testing"
)

var errBlank = errors.New("blank key")

func ingest(row string, decode func(string) (string, error), store func(string) error) error {
	key, err := decode(row)
	if err != nil {
		return err
	}
	if strings.TrimSpace(key) == "" {
		return errBlank
	}
	return store(key)
}

func TestImportOrder(t *testing.T) {
	malformed, full := errors.New("malformed"), errors.New("full")
	plain := func(s string) (string, error) { return s, nil }
	tagged := func(s string) (string, error) {
		key, ok := strings.CutPrefix(s, "id=")
		if !ok {
			return "", malformed
		}
		return key, nil
	}
	var writes []string
	save := func(k string) error { writes = append(writes, k); return nil }
	if ingest("x", tagged, save) != malformed || ingest("id= ", tagged, save) != errBlank || len(writes) != 0 {
		t.Fatal(writes)
	}
	if ingest("x", plain, save) != nil || ingest("id=y", tagged, save) != nil || strings.Join(writes, ",") != "x,y" {
		t.Fatal(writes)
	}
	if ingest("x", plain, func(string) error { return full }) != full {
		t.Fatal("lost error")
	}
}
```

```rust
type Failure = &'static str;

fn ingest<'a>(
    row: &'a str,
    decode: impl FnOnce(&'a str) -> Result<&'a str, Failure>,
    store: impl FnOnce(&'a str) -> Result<(), Failure>,
) -> Result<(), Failure> {
    let key = decode(row)?;
    if key.trim().is_empty() {
        return Err("blank key");
    }
    store(key)
}

fn tagged(row: &str) -> Result<&str, Failure> {
    row.strip_prefix("id=").ok_or("malformed")
}

#[test]
fn import_order() {
    let mut writes = Vec::new();
    let mut save = |key| {
        writes.push(key);
        Ok(())
    };
    assert_eq!(ingest("x", tagged, &mut save), Err("malformed"));
    assert_eq!(ingest("id= ", tagged, &mut save), Err("blank key"));
    ingest("x", Ok, &mut save).unwrap();
    ingest("id=y", tagged, &mut save).unwrap();
    assert_eq!(writes, ["x", "y"]);
    assert_eq!(ingest("x", Ok, |_| Err("full")), Err("full"));
}
```
