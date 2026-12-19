# Architecture, synthetic excerpt

| ID | Part | Responsibility | Owns |
|---|---|---|---|
| B-1 | Gateway | Sign the actor and organisation context | E-4 |
| B-2 | Coordinator | Authorise assignments and holds | E-1, E-2 |
| B-3 | Sandbox | Execute approved work and pause safely | E-3, E-5 |
| B-4 | Mail adapter | Send and query the prior reference | — |

| ID | From → to | What passes | Protocol | Entity effects |
|---|---|---|---|---|
| I-1 | B-1 → B-2 | Authenticated goal | signed request | B-2 writes E-1 |
| I-2 | B-2 → B-3 | Scoped assignment | retryable handoff | B-2 reserves E-2 before dispatch |
| I-3 | B-3 → B-4 | Approved send | idempotent request | B-3 reads E-3 |

One pilot host. Isolation technology and restart behaviour still need evidence.
