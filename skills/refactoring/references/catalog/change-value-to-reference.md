# Change Value to Reference

Замена значения ссылкой · [Fowler, ch. 8](../chapters.md#f8) · p. 198

Repeated stable keys must resolve to one canonical record within a batch. Centralize lookup before sharing storage.

**Steps.** Define the identity key and lifetime. Route construction through a scoped registry, check reuse on hits and isolate misses. Compare externally visible values.

**Check and reconsider.** Verify equal keys share the new allocation. Mutations becoming visible across clients, global retention or changed equality would require a separate contract.

**Compare** [Change Reference to Value](change-reference-to-value.md), [Replace Constructor with Factory Method](replace-constructor-with-factory-method.md).

## Go

```go
package example

import "testing"

func before(key int) int {
	type record struct{ id int }
	first, second := record{key}, record{key}
	if first != second {
		panic("different records")
	}
	return second.id
}

type registry map[int]*int

func (r registry) get(k int) *int {
	if p := r[k]; p != nil {
		return p
	}
	r[k] = &k
	return &k
}

func after(key int) int {
	r := registry{}
	a, b := r.get(key), r.get(key)
	if a != b || a == r.get(key+1) {
		panic("identity")
	}
	return *b
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 0}, {4, 4}, {9, 9}} {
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
fn before(key: i32) -> i32 {
    #[derive(PartialEq)]
    struct Record(i32);
    let a = Record(key);
    let b = Record(key);
    assert!(a == b);
    b.0
}

use std::{collections::HashMap, rc::Rc};

fn after(key: i32) -> i32 {
    let mut records = HashMap::new();
    let mut get = |key| Rc::clone(records.entry(key).or_insert_with(|| Rc::new(key)));
    let a = get(key);
    let b = get(key);
    assert!(Rc::ptr_eq(&a, &b));
    assert!(!Rc::ptr_eq(&a, &get(key + 1)));
    *b
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (4, 4), (9, 9)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
