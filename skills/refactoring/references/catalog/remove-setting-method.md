# Remove Setting Method

Удаление метода установки значения · [Fowler, ch. 10](../chapters.md#f10) · p. 317

An ID is assigned once immediately after construction. Setting it in the constructor prevents a partially initialized object.

**Steps.** Find every write including deserialization. Supply the value during construction, migrate builders and remove the setter after ruling out legitimate later changes.

**Check and reconsider.** Zero is a valid identifier here. Hiding a setter alone cannot freeze exported fields or referenced data.

**Compare** [Encapsulate Field](encapsulate-field.md), [Replace Constructor with Factory Method](replace-constructor-with-factory-method.md).

## Go

```go
package example

import "testing"

type oldJob struct{ id int }

func (j *oldJob) setID(n int) { j.id = n }

func before(identifier int) int {
	j := oldJob{}
	j.setID(identifier)
	return j.id
}

type job struct{ id int }

func newJob(id int) job { return job{id: id} }

func after(identifier int) int { return newJob(identifier).id }

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 0}, {1, 1}, {9, 9}} {
		if got := before(tc.input); got != tc.want {
			t.Errorf("before(%d) = %d, want %d", tc.input, got, tc.want)
		}
		if got := after(tc.input); got != tc.want {
			t.Errorf("after(%d) = %d, want %d", tc.input, got, tc.want)
		}
	}
}
```

## Rust

```rust
#[derive(Default)]
struct OldJob {
    i: i32,
}

impl OldJob {
    fn set_id(&mut self, id: i32) {
        self.i = id
    }
}

fn before(identifier: i32) -> i32 {
    let mut j = OldJob::default();
    j.set_id(identifier);
    j.i
}

struct Job {
    id: i32,
}

impl Job {
    fn new(id: i32) -> Self {
        Self { id }
    }
}

fn after(identifier: i32) -> i32 {
    Job::new(identifier).id
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (1, 1), (9, 9)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
