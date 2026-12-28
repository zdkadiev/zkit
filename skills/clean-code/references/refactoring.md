# Three refactorings with stopping points

*Clean Code*, ch. 14 (pp. 193–250), ch. 15 (pp. 251–265), ch. 16 (pp. 267–284) and appendix B (pp. 349–407).

Pick the case closest to the problem. **Parser** separates syntax and meaning. **Signal window** simplifies a loop without changing tie handling. **Pickup day** separates a boundary fix from cleanup. The examples below are independent. The old implementations are temporary comparison tools. Keep durable contract tests when deleting them.

Before changing code, capture inputs and externally observable results, including errors and effects. Establish a green baseline, or record pre-existing failures. Run the focused checks after each step. If they fail, isolate or undo just that step. Compare both versions against explicit expectations so two implementations cannot silently agree on a bug. Run the wider suite at the integration point.

## 1. Evolve a parser without redesigning the language

Chapter 14 shows the finished argument parser before its rough draft (pp. 193–212). The useful move is pausing feature work, migrating one argument kind at a time and retiring redundant paths only after their callers have moved (pp. 212–237). A new kind then tests whether the design earned its cost. Error handling has its own evolution (pp. 237–250).

**Starting point.** A print queue accepts single option tokens. The old decoder repeats key recognition, delimiter handling and value slicing. A request to add paper sizes makes another round of manual offsets likely.

1. Pin the grammar before adding anything. A bare `pin` differs from `pin=`. A title can be empty or contain another equals sign. `copies` is unknown, while `copies=` is a bad count. Keep the error categories and the zero result on failure.
2. Extract only decimal conversion into `copies`. Run the table against the old entry point. Move the title branch to the first-delimiter split, then the count branch. Run the table after each move. A full split loses the title suffix if the caller reads only the second field.
3. Replace the remaining prefix checks with a single dispatch on the key and delimiter presence. The example keeps the pre-extraction baseline for comparison. Reject a registry of per-option classes for these three fixed forms. It would spread one small grammar over several files.
4. Stop with the new option **still unknown**. Adding paper sizes is a separate change with its own acceptance cases. If independently supplied option kinds become real, revisit dispatch.

```go
package spool

import (
	"errors"
	"strconv"
	"strings"
	"testing"
)

type option struct {
	key, text string
	count     uint8
}

var (
	errUnknown = errors.New("unknown option")
	errCount   = errors.New("invalid copies")
)

func original(token string) (option, error) {
	if token == "pin" {
		return option{key: "pin"}, nil
	}
	if strings.HasPrefix(token, "title=") {
		return option{key: "title", text: token[6:]}, nil
	}
	if strings.HasPrefix(token, "copies=") {
		n, err := strconv.ParseUint(token[7:], 10, 8)
		if err != nil || n == 0 {
			return option{}, errCount
		}
		return option{key: "copies", count: uint8(n)}, nil
	}
	return option{}, errUnknown
}

func parse(token string) (option, error) {
	key, value, assigned := strings.Cut(token, "=")
	switch {
	case key == "pin" && !assigned:
		return option{key: key}, nil
	case key == "title" && assigned:
		return option{key: key, text: value}, nil
	case key == "copies" && assigned:
		return copies(value)
	default:
		return option{}, errUnknown
	}
}

func copies(value string) (option, error) {
	n, err := strconv.ParseUint(value, 10, 8)
	if err != nil || n == 0 {
		return option{}, errCount
	}
	return option{key: "copies", count: uint8(n)}, nil
}

func TestOptionContract(t *testing.T) {
	for _, tc := range []struct {
		token string
		want  option
		err   error
	}{
		{"pin", option{key: "pin"}, nil},
		{"pin=", option{}, errUnknown},
		{"title=", option{key: "title"}, nil},
		{"title=a=b", option{key: "title", text: "a=b"}, nil},
		{"copies", option{}, errUnknown},
		{"copies=", option{}, errCount},
		{"copies=0", option{}, errCount},
		{"copies=01", option{key: "copies", count: 1}, nil},
		{"copies=255", option{key: "copies", count: 255}, nil},
		{"copies=256", option{}, errCount},
		{"copies=x", option{}, errCount},
		{"paper=A4", option{}, errUnknown},
	} {
		for _, decode := range []func(string) (option, error){original, parse} {
			got, err := decode(tc.token)
			if got != tc.want || !errors.Is(err, tc.err) {
				t.Errorf("%q: got (%+v, %v), want (%+v, %v)", tc.token, got, err, tc.want, tc.err)
			}
		}
	}
}
```

