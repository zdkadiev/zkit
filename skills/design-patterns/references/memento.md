# Memento · Снимок (хранитель)

GoF pp. 332–334 · Head First pp. 629–630 · Shvets pp. 328–332

**Evidence.** An editor must restore an earlier document exactly, including its cursor. Undo code outside the editor has started assigning individual fields, losing the relationship between text and cursor. An inverse edit cannot recover overwritten content.

**Collaboration.** The originator captures and restores a consistent snapshot. The history keeper retains an opaque token and chooses when to offer it back. Hide internals at the package or module boundary. Validate owner and schema before restoration. Isolate mutable data both when saving and when reusing a snapshot. Bound the history by memory and lifetime. Snapshots can retain deleted data.

**Simplify when** one previous scalar or an inverse [Command](command.md) is sufficient. [Prototype](prototype.md) starts another instance. Restore cannot retract an external notification. Remove full copies if immutable versions already support returning to an earlier revision.

**Refactor.** Freeze an undo trace that changes both data and cursor. Move capture into the owner. Replace external field assignments with a single restore operation. Test an unrelated owner, a second restore after mutation and unchanged state on refusal. The examples assume stable, unique document IDs and trusted snapshots created by this editor.

```go
package editor

import (
	"slices"
	"testing"
)

type document struct {
	id     int
	text   []byte
	cursor int
}
type snapshot struct {
	id     int
	text   []byte
	cursor int
}

func (d *document) save() snapshot {
	return snapshot{d.id, slices.Clone(d.text), d.cursor}
}
func (d *document) restore(s snapshot) bool {
	if s.id != d.id {
		return false
	}
	d.text, d.cursor = slices.Clone(s.text), s.cursor
	return true
}

func TestUndo(t *testing.T) {
	d := document{1, []byte("ab"), 1}
	saved := d.save()
	for i := 0; i < 2; i++ {
		d.text[0], d.cursor = 'x', 0
		if !d.restore(saved) || string(d.text) != "ab" || d.cursor != 1 {
			t.Fatal(d)
		}
	}
	other := document{2, []byte("z"), 0}
	if other.restore(saved) || string(other.text) != "z" || other.cursor != 0 {
		t.Fatal(other)
	}
}
```

```rust
#[derive(Clone, Debug, PartialEq)]
struct Document {
    id: u64,
    text: String,
    cursor: usize,
}
struct Snapshot(Document);

impl Document {
    fn save(&self) -> Snapshot {
        Snapshot(self.clone())
    }
    fn restore(&mut self, s: &Snapshot) -> bool {
        if self.id != s.0.id {
            return false;
        }
        self.clone_from(&s.0);
        true
    }
}

#[test]
fn undo() {
    let mut doc = Document {
        id: 1,
        text: "ab".into(),
        cursor: 1,
    };
    let saved = doc.save();
    for _ in 0..2 {
        doc.text.clear();
        doc.cursor = 0;
        assert!(doc.restore(&saved));
        assert_eq!((doc.text.as_str(), doc.cursor), ("ab", 1));
    }
    let mut other = Document {
        id: 2,
        text: "z".into(),
        cursor: 0,
    };
    let before = other.clone();
    assert!(!other.restore(&saved));
    assert_eq!(other, before);
}
```
