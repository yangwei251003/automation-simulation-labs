# AT89C51 P0 active-low LED chaser test firmware

This is a software-simulation test image for a classic 12-clock 8051 at 12 MHz. It is not a dump or verification of unknown original firmware, and it performs no hardware programming.

`led_chaser.c` drives P0 through `FE FD FB F7 EF DF BF 7F` twice, holding each value for approximately 200 ms, with `FF` (all LEDs off) before and after. Timer 0 supplies a 1 ms time base.

Run from PowerShell:

```powershell
& .\run_simulation.ps1
```

The script rebuilds `led_chaser.uvproj`, launches the Keil 8051 software simulator using the project initialization script, waits for its top-level `EXIT`, and writes `p0_trace.csv` and `results.json`. It starts µVision hidden and only terminates the process it started if the 30-second timeout expires.

The `states` counter is a machine-cycle count for this classic 12-clock 8051 target. At 12 MHz, one machine cycle is 1 microsecond, so `time_s = states / 1,000,000`.
