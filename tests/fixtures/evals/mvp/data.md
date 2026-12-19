# Data, synthetic excerpt

| ID | Entity | Writers | Volume | Storage class |
|---|---|---|---|---|
| E-1 | Goals and approvals | owner | A-3 | durable transactional records |
| E-2 | Action ledger and quota holds | authorised operator | A-3 | durable ordered records |
| E-3 | Notes and exports | worker | A-2 | versioned documents |
| E-4 | Credentials | owner | per organisation | restricted secrets |
| E-5 | Paused environment metadata | worker | A-1 | resumable snapshots |

Backups cover E-1 through E-3 for seven days. Verify removal of exports.
