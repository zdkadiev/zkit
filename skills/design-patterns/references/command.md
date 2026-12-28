# Command · Команда

GoF pp. 278–281 · Head First pp. 235–236 · Shvets pp. 281–286

**Evidence.** The caller specifies an action now but another component queues, schedules, records or undoes it. A print spooler currently holds a view of a buffer that its producer immediately reuses.

**Collaboration.** The producer captures the request with its arguments. The invoker determines when to execute it and the receiver performs the effect. Capture owned data for submission-time semantics. A closure works in memory. Persisted work needs a versioned representation and a revalidation and replay policy. Enqueuing is distinct from completing. Retries can repeat an effect, even when the queue delivers each entry only once.

**Simplify when** the request always runs immediately at one call site. Use a direct call. [Strategy](strategy.md) varies how to solve a problem. [Memento](memento.md) can retain earlier local state for undo. A command does not automatically make a dispatched job reversible. Remove the queue only if timing, failure reporting and load control allow it.

**Refactor.** Capture the receiver’s call trace. Package one action but execute it inline first. Move it to the agreed queue boundary, mutate the source before draining and check exact order and contents. These examples use a single local drain. Durable delivery would require separate evidence.

```go
package spool

import (
	"slices"
	"testing"
)

type command func()

func printPage(buf []byte, send func(string)) command {
	page := string(buf)
	return func() { send(page) }
}

func TestDeferredPrint(t *testing.T) {
	buf := []byte("A")
	var printed []string
	send := func(page string) { printed = append(printed, page) }
	jobs := []command{printPage(buf, send)}
	buf[0] = 'B'
	jobs = append(jobs, printPage(buf, send))
	buf[0] = 'C'
	if len(printed) != 0 {
		t.Fatal(printed)
	}
	for _, job := range jobs {
		job()
	}
	if !slices.Equal(printed, []string{"A", "B"}) {
		t.Fatal(printed)
	}
}
```

```rust
struct PrintPage(String);
impl PrintPage {
    fn capture(buf: &str) -> Self {
        Self(buf.to_owned())
    }
    fn execute(self, printed: &mut Vec<String>) {
        printed.push(self.0);
    }
}

#[test]
fn deferred_print() {
    let mut buf = String::from("A");
    let mut printed = Vec::new();
    let mut jobs = vec![PrintPage::capture(&buf)];
    buf.replace_range(.., "B");
    jobs.push(PrintPage::capture(&buf));
    buf.clear();
    assert!(printed.is_empty());
    for job in jobs {
        job.execute(&mut printed);
    }
    assert_eq!(printed, ["A", "B"]);
}
```
