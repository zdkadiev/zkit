# Separate Domain from Presentation

Отделение предметной области от представления · [Fowler, ch. 12](../chapters.md#f12) · p. 385

A quantity widget calculates the discount on every edit. Extract the decision so another view can use exactly the same rule.

**Steps.** Capture the displayed result. Leave parsing and formatting in the view, extract a pure pricing rule and migrate one caller. Remove duplicated decisions after comparing outputs.

**Check and reconsider.** Test two versus three units and keep malformed-input handling in the adapter. Moving display rounding into the domain may alter totals.

**Compare** [Duplicate Observed Data](duplicate-observed-data.md), [Move Method](move-method.md), [Extract Method](extract-method.md).

## Go

```go
package example

import (
	"fmt"
	"strconv"
	"testing"
)

func before(text string) string {
	qty, err := strconv.Atoi(text)
	if err != nil || qty < 0 || qty > 999 {
		return "invalid quantity"
	}
	total := qty * 100
	if qty >= 3 {
		total = total * 9 / 10
	}
	return fmt.Sprintf("%d cents", total)
}
func priceCents(qty int) int {
	total := qty * 100
	if qty >= 3 {
		return total * 9 / 10
	}
	return total
}
func after(text string) string {
	qty, err := strconv.Atoi(text)
	if err != nil || qty < 0 || qty > 999 {
		return "invalid quantity"
	}
	return fmt.Sprintf("%d cents", priceCents(qty))
}
func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want string }{
		{"", "invalid quantity"}, {"-1", "invalid quantity"}, {"0", "0 cents"}, {"2", "200 cents"}, {"3", "270 cents"}, {"999", "89910 cents"}, {"1000", "invalid quantity"},
	} {
		if got := before(tc.input); got != tc.want {
			t.Errorf("before(%q) = %q, want %q", tc.input, got, tc.want)
		}
		if got := after(tc.input); got != tc.want {
			t.Errorf("after(%q) = %q, want %q", tc.input, got, tc.want)
		}
	}
}
```

## Rust

```rust
fn before(text: &str) -> String {
    let qty = match text.parse::<i32>() {
        Ok(n @ 0..=999) => n,
        _ => return "invalid quantity".into(),
    };
    let mut total = qty * 100;
    if qty >= 3 {
        total = total * 9 / 10;
    }
    format!("{total} cents")
}

fn price_cents(qty: i32) -> i32 {
    let total = qty * 100;
    if qty >= 3 {
        total * 9 / 10
    } else {
        total
    }
}

fn after(text: &str) -> String {
    let qty = match text.parse::<i32>() {
        Ok(n @ 0..=999) => n,
        _ => return "invalid quantity".into(),
    };
    format!("{} cents", price_cents(qty))
}

#[test]
fn behavior() {
    for (input, want) in [
        ("", "invalid quantity"),
        ("-1", "invalid quantity"),
        ("0", "0 cents"),
        ("2", "200 cents"),
        ("3", "270 cents"),
        ("999", "89910 cents"),
        ("1000", "invalid quantity"),
    ] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
