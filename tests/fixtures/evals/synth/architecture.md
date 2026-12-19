# Firmware parts, synthetic excerpt

| ID | Part | Responsibility | Owns |
|---|---|---|---|
| B-1 | Input | Scan and decode | E-3, M-3 |
| B-2 | Audio | Render ahead of DMA | E-2, M-1, M-2 |
| B-3 | Preset storage | Persist and validate | E-1 |

| ID | From → to | What passes | Protocol | Entity effects |
|---|---|---|---|---|
| I-1 | B-1 → B-2 | Timestamped notes | single-writer queue | B-2 updates E-2 |
| I-2 | B-2 → B-3 | Patch save | asynchronous request | B-3 writes E-1 |
