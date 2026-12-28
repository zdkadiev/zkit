# Find the interleaving that breaks the promise

*Clean Code*, ch. 13 (pp. 177–191) and appendix A (pp. 317–347).

## Write the invariant and the competing steps

Concurrency can overlap waiting or distribute computation. First identify what can run independently and what must appear indivisible (pp. 178–185, 317–326). For each mutable value list its owner, readers, writers, aliases and lifetime. Include cancellation, retries and callbacks. A single owner, an immutable snapshot or a pure worker may remove the need for sharing. A copied slice header can still share storage. A Rust `Arc` shares ownership, and thread safety of individual operations still leaves the sequence to reason about.

Suppose two workers claim the same job. Both read “missing,” both insert their own ID, both perform the effect. Each map method can be thread-safe throughout. **The decision to grant the claim must have one point at which it takes effect.** Put the check and write behind one operation on the owner (pp. 326–333). A caller-side lock works only if every access follows the same discipline. If the owner spans processes, enforce the guarantee at their common store. A local mutex cannot do it.

**Correction to p. 329.** The synchronized wrapper’s `putIfAbsent` condition is reversed. Its positive presence check skips a missing key and replaces an existing value. Insert only on absence under the same lock, or use an atomic operation with that contract. Test both initial states, including a stored zero. Locking a wrong condition still produces a wrong result.

## Go — distinguish winning the claim from finding it

```go
package claims

import (
	"sync"
	"testing"
)

type claims struct{ owners sync.Map }

func (c *claims) claim(job string, worker int) (owner int, won bool) {
	actual, loaded := c.owners.LoadOrStore(job, worker)
	return actual.(int), !loaded
}

func TestFirstOwnerSurvivesAnotherClaim(t *testing.T) {
	var c claims
	if owner, won := c.claim("a", 0); !won || owner != 0 {
		t.Fatalf("first: owner %d, won %t", owner, won)
	}
	if owner, won := c.claim("a", 7); won || owner != 0 {
		t.Fatalf("second: owner %d, won %t", owner, won)
	}
}

func TestContendersObserveOneWinner(t *testing.T) {
	var c claims
	type result struct {
		worker, owner int
		won           bool
	}
	start := make(chan struct{})
	results := make(chan result, 2)
	for worker := 1; worker <= 2; worker++ {
		go func(id int) {
			<-start
			owner, won := c.claim("b", id)
			results <- result{id, owner, won}
		}(worker)
	}
	close(start)
	a, b := <-results, <-results
	if a.won == b.won || a.owner != b.owner ||
		a.won != (a.worker == a.owner) || b.won != (b.worker == b.owner) {
		t.Fatalf("inconsistent results: %+v %+v", a, b)
	}
}
```

Here only `claim` stores values, all of type `int`. The zero value of `claims` is ready for use. Do not copy it after first use. `loaded` means someone already stored the value. Computing an irreversible effect as an argument to `LoadOrStore` would still run it for losers. This example protects one process while the entry lives. A crash between claim and effect requires a separate recovery decision.

## Contention and progress

- **Lock scope.** Protect the entire invariant, then move unrelated work out. An unlock before the write reopens the race. Holding a lock across I/O, callbacks or a Rust `.await` can block progress or invite re-entry. If a snapshot goes stale, revalidate a version at commit. A retryable compare-and-swap loop must tolerate repeated computation without repeating external effects.
- **Deadlock and starvation (pp. 183–186, 335–338).** Draw the wait cycle, including channel capacity and joins. Avoid holding one resource while waiting for another or acquire shared locks in a consistent order. Release all on failure. Repeated try-lock attempts can still starve one participant. Check fairness requirements explicitly.
- **Throughput (pp. 317–321, 333–335, 343–347).** Identify the bottleneck before scaling workers. Vary worker count and queue bounds under the same workload. Compare throughput, tail latency, memory, blocked time and error rate. A CPU-bound loop, a slow downstream and a contended lock call for different changes. A deeper queue can hide overload by increasing wait time.

## Rust — give shutdown an owner

A bounded producer hands owned jobs to a worker. The contract is to drain accepted work. The sender must go away **before** the join or the worker may wait forever for another item. A retained clone keeps the channel open.

```rust
use std::sync::mpsc::sync_channel;
use std::thread;

fn drain(jobs: Vec<String>) -> thread::Result<Vec<String>> {
    let (sender, receiver) = sync_channel(1);
    let worker = thread::spawn(move || receiver.into_iter().collect());
    for job in jobs {
        if sender.send(job).is_err() {
            break;
        }
    }
    drop(sender);
    worker.join()
}

#[test]
fn stops_when_idle_and_drains_a_backlog_in_order() {
    assert!(drain(vec![]).unwrap().is_empty());
    let jobs = vec!["a".to_owned(), "b".to_owned(), "c".to_owned()];
    assert_eq!(drain(jobs.clone()).unwrap(), jobs);
}
```

The worker here only collects. A real fallible worker must report why it stopped and account for unprocessed jobs. Closing the input alone cannot unblock a worker stuck downstream. For immediate cancellation define who stops intake, wakes blocked sends and receives, handles accepted work, releases resources and waits for termination. In Go the sending side normally owns closure. A receiver closing a channel while a producer can still send risks a panic.

## Test the failure you described

Test the sequential rule first. For a split check and write, pause both readers after the empty observation and let both proceed. Assert one owner and one effect. The simultaneous start above creates competition but cannot force that exact schedule. Use a controllable boundary in a reproduction, never sleeps as evidence. Run Go tests with `-race` where supported. Race detection can miss an incorrect sequence of synchronized operations.

Test shutdown with no work, a full queue, a blocked producer, a failed worker and cancellation during an effect. Use bounded waits to diagnose a hang, then verify termination and final state. Vary schedules, worker counts and environments where useful (pp. 186–191, 339–342). A passing stress run samples executions. A rare failure merits investigation.
