# Use cases, adapters and atomic changes

Hombergs, ch. 4 (pp. 26–38), ch. 5 (pp. 39–45) and ch. 6 (pp. 46–57).

Martin, ch. 3 (PDF pp. 39–42), ch. 6 (PDF pp. 71–76), ch. 19 (PDF pp. 213–218), ch. 20 (PDF pp. 219–225) and ch. 22 (PDF pp. 231–240).

## Find the owner of each decision

Ask what rule would still apply if a staff member did the work manually. A workshop cannot admit more people than it has places. That constraint belongs with the domain behavior. Requiring an invitation code on the self-service path can be specific to the application. Parsing a QR payload belongs to the input adapter. The use case coordinates these decisions and their effects.

Policy level reflects independence from particular inputs and outputs. A controller can be the first call and still depend on a higher-level policy. The circles in a Clean Architecture diagram do not prescribe a layer count. These responsibilities can fit in a few functions.

| Concern | Place it where the necessary facts are available |
|---|---|
| Can the message be decoded? | The incoming adapter handles content type, syntax, caller identity and transport permissions. It translates results and errors to the protocol. |
| Is the request meaningful for every caller? | Enforce requirements such as a positive count at the application boundary or in a validated value. A constructor can make missing fields obvious. Account for other ways to construct the value, including Go zero values. |
| May this actor perform this operation now? | Enforce business authorization and state-dependent rules on the shared path. A worker or CLI may bypass the HTTP handler. |
| What changes together? | The use case defines the required outcome and coordinates effects. The persistence adapter translates values, performs the storage work and reports meaningful outcomes. |

Dependence on current state is a useful clue for finding a business rule. A rule can also be independent of state, such as a fixed limit on seats per group. Avoid duplicating the rule at each entry point. Split controllers by operation when unrelated validation, dependencies or changes collide. A cohesive handler group is fine.

When choosing an implementation, separate the questions. Can the algorithm be decomposed into testable decisions? Does the direction of a call require an interchangeable collaborator? Can most steps consume immutable facts and return a proposed change, leaving mutation to a small, explicit owner? These techniques can be combined or used individually.

## Go example — a decision without infrastructure

An in-memory snapshot suffices to decide whether a session would accept a group. Keep the transition next to the state. If the operation instead combines several independent sources of information, a plain function over those inputs can be clearer than a rich entity.

```go
package workshop

import (
	"errors"
	"testing"
)

var (
	errInvalidCount = errors.New("seat count must be positive")
	errClosed       = errors.New("registration closed")
	errFull         = errors.New("insufficient seats")
)

type session struct {
	free   int
	closed bool
}

func (s session) reserve(count int) (session, error) {
	switch {
	case count <= 0:
		return s, errInvalidCount
	case s.closed:
		return s, errClosed
	case count > s.free:
		return s, errFull
	}
	s.free -= count
	return s, nil
}

func TestReserve(t *testing.T) {
	open := session{free: 2}
	closed := session{free: 2, closed: true}
	for _, tc := range []struct {
		before session
		count  int
		want   session
		err    error
	}{
		{open, -1, open, errInvalidCount},
		{open, 0, open, errInvalidCount},
		{closed, 1, closed, errClosed},
		{open, 3, open, errFull},
		{open, 1, session{free: 1}, nil},
		{open, 2, session{}, nil},
	} {
		got, err := tc.before.reserve(tc.count)
		if got != tc.want || err != tc.err {
			t.Errorf("reserve(%+v, %d) = (%+v, %v), want (%+v, %v)",
				tc.before, tc.count, got, err, tc.want, tc.err)
		}
	}
}
```

This tests the decision on one value. It cannot grant exclusive use of the last seat. Two callers can both read one free seat, both compute zero and both report success.

The same risk exists with an append-only history. Two callers can propose valid reservations against the same history and append both. Enforce an expected version on the stream or serialize admission. Re-evaluate the rule on conflict. Event sourcing can pay for history or replay needs, but it introduces ordering, replay and schema evolution costs. A current-state update can be sufficient.

## Put the guarantee at the write

If a seat decrement and attendee record must succeed together, define that as one operation. Two independently committed repository calls leave a gap if the second fails. The application owns the atomicity requirement. A single adapter method can implement the entire operation, or an orchestrator can supply one transaction to cooperating operations.

For example, lock the session row before reading the authoritative state, run the transition and write both effects in that transaction. Alternatively, use an atomic conditional update that checks capacity and open status, verify it affected the intended row, then record the attendee before commit. Ensure competing writers honor the same guard. A transaction around an ordinary read and an unconditional update may still lose a race. Check the actual isolation behavior. An interface cannot fix that race.

A database rollback cannot retract an external notification. If notification must survive a crash after commit, consider saving an intent atomically with the reservation and making delivery safe to repeat. If a separate notification is outside the requirement, omit that machinery.

A read-only list may need just a projection and a direct query. Keep applicable visibility and consistency rules on its path. A distinct read service earns its place only when it owns behavior or a meaningful contract.

Storage adapters can also vary independently of the ports. For example, an optimized availability query and a transactional booking operation may use different storage APIs. Separate implementations help when they have different mapping or performance needs. Keep a single adapter if both operations use the same schema and lifecycle without interfering.
