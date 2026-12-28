# Abstract Factory · Абстрактная фабрика

GoF pp. 115–117 · Head First pp. 189–194 · Shvets pp. 96–99

**Evidence.** A version selects several products that must interoperate. An archive job needs a writer now and a reader for verification later. Picking each independently has produced files the job cannot reopen. Try a mixed pair explicitly.

**Collaboration.** Select one factory at the job boundary. Ask that same instance for each product. The workflow knows the operations and the factory knows the compatibility rules. A new format supplies the whole family. A new product such as an index forces every family to change. Escaped products can still be mixed, so control assembly or carry a format witness.

**Simplify when** only one product varies. Compare [Factory Method](factory-method.md) for a construction hook or a single codec value for a pair always used together. If only a delimiter changes, pass it as data. Remove the family when all combinations become legal and independent.

**Refactor.** Capture round trips and cross-version rejection. Move the two selections into one constructor, preserving old tags. Pass the selected family to one job, then delete its duplicate switches. Check old archives as well as newly produced ones because a coordinated encoding bug can pass a round trip.

The examples use separate function products and known encodings of the byte 31.

```go
package archive

import (
	"strconv"
	"strings"
	"testing"
)

type family interface {
	writer() func(byte) string
	reader() func(string) (byte, bool)
}

type recordFormat struct {
	tag  string
	base int
}

func (f recordFormat) writer() func(byte) string {
	return func(n byte) string { return f.tag + strconv.FormatUint(uint64(n), f.base) }
}

func (f recordFormat) reader() func(string) (byte, bool) {
	return func(record string) (byte, bool) {
		digits, ok := strings.CutPrefix(record, f.tag)
		if !ok {
			return 0, false
		}
		n, err := strconv.ParseUint(digits, f.base, 8)
		if err != nil {
			return 0, false
		}
		return byte(n), true
	}
}

func TestArchiveFamilies(t *testing.T) {
	decimal, hex := recordFormat{"d:", 10}, recordFormat{"x:", 16}
	for _, tc := range []struct {
		factory family
		want    string
	}{{decimal, "d:31"}, {hex, "x:1f"}} {
		write, read := tc.factory.writer(), tc.factory.reader()
		if got := write(31); got != tc.want {
			t.Fatal(got)
		}
		if n, ok := read(tc.want); !ok || n != 31 {
			t.Fatal(n, ok)
		}
	}
	if _, ok := hex.reader()(decimal.writer()(31)); ok {
		t.Fatal("mixed formats")
	}
}
```

```rust
enum Format {
    Decimal,
    Hex,
}
impl Format {
    fn writer(&self) -> fn(u8) -> String {
        match self {
            Self::Decimal => |n| format!("d:{n}"),
            Self::Hex => |n| format!("x:{n:x}"),
        }
    }
    fn reader(&self) -> fn(&str) -> Option<u8> {
        match self {
            Self::Decimal => |s| s.strip_prefix("d:")?.parse().ok(),
            Self::Hex => |s| u8::from_str_radix(s.strip_prefix("x:")?, 16).ok(),
        }
    }
}

#[test]
fn archive_families() {
    use Format::*;
    for (factory, expected) in [(Decimal, "d:31"), (Hex, "x:1f")] {
        let (write, read) = (factory.writer(), factory.reader());
        assert_eq!(write(31), expected);
        assert_eq!(read(expected), Some(31));
    }
    assert_eq!(Hex.reader()(&Decimal.writer()(31)), None);
}
```