## 2. Make an algorithm explain its own boundaries

Chapter 15 starts with tests and an already useful implementation (pp. 251–256). It exposes the order of the computations, moves offset arithmetic to where its meaning is clear and reverses some extractions after reading the result (pp. 257–265). A line executed by a test can still contain the wrong comparison.

**Starting point.** A monitor returns the longest uninterrupted window of samples at or below 5. Ties go to the earliest window. A final run used to need its own comparison. A new helper to update four mutable indices would still leave two callers and an implicit order of updates.

1. Test the final run and a distinguishable tie. Record the start as well as the content, because two runs can contain identical samples. The contract is an optional half-open range, with `None` for no qualifying samples.
2. First name the cutoff. Then treat a high sample as a separator. Tracking a running offset through `split` would require manually adding one for every discarded separator. Instead, emit one final separator after the actual samples so a trailing run follows the same path.
3. The intermediate scan below works, but the synthetic event still needs explaining. Try updating the best range as each quiet sample arrives. This removes the need to flush a run at all. The only offset conversion is from an index to an exclusive end.
4. Keep the strict comparison so a later tie loses. Check named examples and enumerate short sequences drawn from below, at and above the cutoff. The simpler scan compares more often on long quiet runs. Measure before choosing on performance grounds.

```rust
use std::ops::Range;

const QUIET_LIMIT: u8 = 5;

fn original(samples: &[u8]) -> Option<Range<usize>> {
    let (mut best_start, mut best_len, mut len) = (0, 0, 0);
    for (i, &sample) in samples.iter().enumerate() {
        if sample <= QUIET_LIMIT {
            len += 1;
        } else {
            if len > best_len {
                best_start = i - len;
                best_len = len;
            }
            len = 0;
        }
    }
    if len > best_len {
        best_start = samples.len() - len;
        best_len = len;
    }
    (best_len > 0).then_some(best_start..best_start + best_len)
}

fn by_runs(samples: &[u8]) -> Option<Range<usize>> {
    let quiet = samples.iter().map(|&sample| sample <= QUIET_LIMIT);
    let mut best: Option<Range<usize>> = None;
    let mut start = 0;
    for (end, inside) in quiet.chain([false]).enumerate() {
        if inside {
            continue;
        }
        let run = start..end;
        if run.len() > best.as_ref().map_or(0, Range::len) {
            best = Some(run);
        }
        start = end + 1;
    }
    best
}

fn quiet_window(samples: &[u8]) -> Option<Range<usize>> {
    let mut best = 0..0;
    let mut start = 0;
    for (index, &sample) in samples.iter().enumerate() {
        let end = index + 1;
        if sample > QUIET_LIMIT {
            start = end;
        } else if end - start > best.len() {
            best = start..end;
        }
    }
    (!best.is_empty()).then_some(best)
}

#[test]
fn handles_absence_equal_lengths_and_the_last_run() {
    assert_eq!(quiet_window(&[]), None);
    assert_eq!(quiet_window(&[6, 9]), None);
    assert_eq!(quiet_window(&[5]), Some(0..1));
    assert_eq!(quiet_window(&[2, 1, 6, 2, 1]), Some(0..2));
    assert_eq!(quiet_window(&[1, 9, 5, 0]), Some(2..4));
}

#[test]
fn agrees_with_the_old_scan_on_short_sequences() {
    for len in 0..=7 {
        for mut n in 0..3usize.pow(len) {
            let samples: Vec<_> = (0..len)
                .map(|_| {
                    let value = [4, 5, 6][n % 3];
                    n /= 3;
                    value
                })
                .collect();
            let expected = original(&samples);
            assert_eq!(by_runs(&samples), expected, "{samples:?}");
            assert_eq!(quiet_window(&samples), expected, "{samples:?}");
        }
    }
}
```

This comparison covers 3,280 sequences. It supports the transformation for the sampled classes. The named assertions establish the promised tie and endpoint behavior independently. The code still makes a single pass without allocating a collection of runs. No speedup is assumed.

## 3. Separate a pickup cutoff change from a calendar refactor

