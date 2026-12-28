# Builder · Строитель

GoF pp. 126–128 · Head First pp. 619–620 · Shvets pp. 113–117

**Evidence.** Assembly has ordered steps or a cross-field constraint. A batch writer knows the final count only after collecting records. Several importers currently patch the count themselves, sometimes exposing a partial batch on failure.

**Collaboration.** A director such as the import loop supplies records. The builder owns intermediate state and releases a finished representation. Validate shared constraints in the loop when several builders need them. Decide whether failure allows a retry, who owns buffers, and whether finishing consumes the builder. Accumulating everything in memory can cost more than streaming.

**Simplify when** construction is already one atomic expression. Use a literal plus validation or a constructor. [Abstract Factory](abstract-factory.md) selects compatible products while the builder assembles one result over time. Remove fluent setters that only restate a struct and hide defaults.

**Refactor.** Freeze the exact bytes for empty, full and rejected batches. Move the count and buffer behind one add operation. Check capacity before mutating. Replace one caller’s manual finalization and compare the emitted bytes. Retire direct buffer access last.

The first byte is the record count. The miniature format allows one or two single-byte records. Go returns an independent snapshot. Rust uses the same assembly steps for wire bytes and a preview, consuming the builder on completion.

```go
package batch

import "testing"

type builder struct{ records []byte }

func (b *builder) add(record byte) bool {
	if len(b.records) == 2 {
		return false
	}
	b.records = append(b.records, record)
	return true
}

func (b *builder) finish() ([]byte, bool) {
	if len(b.records) == 0 {
		return nil, false
	}
	return append([]byte{byte(len(b.records))}, b.records...), true
}

func TestBatch(t *testing.T) {
	var b builder
	if _, ok := b.finish(); ok {
		t.Fatal("empty batch")
	}
	if !b.add(7) {
		t.Fatal("first record refused")
	}
	one, ok := b.finish()
	if !ok || string(one) != "\x01\x07" {
		t.Fatal(one)
	}
	one[1] = 0
	if !b.add(8) || b.add(9) {
		t.Fatal("limit")
	}
	got, ok := b.finish()
	if !ok || string(got) != "\x02\x07\x08" {
		t.Fatal(got)
	}
}
```

```rust
trait Builder: Default {
    type Output;
    fn add(&mut self, record: u8);
    fn finish(self) -> Self::Output;
}

fn assemble<B: Builder>(records: impl IntoIterator<Item = u8>) -> Option<B::Output> {
    let mut builder = B::default();
    let mut count = 0;
    for record in records {
        if count == 2 {
            return None;
        }
        builder.add(record);
        count += 1;
    }
    (count > 0).then(|| builder.finish())
}

#[derive(Default)]
struct Wire(Vec<u8>);

impl Builder for Wire {
    type Output = Vec<u8>;
    fn add(&mut self, record: u8) {
        self.0.push(record);
    }
    fn finish(mut self) -> Vec<u8> {
        self.0.insert(0, self.0.len() as u8);
        self.0
    }
}

#[derive(Default)]
struct Preview(Vec<String>);

impl Builder for Preview {
    type Output = String;
    fn add(&mut self, record: u8) {
        self.0.push(record.to_string());
    }
    fn finish(self) -> String {
        self.0.join(", ")
    }
}

#[test]
fn bounded_batch() {
    assert_eq!(assemble::<Wire>([]), None);
    assert_eq!(assemble::<Wire>([7]), Some(vec![1, 7]));
    assert_eq!(assemble::<Wire>([7, 8]), Some(vec![2, 7, 8]));
    assert_eq!(assemble::<Preview>([7, 8]).as_deref(), Some("7, 8"));
    assert_eq!(assemble::<Preview>([7, 8, 9]), None);
}
```
