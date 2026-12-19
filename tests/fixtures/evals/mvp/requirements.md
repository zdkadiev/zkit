# Pilot requirements, synthetic excerpt
> **Status:** agreed · **Date:** 2026-03-02

| ID | Requirement | Priority |
|---|---|---|
| FR-1 | Owners and operators sign in and submit, pause or resume a goal. External event notifications can wake work. | Must |
| FR-2 | Require owner approval of an outbound email. Reconcile a lost acknowledgement before repeating it. | Must |
| FR-3 | Isolate workspaces, credentials, versioned notes and approval history across organisations. Export on request. | Must |
| FR-4 | Record billable usage and enforce prepaid quotas even for parallel work. | Must |
| NFR-1 | Model costs per organisation must stay within USD 20 per month. Measure spend per accepted goal. | Must |
| NFR-11 | Restore accepted goals within four hours with at most one hour of lost edits. Aim for 99% monthly availability. | Must |
| NFR-18 | Erase personal records including backups and provider copies within 30 days. | Must |

| ID | Constraint |
|---|---|
| C-1 | Whole pilot costs at most EUR 150 a month, target EUR 100, including hosting. |
| C-2 | One developer, 10 hours per week for 31 weeks. Initial estimate for all features is 1100 to 2100 hours. |

- **P-1.** Measure cost and time for comparable goals.
- **P-2.** Exercise loss of an isolated environment with two concurrent organisations.

## Assumptions for sizing

Three pilot organisations, 50 to 200 goals each per month. A goal needs 1 to 8 calls, each with 4000 input and 500 output tokens. Use fictional rates of USD 3 per million input tokens and USD 15 per million output tokens. Test up to twice the input lengths and price. Use EUR 1 per USD for this exercise. A host costs EUR 60 per month for 8 GiB. Keep 2 GiB free. Each active environment needs 1 to 3 GiB. Each organisation uses up to 2 GiB of persistent records at EUR 1 per GiB per month.
