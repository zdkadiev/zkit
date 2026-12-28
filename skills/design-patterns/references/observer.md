# Observer · Наблюдатель

GoF pp. 341–344 · Head First pp. 86–88 · Shvets pp. 343–347

**Evidence.** A reading feeds a live display and an optional recorder. Subscriptions change during a session. The source should publish a completed change without encoding which panels happen to be open.

**Collaboration.** The subject owns the subscriber list. Each listener owns its reaction and a way to unsubscribe. Define the recipient set, order, error policy and whether callbacks can reenter. Here callbacks are synchronous and infallible. Dispatch snapshots subscribers in registration order. Unsubscribing during dispatch affects the next event. Snapshotting costs a copy per emission. Slow handlers block the publisher. Avoid invoking arbitrary callbacks while holding a lock.

**Simplify when** recipients are fixed or a later step depends on an earlier result. Direct calls express that order. [Mediator](mediator.md) coordinates dependent peers. [Chain of Responsibility](chain-of-responsibility.md) can stop at one handler. Remove notification indirection when it obscures a mandatory write. In-process observation offers no durable delivery guarantee.

**Refactor.** Record who sees each change. Move one optional reaction to a subscription and remove its direct call. Replay an unsubscribe mid-delivery and a second event. Keep the token lifetime explicit. The examples use stable indices with vacant slots for a bounded session. Long-lived churn needs reclamation without letting stale tokens cancel new listeners.

```go
package readings

import (
	"slices"
	"testing"
)

type feed []func(int)

func (f *feed) subscribe(fn func(int)) func() {
	i := len(*f)
	*f = append(*f, fn)
	return func() { (*f)[i] = nil }
}

func (f feed) publish(value int) {
	for _, notify := range slices.Clone(f) {
		if notify != nil {
			notify(value)
		}
	}
}

func TestSubscriptionSnapshot(t *testing.T) {
	var f feed
	var seen []int
	var stop func()
	f.subscribe(func(n int) { seen = append(seen, n); stop() })
	stop = f.subscribe(func(n int) { seen = append(seen, 10*n) })
	f.publish(1)
	f.publish(2)
	if !slices.Equal(seen, []int{1, 10, 2}) {
		t.Fatal(seen)
	}
}
```

```rust
use std::{
    cell::{Cell, RefCell},
    rc::Rc,
};

type Listener = Rc<dyn Fn(&mut Feed, i32)>;

#[derive(Default)]
struct Feed(Vec<Option<Listener>>);

impl Feed {
    fn subscribe(&mut self, listener: Listener) -> usize {
        self.0.push(Some(listener));
        self.0.len() - 1
    }
    fn unsubscribe(&mut self, token: usize) {
        self.0[token] = None;
    }
    fn publish(&mut self, value: i32) {
        for notify in self.0.clone().into_iter().flatten() {
            notify(self, value);
        }
    }
}

#[test]
fn subscription_snapshot() {
    let mut feed = Feed::default();
    let seen = Rc::new(RefCell::new(Vec::new()));
    let display = Rc::clone(&seen);
    let recorder_token = Rc::new(Cell::new(None));
    let stop = Rc::clone(&recorder_token);
    feed.subscribe(Rc::new(move |f, n| {
        display.borrow_mut().push(n);
        if let Some(token) = stop.take() {
            f.unsubscribe(token);
        }
    }));
    let recorder = Rc::clone(&seen);
    let token = feed.subscribe(Rc::new(move |_, n| recorder.borrow_mut().push(10 * n)));
    recorder_token.set(Some(token));
    feed.publish(1);
    feed.publish(2);
    assert_eq!(*seen.borrow(), [1, 10, 2]);
}
```
