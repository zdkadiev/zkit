# Duplicate Observed Data

Дублирование видимых данных · [Fowler, ch. 8](../chapters.md#f8) · p. 207

A display holds editable state needed by policy. Create an authoritative model and keep a derived projection synchronized.

**Steps.** Initialize the projection, route edits to one writer and refresh on accepted changes. Add origin or equality checks for feedback. Unsubscribe at teardown.

**Check and reconsider.** Check initial and updated displays. Late notifications, rejected edits and echoes need explicit handling. Read directly when a snapshot suffices.

**Compare** [Separate Domain from Presentation](separate-domain-from-presentation.md), [Encapsulate Field](encapsulate-field.md).

## Go

```go
package example

import "testing"

func before(initial int) int {
	display := initial
	display++
	return display
}

type model struct {
	value  int
	notify func(int)
}

func (m *model) set(v int) {
	m.value = v
	m.notify(v)
}

func after(initial int) int {
	display := 0
	m := model{notify: func(v int) { display = v }}
	m.set(initial)
	if display != initial {
		panic("initial")
	}
	m.set(m.value + 1)
	return display
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 1}, {2, 3}, {7, 8}} {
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
fn before(initial: i32) -> i32 {
    let mut display = initial;
    display += 1;
    display
}

struct Model(i32);

impl Model {
    fn set(&mut self, v: i32, notify: impl FnOnce(i32)) {
        self.0 = v;
        notify(v)
    }
}

fn after(initial: i32) -> i32 {
    let mut display = 0;
    let mut m = Model(0);
    m.set(initial, |v| display = v);
    assert_eq!(display, initial);
    m.set(m.0 + 1, |v| display = v);
    display
}

#[test]
fn behavior() {
    for (input, want) in [(0, 1), (2, 3), (7, 8)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
