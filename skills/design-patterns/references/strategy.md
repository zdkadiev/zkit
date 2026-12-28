# Strategy · Стратегия

GoF pp. 364–367 · Head First pp. 57–61 · Shvets pp. 372–376

**Evidence.** Independent partner modules must supply their own pricing algorithms to a shared invoice workflow. They agree on the validated quantity and integer cents. A function lets a module supply a new rule without editing the workflow. If the team controls all prices and one formula covers them, prefer [configuration](choosing-creation.md).

**Collaboration.** Select the policy at the boundary. The invoice operation owns validation and rendering. The strategy computes cents and cannot emit the invoice. One function or closure expresses this contract. A new provider adds a policy and its selection, leaving validation unchanged. The selector still needs an explicit unknown-provider outcome. A wide policy interface that takes all mutable invoice state risks bypassing common rules.

**Simplify when** variants collapse to data. Inline one remaining algorithm after checking rounding at the former boundaries. [State](state.md) changes behavior with prior events. [Template Method](template-method.md) controls a sequence with varying steps. See the [provider comparison](choosing-creation.md) if several steps change together.

**Refactor.** Record exact old invoices at quantities 0, 3 and 4 and the negative-quantity failure. Extract the tiered calculation without changing arithmetic, pass it to the common path and compare results. Replace the other branch. The examples widen the bounded input before arithmetic and add a third policy with a minimum charge.

```go
package invoice

import (
	"errors"
	"fmt"
	"testing"
)

type price func(int64) int64

var errInvalid = errors.New("negative quantity")

func invoice(qty int32, calculate price) (string, error) {
	if qty < 0 {
		return "", errInvalid
	}
	return fmt.Sprintf("%d cents", calculate(int64(qty))), nil
}

func TestInvoice(t *testing.T) {
	unit := func(q int64) int64 { return q * 10 }
	tiered := func(q int64) int64 { return min(q, 3)*10 + max(q-3, 0)*6 }
	minimum := func(q int64) int64 { return max(50, unit(q)) }
	for _, tc := range []struct {
		qty    int32
		policy price
		want   string
	}{
		{4, unit, "40 cents"},
		{0, tiered, "0 cents"},
		{3, tiered, "30 cents"},
		{4, tiered, "36 cents"},
		{1, minimum, "50 cents"},
	} {
		if got, err := invoice(tc.qty, tc.policy); err != nil || got != tc.want {
			t.Fatal(tc.qty, got, err)
		}
	}
	got, err := invoice(-1, func(int64) int64 { panic("priced invalid input") })
	if err != errInvalid || got != "" {
		t.Fatal(got, err)
	}
}
```

```rust
fn invoice(qty: i32, price: impl FnOnce(u64) -> u64) -> Result<String, &'static str> {
    let q = u64::try_from(qty).map_err(|_| "negative quantity")?;
    Ok(format!("{} cents", price(q)))
}

#[test]
fn invoices() {
    let unit = |q: u64| q * 10;
    let tiered = |q: u64| q.min(3) * 10 + q.saturating_sub(3) * 6;
    let minimum = |q| unit(q).max(50);
    assert_eq!(invoice(4, unit).unwrap(), "40 cents");
    assert_eq!(invoice(0, tiered).unwrap(), "0 cents");
    assert_eq!(invoice(3, tiered).unwrap(), "30 cents");
    assert_eq!(invoice(4, tiered).unwrap(), "36 cents");
    assert_eq!(invoice(1, minimum).unwrap(), "50 cents");
    assert_eq!(
        invoice(-1, |_| panic!("priced invalid input")),
        Err("negative quantity")
    );
}
```
