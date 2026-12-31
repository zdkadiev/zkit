# State · Состояние

GoF pp. 353–356 · Head First pp. 429–431 · Shvets pp. 360–363

**Evidence.** The same request has a different legal outcome after earlier events. A reserved job may finish or be cancelled. Both release one slot. Repeated notifications and a late cancellation must preserve the first terminal outcome and release nothing further.

**Collaboration.** One owner holds the current state and applies an event under its guards. The classic pattern delegates behavior to a state object. Closed transitions often fit an enum and exhaustive match, with no hierarchy. Keep a single source of truth for transitions and effects. The examples return a release decision under serialized delivery. They do not make a separate external release atomic with recording the outcome.

**Simplify when** a small table already makes all legal transitions clear. Remove per-state types that just forward to the same switch. Use [Strategy](strategy.md) for a caller-selected algorithm independent of history. Prefer distinct state implementations when several operations really change together and are obscured by repeated branching.

**Refactor.** Build a table from the existing behavior, including refused events. Characterize every state/event pair. Move one transition and its effect decision at a time to the owner. Replay both terminal orders and duplicates. With concurrent writers, test the actual serialization or conditional update that prevents both from winning.

```go
package job

import "testing"

type state uint8

const (
	reserved state = iota
	finished
	cancelled
)

type event uint8

const (
	finish event = iota
	cancel
)

func (s *state) apply(e event) (release bool) {
	if *s != reserved {
		return false
	}
	switch e {
	case finish:
		*s = finished
	case cancel:
		*s = cancelled
	default:
		return false
	}
	return true
}

func TestFirstTerminalEventWins(t *testing.T) {
	for _, tc := range []struct {
		first event
		want  state
	}{{cancel, cancelled}, {finish, finished}} {
		s := reserved
		if !s.apply(tc.first) || s != tc.want {
			t.Fatal(s)
		}
		for _, next := range []event{finish, cancel} {
			if s.apply(next) || s != tc.want {
				t.Fatal("second release or outcome changed", s)
			}
		}
	}
	s := reserved
	if s.apply(event(99)) || s != reserved {
		t.Fatal("unexpected event changed a reservation")
	}
}
```

```rust
#[derive(Clone, Copy, Debug, PartialEq)]
enum State {
    Reserved,
    Finished,
    Cancelled,
}
#[derive(Clone, Copy)]
enum Event {
    Finish,
    Cancel,
}

impl State {
    fn apply(&mut self, event: Event) -> bool {
        *self = match (*self, event) {
            (Self::Reserved, Event::Finish) => Self::Finished,
            (Self::Reserved, Event::Cancel) => Self::Cancelled,
            (Self::Finished | Self::Cancelled, _) => return false,
        };
        true
    }
}

#[test]
fn first_terminal_event_wins() {
    use Event::*;
    use State::*;
    for (first, outcome) in [(Finish, Finished), (Cancel, Cancelled)] {
        let mut state = Reserved;
        assert!(state.apply(first));
        assert_eq!(state, outcome);
        for event in [Finish, Cancel] {
            assert!(!state.apply(event));
            assert_eq!(state, outcome);
        }
    }
}
```
