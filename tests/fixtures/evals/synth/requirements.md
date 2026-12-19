# Device requirements, synthetic excerpt
> **Status:** agreed · **Date:** 2026-03-02

| ID | Requirement | Priority |
|---|---|---|
| FR-1 | Play up to 16 simultaneous voices from keys and MIDI, including fast note replacement. | Must |
| FR-2 | Edit and store presets. Power loss during save must preserve the previous valid preset. | Must |
| NFR-1 | Stereo audio at 48 kHz, 16 bits, no missed buffers. | Must |
| NFR-2 | Key to sound within 10 ms. | Must |
| NFR-3 | CPU load at most 80% with 16 voices. | Must |
| NFR-4 | RAM up to 192 KiB, flash up to 1024 KiB. | Must |
| NFR-5 | At most 500 mA at 5 V from USB. | Must |

| ID | Constraint |
|---|---|
| C-3 | Parts cost at most EUR 25. One developer, 8 hours weekly for 12 weeks. |

Use provisional estimates of 168 MHz, 48 stereo frames per transfer, 95 to 230 cycles per voice per sample plus 300 cycles of mixing per stereo frame. Reserve 64 KiB for reverb and 12 KiB for stacks. Assume 180 to 510 mA total, EUR 18 to 32 per device. Measure on the board. No codec or board has been confirmed.
