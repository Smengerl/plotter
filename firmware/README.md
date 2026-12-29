# GRBL Firmware

> ⚠️ **Work in progress** — see [../TODO.md](../TODO.md) for known open issues
> (`$5` limit-pin polarity, GRBL banner text, on-hardware verification).

This document describes the GRBL setup for the G-code Pen Plotter.  
GRBL v1.1 runs on the Arduino Uno via the Arduino CNC Shield v3.  
All firmware sources live in the `firmware/` directory. GRBL itself is included as a Git submodule under `grbl/`.

This file is **firmware reference only** (layout, build, flash, GRBL
parameters). The hardware and firmware **test procedure** lives in
[../testing.md](../testing.md).

## Table of contents
- [Repository layout](#repository-layout)
- [Prerequisites](#prerequisites)
- [First-time setup](#first-time-setup)
- [Build and flash](#build-and-flash)
- [Serial monitor / GRBL console](#serial-monitor--grbl-console)
- [Key GRBL settings](#key-grbl-settings-first-run-checklist) — first-run checklist
- [GRBL settings & calibration](GRBL.md) — full `$` reference + tuning
- [Hardware & firmware tests](#hardware--firmware-tests) — pointer to `testing.md`


## Repository layout

```
firmware/
├── platformio.ini        ← PlatformIO project (build & flash config)
└── src/
    ├── config.h          ← Plotter compile-time overrides (see below)
    ├── main.cpp          ← Arduino-framework entry point (calls grbl_main)
    └── grbl_main_shim.c  ← Bridges GRBL's main() to grbl_main() to avoid linker conflict
└── grbl/                 ← Git submodule: gnea/grbl (do not edit)
```

### How `src/config.h` is applied

`platformio.ini` force-includes it into every translation unit
(`build_flags = ... -include src/config.h`). It `#include`s the stock
`grbl/grbl/config.h` unchanged and then overrides only the settings this
machine needs (`HOMING_CYCLE_0` = X only, `HOMING_FORCE_SET_ORIGIN` = zero
point at X_MIN; asserts `VARIABLE_SPINDLE`).

**Only compile-time options belong in `config.h`.** Machine parameters
(steps/mm, feed rates, travel, limit inversion, homing enable/direction)
are `$` settings stored in EEPROM — set them on the board, see
[Key GRBL settings](#key-grbl-settings-first-run-checklist).


## Prerequisites

| Tool | Purpose |
|------|---------|
| [PlatformIO CLI](https://platformio.org/install/cli) or [PlatformIO IDE (VS Code extension)](https://platformio.org/install/ide?install=vscode) | Build and flash |
| USB cable (USB-A ↔ USB-B) | Connect Arduino Uno to PC |

No additional toolchain setup is needed — PlatformIO downloads the AVR toolchain automatically on first build.


## First-time setup

```bash
# 1. Clone the repository with the GRBL submodule
git clone --recurse-submodules https://github.com/Smengerl/plotter.git
cd plotter

# If you already cloned without --recurse-submodules:
git submodule update --init --recursive
```


## Build and flash

**After a change of `src/config.h` (also after `git pull`) run `pio run -t clean` first.**
PlatformIO does not notice changes in this file and would flash the old firmware.

```bash
cd firmware

# Build only (no board required)
pio run

# Build AND flash (board must be connected via USB)
pio run -t upload

# Override the serial port if auto-detection fails:
pio run -t upload --upload-port /dev/tty.usbmodem*   # macOS
pio run -t upload --upload-port /dev/ttyUSB0          # Linux
pio run -t upload --upload-port COM3                   # Windows
```


## Serial monitor / GRBL console

```bash
cd firmware
pio device monitor   # 115200 baud, 8N1
```

After reset you should see the GRBL welcome banner:
```
Grbl 1.1h ['$' for help]
```

Type `$` to list all available commands, or `$$` to print current parameter values.


## Key GRBL settings (first-run checklist)

**Required after flashing a fresh chip.** The compiled-in power-up defaults
are GRBL's generic values (250 steps/mm etc.); the plotter values live only
in EEPROM. This list is the reference for all other documents. The values for
X, Y and `$27` are calculated in [calculation.md](../docs/design/calculation.md),
none of them is measured on the real plotter yet. Connect to the serial monitor and set:

```gcode
$100=5       ; X steps/mm
$101=4.72    ; Y steps/mm — calculated for the 13.5 mm shaft, calibrate it
$110=3000    ; X max rate (mm/min)
$111=3000    ; Y max rate (mm/min)
$120=200     ; X acceleration (mm/s²)
$121=200     ; Y acceleration (mm/s²)
$130=196     ; X max travel (mm) — calculated, teach it (see below)
$131=266     ; Y max travel (mm) — calculated, keeps the sheet in the rollers (Y has no endstop)
$5=1         ; limit pins: HIGH = triggered — not measured yet (see ../TODO.md)
$20=0        ; Soft limits OFF (enable to 1 only after $130 is taught)
$21=0        ; Hard limits OFF (enable to 1 after wiring is verified)
$22=1        ; Homing cycle ON
$23=3        ; X homes toward X_MIN, X and Y use positive positions
$24=50       ; Homing feed rate (mm/min)
$25=800      ; Homing seek rate (mm/min)
$27=3        ; Homing pull-off (mm) — frees the light barrier
$30=1000     ; Max spindle "RPM" → maps S1000 to full solenoid drive
$31=0        ; Min spindle "RPM"
```

`$H` homes the **X axis only** — Y has no endstop, Z is disabled. X_MAX is
connected to the free Y limit pin and is only a hard limit, so after homing you must
**measure the X length and store it in `$130`** — see
[testing.md → TC5b-G "Teach the X-axis length"](../testing.md#tc5b-g--teach-the-x-axis-length).

The full `$` reference, calibration procedures (steps/mm, direction,
acceleration, squaring) and per-setting notes are in
**[GRBL.md](GRBL.md)**. The electrical layout is in
[electronics.md → Machine configuration](../electronics.md#machine-configuration-canonical).

### Steps/mm calculation

```
steps/mm = (200 steps/rev × 1 full step) / (20 teeth × 2 mm/tooth) = 5
```

No MS jumpers are installed on the CNC Shield — the A4988 operates in full-step mode.  
Adjust `$100` / `$101` if you change the pulley tooth count or enable microstepping.

The paper feed has no pulley, the paper moves with the surface of the shaft
(13.5 mm with the heat-shrink tube):

```
steps/mm = 200 steps/rev / (π × 13.5 mm) = 4.72
```

### Pen lift G-code

The solenoid is controlled via the GRBL spindle output (see [electronics.md](../electronics.md) for wiring details).

Note: this repository's G-code profile (`pipeline/configs/grbl_a4_pen.toml`) is configured for an "inverted" solenoid mounting where the solenoid being ENERGIZED = pen UP (lift). That means:

- `M3 S1000` → energize solenoid → pen UP (repo default)
- `M5`        → de-energize solenoid → pen DOWN (spring return)

If your hardware is wired the other way (energized = pen DOWN), swap the M3/M5 commands in the G-code profile or rewire the solenoid/MOSFET accordingly.


## Hardware & firmware tests

The full test procedure — standalone hardware sketches and GRBL integration
tests — lives in **[../testing.md](../testing.md)**:

| Phase | Content | Precondition |
| --- | --- | --- |
| [Phase 1](../testing.md#phase-1--standalone-arduino-tests-no-grbl) | Standalone sketches TC1–TC4 (no GRBL) | Wiring complete |
| [Phase 2](../testing.md#phase-2--grbl-integration-tests) | GRBL integration tests TC5-G–TC9-G | Phase 1 passed, GRBL flashed |

Run Phase 1 first, then flash GRBL (see [Build and flash](#build-and-flash)),
then Phase 2.

The Phase 1 sketches live in `firmware/test/`; the PlatformIO env names match
the TC numbers:

```bash
cd firmware
pio run -e tc1_x_axis     -t upload   # TC1 — X-axis movement
pio run -e tc2_endstops   -t upload   # TC2 — endstops (X_MIN + X_MAX)
pio run -e tc3_y_axis     -t upload   # TC3 — Y-axis movement
pio run -e tc4_pen_lift   -t upload   # TC4 — pen lift (solenoid)
pio device monitor                    # 115200 baud
```

## See also

- Generating G-code from images (this project's pipeline) and third-party
  SVG→G-code / G-code sender tools: [../pipeline/README.md](../pipeline/README.md).

## License

The firmware in `src/` and `test/` is licensed **GPL-3.0-or-later**
([LICENSE](LICENSE)) — it is a derivative of and is compiled/linked together
with [GRBL](https://github.com/gnea/grbl) (GPLv3), so it inherits GRBL's
copyleft. `src/grbl_main_shim.c` is copied from GRBL's `main.c`. The
`grbl/` submodule is upstream GRBL, unchanged (`grbl/COPYING`). See the
[project-wide licensing table](../README.md#license).
