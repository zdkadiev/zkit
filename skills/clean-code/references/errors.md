# Design the failure path from the caller back

*Clean Code*, ch. 7 (pp. 103–112).

## Distinguish outcomes before choosing syntax

The chapter favors exceptions in Java so failure is hard to confuse with a valid result, cleanup is visible and low-level details do not infect every caller (pp. 104–109). In Go and Rust ordinary failures already have conventional return types. Keep that information. A panic for a missing file or malformed request can bypass the caller’s recovery decision.

| Situation | What the caller needs | Common loss of information |
|---|---|---|
| No match is expected | A Go presence flag or Rust `Option<T>` | Returning a zero value that is also a valid match |
| Lookup may fail as well | Go `(value, found, err)` with documented precedence, or Rust `Result<Option<T>, E>` | Treating an unavailable dependency as “create a new record” |
| Input violates a rule | The field or operation and a stable reason the caller can act on | Parsing a display string or exposing an entire vendor response |
| An effect may have happened | A way to check the outcome before repeating it | Retrying a timed-out write as if failure proved rollback |

A special value such as an empty collection can simplify normal flow when it has exactly the promised meaning (pp. 109–112). If an explicit empty collection means “clear” and omission means “preserve,” keep both states. Validate nil pointers at the boundary that admits them. In Go return a plain `nil` error on success. An `error` interface holding a typed nil pointer compares unequal to `nil`, so callers would take the failure path.

## Go — respect the dependency’s failure and add context

Here the store promises a presence flag. The caller must handle a failed read before looking at the flag. Wrapping exposes the underlying cause to `errors.Is` and `errors.As`. Only do that across a public boundary if accepting a dependency on that cause is intentional.

```go
package settings

import (
	"errors"
	"fmt"
	"testing"
)

func loadLimit(read func() (int, bool, error)) (int, error) {
	limit, found, err := read()
	if err != nil {
		return 0, fmt.Errorf("read download limit: %w", err)
	}
	if !found {
		return 10, nil
	}
	return limit, nil
}

func TestLoadLimit(t *testing.T) {
	offline := errors.New("offline")
	for _, tc := range []struct {
		name  string
		found bool
		cause error
		want  int
	}{
		{"unset", false, nil, 10},
		{"explicit zero", true, nil, 0},
		{"failure", false, offline, 0},
	} {
		got, err := loadLimit(func() (int, bool, error) {
			return 0, tc.found, tc.cause
		})
		if got != tc.want || !errors.Is(err, tc.cause) {
			t.Errorf("%s: got (%d, %v)", tc.name, got, err)
		}
	}
}
```

Translate several dependency errors to one domain failure when the caller can only take one action. Retain the cause for diagnosis where appropriate. Log once where the operation and impact are known. Avoid embedding sensitive input or logging and rethrowing at every layer.

## Rust — preserve absence through a fallible conversion

A missing environment override lets the caller use a default. A present but invalid override must stop startup. Converting a parse failure with `.ok()` would silently select the default. `transpose` moves the possibility of failure to the outside so `?` can propagate it.

```rust
use std::num::ParseIntError;

fn override_limit(raw: Option<&str>) -> Result<Option<u16>, ParseIntError> {
    raw.map(str::parse).transpose()
}

#[test]
fn defaults_apply_only_to_missing_input() {
    assert_eq!(override_limit(None), Ok(None));
    assert_eq!(override_limit(Some("0")), Ok(Some(0)));
    assert!(override_limit(Some("")).is_err());
    assert!(override_limit(Some("65536")).is_err());
}
```

## Make cleanup testable

Sketch the path after acquisition, after a partial effect and during cleanup before filling in the happy path (pp. 105–107). Identify who owns each resource and whether cleanup itself can fail.

- Defer a Go close only after successful acquisition. In a long loop use a per-item scope if descriptors must be released promptly. Check flush and close errors when a write’s success depends on them. Preserve the primary failure if cleanup fails too.
- In Rust let guards drop at the intended scope. Use an explicit fallible finish or commit when the caller needs a result. Drop alone cannot return one. Release a guard before unrelated blocking work if the invariant allows it.
- Inject a failure after the first effect. Check the returned error category, final state and resource release. Repeat with cleanup failing. If an operation is interrupted after submission, account for an unknown result before recommending a retry.
