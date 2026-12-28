# Prototype · Прототип

GoF pp. 148–151 · Head First pp. 631–632 · Shvets pp. 128–132

**Evidence.** Users configure a processing recipe at runtime and start independent runs from it. Reconstructing the recipe by hand drops nested settings when fields are added. The desired starting state already exists.

**Collaboration.** The owner defines how to fork a configured instance. Copy mutable settings that belong to each run, share only deliberately shared resources and regenerate run identity. A shallow Go slice copy aliases its backing store. Rust’s `Clone` follows each field’s semantics, so cloning an `Arc` still shares its target. Handles, cyclic graphs and derived caches need explicit decisions. Measure before claiming a speedup.

**Simplify when** immutable configuration plus a small fresh run state is enough. Prefer a constructor for cheap defaults or [Builder](builder.md) for staged input. [Memento](memento.md) restores an existing owner. Retire copying if a shared immutable recipe and an explicit per-run overlay make ownership clearer.

**Refactor.** Record the expected starting values and fields that must reset. Introduce a fork operation beside the existing setup. Compare results, then mutate a nested field in one run and check its sibling and source. Migrate one setup path at a time. The caller supplies a fresh ID here.

```go
package recipe

import (
	"slices"
	"testing"
)

type run struct {
	id         int
	thresholds []int
	completed  int
}

func (r run) fork(id int) run {
	return run{id: id, thresholds: slices.Clone(r.thresholds)}
}

func TestIndependentRuns(t *testing.T) {
	src := run{id: 1, thresholds: []int{8, 9}, completed: 7}
	a, b := src.fork(2), src.fork(3)
	if a.id != 2 || b.id != 3 || a.completed != 0 || !slices.Equal(a.thresholds, src.thresholds) {
		t.Fatal(a, b)
	}
	a.thresholds[0] = 10
	if src.thresholds[0] != 8 || b.thresholds[0] != 8 || src.completed != 7 {
		t.Fatal(src, b)
	}
}
```

```rust
struct Run {
    id: u32,
    thresholds: Vec<i32>,
    completed: usize,
}

impl Run {
    fn fork(&self, id: u32) -> Self {
        Self {
            id,
            thresholds: self.thresholds.clone(),
            completed: 0,
        }
    }
}

#[test]
fn independent_runs() {
    let src = Run {
        id: 1,
        thresholds: vec![8, 9],
        completed: 7,
    };
    let mut a = src.fork(2);
    let b = src.fork(3);
    assert_eq!((a.id, b.id, a.completed), (2, 3, 0));
    assert_eq!(a.thresholds, src.thresholds);
    a.thresholds[0] = 10;
    assert_eq!(b.thresholds, vec![8, 9]);
    assert_eq!(src.thresholds, vec![8, 9]);
    assert_eq!(src.completed, 7);
}
```
