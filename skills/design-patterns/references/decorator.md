# Decorator · Декоратор

GoF pp. 212–214 · Head First pp. 121–125 · Shvets pp. 201–205

**Evidence.** Different callers need independent combinations of instrumentation and bounded retry around the same read. Subclasses or parallel functions for every combination already disagree about failure counts.

**Collaboration.** Each wrapper accepts the same operation it provides. Composition order controls what it observes. Counting outside retry measures logical requests. Counting inside measures attempts. Decide which failures are retryable, how cancellation propagates and whether replay is safe. Every layer adds a call and can obscure the original error. The counters below belong to a single sequential test.

**Simplify when** every caller needs the same sequence. Inline it in one function. Use [Proxy](proxy.md) when the point is to govern access. Use [Strategy](strategy.md) to choose between alternative algorithms. Remove wrappers that only forward arguments after checking for implicit behavior such as timing or cleanup.

**Refactor.** Record return values, errors and call counts. Wrap one existing call with one concern. Add the next layer only after checking both orders against a transient failure. For a permanent error verify that the original failure returns after one attempt. Reversing the layers in this example must change the counters.

```go
package metrics

import (
	"errors"
	"testing"
)

type read func() error

var errBusy = errors.New("busy")

func counted(next read, n *int) read {
	return func() error {
		*n++
		return next()
	}
}

func retryBusy(next read) read {
	return func() error {
		err := next()
		if errors.Is(err, errBusy) {
			return next()
		}
		return err
	}
}

func TestCounterOrder(t *testing.T) {
	var requests, attempts int
	failure := errBusy
	source := func() error {
		err := failure
		failure = nil
		return err
	}
	run := counted(retryBusy(counted(source, &attempts)), &requests)
	if err := run(); err != nil || requests != 1 || attempts != 2 {
		t.Fatal(err, requests, attempts)
	}
	permanent := errors.New("missing")
	failure = permanent
	if err := run(); err != permanent || requests != 2 || attempts != 3 {
		t.Fatal(err, requests, attempts)
	}
}
```

```rust
use std::cell::Cell;

type Outcome = Result<(), &'static str>;

fn counted<'a>(
    mut next: impl FnMut() -> Outcome + 'a,
    n: &'a Cell<u32>,
) -> impl FnMut() -> Outcome + 'a {
    move || {
        n.set(n.get() + 1);
        next()
    }
}

fn retry_busy(mut next: impl FnMut() -> Outcome) -> impl FnMut() -> Outcome {
    move || match next() {
        Err("busy") => next(),
        other => other,
    }
}

#[test]
fn counter_order() {
    let (requests, attempts) = (Cell::new(0), Cell::new(0));
    let mut answers = [Err("busy"), Ok(()), Err("missing")].into_iter();
    let source = || answers.next().unwrap();
    let mut read = counted(retry_busy(counted(source, &attempts)), &requests);
    assert_eq!(read(), Ok(()));
    assert_eq!((requests.get(), attempts.get()), (1, 2));
    assert_eq!(read(), Err("missing"));
    assert_eq!((requests.get(), attempts.get()), (2, 3));
}
```
