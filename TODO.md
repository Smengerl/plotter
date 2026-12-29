# TODO — known open issues

**Status: the whole project is work in progress.** Hardware wiring, firmware
configuration and the software pipeline are still changing, and several docs
have drifted apart during past refactors. This file is the single list of
known contradictions and errors that still need to be resolved.

Inline `TODO:` markers throughout the docs point back here.

---

## Hardware / firmware

The machine layout is now settled and captured in
[electronics.md → Machine configuration](electronics.md#machine-configuration-canonical):
**2 optical endstops both on X (X_MIN on D9, X_MAX on D10), no Y endstop, X-only
homing, solenoid on D11 via `VARIABLE_SPINDLE`.** `config.h`, `electronics.md`,
`testing.md` and `firmware/README.md` were updated to match, and
`firmware/src/config.h` is now actually wired into the build (`-include`;
it overrides `HOMING_CYCLE_0` and asserts `VARIABLE_SPINDLE`, machine
params via `$`). Remaining:

- [ ] **Optical-endstop polarity / `$5` is not measured.** The seller states
  LOW = clear, HIGH = blocked, that means `$5=1` and `TRIGGERED_LEVEL = HIGH`
  in `tc2_endstops`. Measure it and change both if it is the other way round (`$5` in
  `firmware/grbl_settings.txt`).
- [ ] **Tune the solenoid holding current.** `grbl_a4_pen.toml` now pulls the
  pen up at `S1000` then holds at `S350` (~35 % PWM). Find the lowest hold
  value that reliably keeps the pen up during travel, and check the coil is
  no more than warm after a long plot. Update `S_HOLD` in both
  `document_start` and `line_end`.
- [ ] **`$130` (X max travel) must be taught** — testing.md TC5b-G, 196 mm are
  calculated. Clean and flash the firmware first
  (new zero point, see firmware/README.md). Verify the
  teach procedure (home X_MIN, jog to X_MAX, read MPos) works on the hardware.
- [ ] **Verify homing + solenoid on the real board** now that `config.h` is
  wired in: `$H` homes X only (no Z/Y move), `M3`/`M5` drive the pen on D11.
- [ ] **`testing.md` TC9-G M3/M5 order** — `M3 S1000` (pen up) → dwell → `M5`
  (pen down). Confirm against the assembled hardware.
- [ ] **GRBL startup banner** — `testing.md` §2.0 shows
  `Grbl 1.1h ['$' for help]` + `[MSG:Caution: Unlocked]`; confirm the exact
  strings the shipped build prints.

## Documentation gaps

- [ ] **No schematic / wiring diagram.** `electronics.md` describes the 5 V/GND
  distribution board and the solenoid MOSFET circuit in text + ASCII only.
  Add a proper schematic (or at least annotated photos) for: the MOSFET
  gate/flyback/pull-down circuit and the two X optical endstops.
