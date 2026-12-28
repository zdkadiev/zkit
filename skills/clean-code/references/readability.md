# Put information where the reader needs it

*Clean Code*, ch. 4 (pp. 53–74) and ch. 5 (pp. 75–92).

## Keep the facts code cannot carry alone

A comment can drift independently of the behavior (pp. 53–55, 59–71). Before editing one, run through an example and check the contract or history it claims to describe. A contradiction may expose a defect in the implementation. Resolve the intended behavior before deciding which side to change.

| A reader needs to know | Useful action | When to leave it alone |
|---|---|---|
| What a dense expression means | Name the value or decision and add an example at the boundary. | A familiar local idiom can be clearer inline. |
| Why a surprising check exists | Explain the external constraint, consequence of removal and when it expires. Cover the case in a test. | A rationale can still matter when the code is obvious. |
| How to call a public operation | Document units, lifetime, defaults, errors, side effects and partial success where relevant. | Keep useful generated documentation and required notices. |
| Who changed what and when | Use version history for obsolete journals and deleted implementations. Track a real deferred decision with an owner or issue. | Preserve licenses, attribution requirements and examples clearly marked as examples. |

The useful examples on pp. 55–59 include warnings, intent and API documentation. The rewrite on pp. 71–74 shows how much can move into code. Avoid remote descriptions of another module’s current internals. Put a guarantee at its owner and link to it if callers depend on it.

## Make the scan path short

Lead with the operation or public contract. Group related statements, leave space between phases and keep helpers, tests and constants near the behavior they explain where project conventions allow (pp. 76–85). Scope a local to its use without separating resource acquisition from cleanup. When a reviewer must scroll repeatedly between two facts, check the abstraction boundary before moving lines.

Use the project’s formatter and team conventions (pp. 85–92). Avoid manual alignment that churns when one name grows. Follow an enforced width. Otherwise wrap for meaning, especially around predicates, and keep a focused diff. Mechanical restyling across unrelated files obscures a behavioral review.

## Go — state the lifetime on the public operation

A caller may retain the returned bytes and later reuse the input buffer. A line comment saying “slice the header” misses the aliasing. Go documentation starts with the exported name. The test makes the ownership promise observable.

```go
package packet

import "testing"

// Header returns a view of the first two bytes of packet.
// It shares storage with packet. Copy it before reusing the input buffer.
// For a short packet Header returns nil.
func Header(packet []byte) []byte {
	if len(packet) < 2 {
		return nil
	}
	return packet[:2:2]
}

func TestHeaderSharesBytesButCannotAppendIntoPayload(t *testing.T) {
	packet := []byte{1, 2, 3}
	header := Header(packet)
	header[0] = 4
	extended := append(header, 5)
	if packet[0] != 4 || packet[2] != 3 || extended[2] != 5 {
		t.Fatalf("packet %v, extended %v", packet, extended)
	}
	if Header(packet[:1]) != nil {
		t.Fatal("short packet accepted")
	}
}
```

## Rust — document the protocol exception

Use `///` on public items. Describe errors, panics or safety obligations when applicable. Put examples of public use in runnable documentation where the project supports it. Keep the rationale for the odd rule beside the branch that implements it.

```rust
/// Decodes the sender's batch size in records.
///
/// # Errors
/// Returns the offending byte when the sender uses a reserved value.
pub fn batch_size(byte: u8) -> Result<u16, u8> {
    match byte {
        // Legacy devices use zero to request a full 256-record page.
        0 => Ok(256),
        1..=200 => Ok(u16::from(byte)),
        reserved => Err(reserved),
    }
}

#[test]
fn legacy_zero_and_reserved_values_stay_distinct() {
    assert_eq!(batch_size(0), Ok(256));
    assert_eq!(batch_size(200), Ok(200));
    assert_eq!(batch_size(201), Err(201));
}
```

A private arithmetic helper rarely needs a paragraph paraphrasing its implementation. Here a protocol change could turn a valid legacy request into an empty page, so removing the warning has a concrete cost.