Chapter 16 distinguishes existing tests, uncovered cases and proposed expectations (pp. 267–270). It then revisits representation, ownership and date arithmetic (pp. 270–284). Appendix B lets a reader compare the starting implementation (pp. 349–365), earlier and expanded tests (pp. 366–371 and 374–381), supporting types (pp. 372–373 and 382–393) and the final design (pp. 394–407). Coverage percentages can shift as the amount of code changes (p. 284). Compare the cases protected.

**Starting point.** A warehouse operates Monday through Friday in UTC, including public holidays. Its API returns midnight UTC on the pickup day. The legacy cutoff admits a request at exactly 17:00. A separately approved rule makes 17:00 the first instant of the next pickup period.

1. Reproduce the old rule at one tick before, exactly at and one tick after the cutoff. Record the weekend, an offset crossing the UTC date and a year rollover. A failing equality test is evidence for a policy change only once the intended boundary is settled.
2. Keep the old comparison. Separate the candidate date from the walk to the first open day. Verify the refactored version against the recorded behavior. Moving weekend normalization before adding the cutoff deferral would turn a late Saturday into Tuesday.
3. In a separate change, defer pickup for arrivals at or after the cutoff. Test both outcomes at equality and preserve surrounding cases. If approval covers only cleanup, stop at `preserved`. The three versions coexist here to expose the difference.
4. Reject a generic business calendar until there is a second schedule. Adding 24 hours happens to work in UTC, but a local civil calendar needs an agreed time zone, daylight-saving rules and explicit holiday policy. Do not silently reinterpret the input in the machine’s local zone.

```go
package pickup

import (
	"testing"
	"time"
)

func original(received time.Time) time.Time {
	year, month, day := received.UTC().Date()
	date := time.Date(year, month, day, 0, 0, 0, 0, time.UTC)
	if received.After(date.Add(17 * time.Hour)) {
		date = date.AddDate(0, 0, 1)
	}
	for date.Weekday() == time.Saturday || date.Weekday() == time.Sunday {
		date = date.AddDate(0, 0, 1)
	}
	return date
}

func preserved(received time.Time) time.Time {
	date := received.UTC().Truncate(24 * time.Hour)
	if received.After(date.Add(17 * time.Hour)) {
		date = date.AddDate(0, 0, 1)
	}
	return firstOpenDay(date)
}

func pickupDay(received time.Time) time.Time {
	date := received.UTC().Truncate(24 * time.Hour)
	if !received.Before(date.Add(17 * time.Hour)) {
		date = date.AddDate(0, 0, 1)
	}
	return firstOpenDay(date)
}

func firstOpenDay(date time.Time) time.Time {
	for date.Weekday() == time.Saturday || date.Weekday() == time.Sunday {
		date = date.AddDate(0, 0, 1)
	}
	return date
}

func TestPickupDays(t *testing.T) {
	for _, tc := range []struct {
		received, oldDay, newDay string
	}{
		{"2024-12-27T16:59:59.999999999Z", "2024-12-27", "2024-12-27"},
		{"2024-12-27T17:00:00Z", "2024-12-27", "2024-12-30"},
		{"2024-12-27T17:00:00.000000001Z", "2024-12-30", "2024-12-30"},
		{"2024-12-28T19:00:00Z", "2024-12-30", "2024-12-30"},
		{"2024-12-29T10:00:00Z", "2024-12-30", "2024-12-30"},
		{"2024-12-31T00:01:00+09:00", "2024-12-30", "2024-12-30"},
		{"2024-12-31T18:00:00Z", "2025-01-01", "2025-01-01"},
	} {
		received, err := time.Parse(time.RFC3339Nano, tc.received)
		if err != nil {
			t.Fatal(err)
		}
		check := func(name string, got time.Time, want string) {
			t.Helper()
			if got.Location() != time.UTC || got.Format(time.RFC3339Nano) != want+"T00:00:00Z" {
				t.Errorf("%s(%s) = %v, want %s midnight UTC", name, tc.received, got, want)
			}
		}
		check("original", original(received), tc.oldDay)
		check("preserved", preserved(received), tc.oldDay)
		check("pickupDay", pickupDay(received), tc.newDay)
	}
}
```

After the approved change, keep one production path and the table of intended outcomes. If the time of day is part of a public promise, check downstream clients and communicate the change separately. The cleanup itself supplies no permission to alter that promise.
