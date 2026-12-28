# Establish what a dependency actually promises

*Clean Code*, ch. 8 (pp. 113–120).

## Start with one caller’s need

A general library may allow deletion, mutation or configuration that its consumer should never need (pp. 114–116). Trace one request in and one result back. List the minimum capability, ownership of buffers or handles, units, defaults, ordering, partial results and error meanings that matter. Include version or feature settings when a guarantee depends on them.

- Use the library directly when its meaning fits, its surface is small and the dependency is already local. A wrapper that mirrors every method inherits every incompatible change.
- Translate at one boundary when callers repeatedly convert units, handle legacy spellings or rely on undocumented behavior. Name the local operation for its purpose. A function can suffice. A consumer-owned interface or trait helps when substituting a dependency changes real testing or deployment choices.
- If the provider is still unknown, describe what the consumer needs and build a small example around that expectation (pp. 118–120). Mark unverified assumptions. A fake matching your expectations offers no evidence about the real provider.

## Go — learn from the real decoder

A three-column feed allows embedded commas and an absent price encoded as an empty cell. The consumer ignores the last column. A split on commas would misalign the row. A learning test exercises the actual parser and the settings the consumer uses (pp. 116–118). The second test records a rejection the application must honor even when a decoder also returns a partial record.

```go
package feeds

import (
	"encoding/csv"
	"errors"
	"strings"
	"testing"
)

func readRecord(line string) ([]string, error) {
	reader := csv.NewReader(strings.NewReader(line))
	reader.FieldsPerRecord = 3
	return reader.Read()
}

func TestQuotedCommaAndEmptyPrice(t *testing.T) {
	row, err := readRecord(`"tea, loose",,summer`)
	if err != nil || len(row) != 3 || row[0] != "tea, loose" || row[1] != "" || row[2] != "summer" {
		t.Fatalf("row %q, error %v", row, err)
	}
}

func TestShortRowHasARecordAndAnError(t *testing.T) {
	row, err := readRecord("tea,5")
	if !errors.Is(err, csv.ErrFieldCount) || len(row) != 2 {
		t.Fatalf("row %q, error %v", row, err)
	}
}
```

This checks one record with three columns, including a third whose value the consumer ignores. If the feed can add arbitrary columns or contain multiple records, revisit the width rule and iteration. Test the consumer separately to ensure a rejected record cannot produce a write.

## Rust — keep a wire convention local

Suppose a device encodes a temperature as signed little-endian tenths of a degree and reserves one value for “sensor absent.” A short reply is a transport problem. The adapter can hide the sentinel without losing the distinction.

```rust
#[derive(Debug, PartialEq)]
struct TenthsCelsius(i16);

#[derive(Debug, PartialEq)]
struct WrongLength(usize);

fn decode_sample(bytes: &[u8]) -> Result<Option<TenthsCelsius>, WrongLength> {
    let pair = bytes.try_into().map_err(|_| WrongLength(bytes.len()))?;
    match i16::from_le_bytes(pair) {
        i16::MIN => Ok(None),
        value => Ok(Some(TenthsCelsius(value))),
    }
}

#[test]
fn distinguishes_negative_zero_absent_and_malformed() {
    assert_eq!(decode_sample(&[0xf6, 0xff]), Ok(Some(TenthsCelsius(-10))));
    assert_eq!(decode_sample(&[0, 0]), Ok(Some(TenthsCelsius(0))));
    assert_eq!(decode_sample(&[0, 0x80]), Ok(None));
    assert_eq!(decode_sample(&[1]), Err(WrongLength(1)));
    assert_eq!(decode_sample(&[1, 0, 0]), Err(WrongLength(3)));
}
```

These synthetic inputs establish the decoding policy. Verifying a physical device requires separate evidence.

## Check compatibility in both directions

Keep a small set of representative inputs and expected observations independent of the adapter implementation. For a dependency upgrade, replay them against the versions actually used. For a published protocol, check an old reader against new output and a new reader against old input. Include unknown variants, omissions, malformed values and failures after a partial effect where relevant. A round trip through two functions with the same bug can pass.

When a result differs, decide whether to adapt locally, migrate consumers or reject the upgrade. Record which behavior was observed and which remains an assumption. Do not silently turn an unrecognized status into success.
