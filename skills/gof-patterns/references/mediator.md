# Mediator · Посредник

GoF pp. 322–324 · Head First pp. 627–628 · Shvets pp. 312–316

**Evidence.** A player, announcement channel and mute control depend on each other’s callbacks. The player pauses during an announcement. When the announcement ends it resumes even though the listener has since pressed mute. There is one interaction rule spanning the three peers.

**Collaboration.** Peers report changes to a mediator. It owns the interaction state, computes the desired player state and sends a command only on a change. Peers no longer need to know about one another. Keep the mediator scoped to this interaction. Specify whether callbacks can reenter it, what happens on failed commands and how concurrent inputs are serialized. Centralizing every unrelated rule would create a new dependency bottleneck.

**Simplify when** one peer just needs to know an event occurred. A callback or [Observer](observer.md) suffices for independent subscribers. A [Facade](facade.md) gives clients a simpler entry point. Remove the mediator when it becomes a pass-through with no coordination rule.

**Refactor.** Trace the old callbacks, including a duplicate and a mute during an announcement. Extract a pure desired-state calculation. Route one interaction through it, disengage the old writer and compare the command trace. Here commands are infallible, inputs serialized and the player initially audible.

```go
package playback

import (
	"slices"
	"testing"
)

type mixer struct {
	muted, announcing bool
	setAudible        func(bool)
}

func (m *mixer) change(muted, announcing bool) {
	was := !m.muted && !m.announcing
	m.muted, m.announcing = muted, announcing
	if now := !muted && !announcing; now != was {
		m.setAudible(now)
	}
}
func (m *mixer) mute(on bool)     { m.change(on, m.announcing) }
func (m *mixer) announce(on bool) { m.change(m.muted, on) }

func TestMuteDuringAnnouncement(t *testing.T) {
	var calls []bool
	m := mixer{setAudible: func(on bool) { calls = append(calls, on) }}
	m.announce(true)
	m.mute(true)
	m.announce(false)
	m.announce(false)
	if !slices.Equal(calls, []bool{false}) {
		t.Fatal(calls)
	}
	m.mute(false)
	if !slices.Equal(calls, []bool{false, true}) {
		t.Fatal(calls)
	}
}
```

```rust
enum Event {
    Mute(bool),
    Announcement(bool),
}

#[derive(Default)]
struct Mixer {
    muted: bool,
    announcing: bool,
}

impl Mixer {
    fn audible(&self) -> bool {
        !self.muted && !self.announcing
    }
    fn handle(&mut self, event: Event, mut set_audible: impl FnMut(bool)) {
        let was = self.audible();
        match event {
            Event::Mute(on) => self.muted = on,
            Event::Announcement(on) => self.announcing = on,
        }
        if self.audible() != was {
            set_audible(self.audible());
        }
    }
}

#[test]
fn mute_during_announcement() {
    use Event::*;
    let mut mixer = Mixer::default();
    let mut calls = Vec::new();
    for event in [
        Announcement(true),
        Mute(true),
        Announcement(false),
        Announcement(false),
    ] {
        mixer.handle(event, |on| calls.push(on));
    }
    assert_eq!(calls, [false]);
    mixer.handle(Mute(false), |on| calls.push(on));
    assert_eq!(calls, [false, true]);
}
```
