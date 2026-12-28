# Name the distinction a caller must make

*Clean Code*, ch. 2 (pp. 17–30).

## Read the call without its implementation

- **Intent and contrast (pp. 18–22).** Identify the thing, its role, relevant units and the decision made with it. If `accountData` and `accountInfo` can trade places without sounding wrong, try examples such as `submittedAddress` and `verifiedAddress`. Avoid a name like `queue` for an unordered set. Check the actual ordering promise before renaming.
- **Scope and speech (pp. 21–26).** A loop index or short Go receiver is easy to follow locally. A public duration or cross-module identifier needs a searchable, pronounceable name. Drop type encodings and jokes that require translation. Keep established protocol names and familiar terms like HTTP or UTF-8. Repeating the package name in every exported Go identifier rarely adds information.
- **Vocabulary (pp. 26–30).** Use the terms the team and domain experts use for policy. Use technical names for actual algorithms and protocols. Reserve one verb for one promise. `find`, `loadOrCreate` and `reserve` imply different effects. Put necessary context on a receiver, module or value type before repeating it on every field. Avoid prefixes that describe the entire product.
- **Compatibility.** A confusing local can be renamed in place. Check downstream imports, reflection, stored keys, telemetry and generated clients before renaming public symbols. An internal improvement can retain an old serialized name. A public migration may warrant a separate change.

## Go — keep wire units at the edge

A field called `timeout` once made both seconds and milliseconds plausible. Here the old key must stay. Decode to a name that carries the wire unit, then convert once. The bounded integer makes the conversion safe. A wider wire type would need a range check before multiplication.

```go
package poll

import (
	"encoding/json"
	"testing"
	"time"
)

type settings struct {
	TimeoutMillis uint32 `json:"timeout"`
}

func (s settings) timeout() time.Duration {
	return time.Duration(s.TimeoutMillis) * time.Millisecond
}

func TestExistingTimeoutKeyUsesMilliseconds(t *testing.T) {
	var s settings
	if err := json.Unmarshal([]byte(`{"timeout":1500}`), &s); err != nil {
		t.Fatal(err)
	}
	if got := s.timeout(); got != 1500*time.Millisecond {
		t.Fatalf("timeout = %v", got)
	}
}
```

Within the process `time.Duration` already carries duration semantics. Retaining a unit suffix on a duration after conversion could invite a second conversion. This example assumes omitted and zero have the same meaning.

## Rust — prevent a plausible transposition

Both a source bin and a quantity were small integers. A name helps a reader, but the wrong positional order still compiled. These roles occur across several calls. Distinct types pay for themselves by making the swap fail to type-check.

```rust
#[derive(Clone, Copy, Debug, PartialEq)]
struct BinId(u16);

#[derive(Debug, PartialEq)]
struct Units(u16);

struct Bin {
    id: BinId,
    available: Units,
}

#[derive(Debug, PartialEq)]
struct Pick {
    from: BinId,
    quantity: Units,
}

fn plan_pick(bin: &Bin, requested: Units) -> Option<Pick> {
    if requested.0 == 0 || requested.0 > bin.available.0 {
        return None;
    }
    Some(Pick {
        from: bin.id,
        quantity: requested,
    })
}

#[test]
fn plans_a_whole_pick_for_the_requested_bin() {
    let bin = Bin {
        id: BinId(91),
        available: Units(5),
    };
    let pick = plan_pick(&bin, Units(3)).unwrap();
    assert_eq!(pick.from, BinId(91));
    assert_eq!(pick.quantity, Units(3));
    assert_eq!(plan_pick(&bin, Units(6)), None);
    assert_eq!(plan_pick(&bin, Units(0)), None);
}
```

The types distinguish an ID from a quantity. Grouping availability with the bin removes another possible mistake, swapping two counts of the same type. The verb `plan` matters too. Checking one snapshot makes no reservation. Named fields alone may suffice for a one-off local record.
