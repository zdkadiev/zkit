# Device budgets, synthetic excerpt
> **Status:** draft

| ID | Assumption | Unit | Expected |
|---|---|---|---|
| A-1 | Voices | count | 16 |
| A-2 | Frames per buffer | frames | 48 |
| A-3 | Storage per preset | bytes | 128 |

| ID | Limit | Requirement |
|---|---|---|
| L-1 | One 48-frame block every millisecond | NFR-1 |
| L-2 | Within 10 ms from key press to sound | NFR-2 |
| L-3 | 192 KiB total RAM | NFR-4 |
| L-4 | 80% CPU | NFR-3 |
| L-5 | EUR 25 bill of materials | C-3 |
