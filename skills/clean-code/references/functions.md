# Find the operation the reader needs to understand

*Clean Code*, ch. 3 (pp. 31–52).

## Evaluate an extraction at both ends

The chapter takes a tangled operation through several versions (pp. 31–39, 49–52). Try to describe the outcome with a verb and an object. A workflow can do several steps toward one result. In an import operation, decoding a row, deciding whether to admit it and saving it can read as peers. Mixing a byte offset calculation into that sequence makes the failure path harder to follow.

Extract when a name explains a decision, hides a necessary lower-level detail or isolates an effect that needs testing. Read the resulting caller, then the callee. Are inputs, failure and ordering easier to see? Inline a helper that merely restates an expression, splits one invariant between files or requires passing half the caller’s locals. Length and indentation are prompts to look, never pass/fail criteria.

## Inspect the call contract

- **Arguments (pp. 40–43).** Count the decisions a caller must make. Coordinates or a range naturally travel together. Two interchangeable amounts can be dangerous even in a short signature. Use named fields or distinct types for a real concept. A bag of unrelated options hides required inputs. Keep conventional parameters such as Go’s leading `context.Context` explicit.
- **Flags and dispatch (pp. 37–39, 41–43).** A boolean that secretly chooses between previewing and publishing deserves separate entry points. A boolean describing the value being stored may be exactly right. Keep one closed, legible switch or exhaustive match. A family of changing switches across several operations is evidence to consider a shared representation or dispatch point.
- **Effects (pp. 44–48).** Trace writes, allocation, logging, caching and lock scope through early exits. Prefer returning a value to surprising mutation. A method that makes one atomic change and returns the previous value can be safer than a separate query and update. Document which result accompanies failure. Keep the error close to the operation that can fail.
- **Control flow (pp. 48–49).** A guard can leave the successful path visible. A chain of exits that each forgets different cleanup needs a common lifetime or cleanup owner. Verify that extracting code does not shorten a transaction, release a guard too early or extend a borrow.

## Go — make the write explicit

A function called `valid` used to append accepted records as it checked them. A late missing ID left a partial update. The contract here promises all-or-nothing validation in a single goroutine. Keep the short scan and append together. A shared validation helper might earn a name if another caller needs that same rule.

```go
package batches

import (
	"errors"
	"testing"
)

var errMissingID = errors.New("missing ID")

type batch struct{ ids []string }

func (b *batch) addAll(ids []string) error {
	for _, id := range ids {
		if id == "" {
			return errMissingID
		}
	}
	b.ids = append(b.ids, ids...)
	return nil
}

func TestAddAllRejectsTheEntireInput(t *testing.T) {
	b := batch{ids: []string{"old"}}
	if err := b.addAll([]string{"new", ""}); !errors.Is(err, errMissingID) {
		t.Fatalf("error = %v", err)
	}
	if len(b.ids) != 1 || b.ids[0] != "old" {
		t.Fatalf("partial update: %v", b.ids)
	}
	if err := b.addAll([]string{"new"}); err != nil || len(b.ids) != 2 || b.ids[1] != "new" {
		t.Fatalf("valid append: %v, %v", b.ids, err)
	}
}
```

Changing a documented partial-write contract would be a behavior change. Establish what existing callers observe before adopting the two-pass approach.

## Rust — one operation can return two related facts

A length-prefixed reader needs both a payload and the unconsumed bytes. Returning slices into the input makes the lifetime visible and lets the caller decide when to advance. No mutable cursor has moved if the frame is incomplete.

```rust
fn split_frame(input: &[u8]) -> Option<(&[u8], &[u8])> {
    let (&length, body) = input.split_first()?;
    let end = usize::from(length);
    Some((body.get(..end)?, &body[end..]))
}

#[test]
fn incomplete_input_never_consumes_the_next_frame() {
    assert_eq!(split_frame(&[]), None);
    assert_eq!(split_frame(&[2, 1]), None);
    assert_eq!(split_frame(&[0, 3]), Some((b"".as_slice(), &[3][..])));
    assert_eq!(split_frame(b"\x02ab\x00"), Some((&b"ab"[..], &[0][..])));
}
```

The first bounds check protects the following slice. If the protocol later reserves a length as invalid, [distinguish that error](errors.md) from waiting for more bytes. Avoid a parser object just to reduce the number of return values.
