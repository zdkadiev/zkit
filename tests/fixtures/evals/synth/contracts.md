# Hardware boundaries, synthetic excerpt

| ID | Boundary | Direction | Protocol | Serves |
|---|---|---|---|---|
| X-1 | MIDI | consumed | UART at 31250 baud | FR-1 |
| X-2 | DAC | published | I2S stereo | NFR-1 |
| X-3 | Keys, knobs and LED | consumed | scanned inputs and indicator | FR-1 |
| X-4 | Flash | consumed | erase sectors and program records | FR-2 |
| X-5 | Power | consumed | USB 5 V | NFR-5 |

Confirm the chosen DAC timing and the erase duration on actual hardware.
