# Electronics Guide

> ⚠️ **Work in progress** — see [TODO.md](TODO.md) for known open issues
> (optical-endstop polarity / `$5`, solenoid holding-current tuning, and
> on-hardware verification).

This document covers the controller setup, wiring, pin mapping, and component details for the G-code Pen Plotter.
For firmware and GRBL configuration see [firmware/README.md](firmware/README.md).
For the hardware test procedure see [testing.md](testing.md).

## Table of contents

- [Machine configuration (canonical)](#machine-configuration-canonical)
- [Controller and shield](#controller-and-shield)
- [Stepper drivers](#stepper-drivers)
- [Power supply](#power-supply)
- [5 V / GND distribution board](#5-v--gnd-distribution-board)
- [Pin mapping](#pin-mapping-cnc-shield-v3---arduino-uno)
- [Microstepping jumpers](#microstepping-jumpers)
- [Wiring steps](#wiring-steps)
- [Hardware verification before flashing GRBL](#hardware-verification-before-flashing-grbl)
- [Endstops](#endstops)
- [Solenoid pen lift](#solenoid-pen-lift)

## Machine configuration (canonical)

**Single source of truth for the electrical build.** `firmware/src/config.h`,
the standalone test sketches (`firmware/test/`) and `testing.md` must all
match this table.

### Axes & endstops

| Axis | Function    | Endstops                      | Homes?           |
|------|-------------|-------------------------------|------------------|
| X    | Carriage    | 2 × optical: **X_MIN + X_MAX** | yes → toward MIN |
| Y    | Paper feed  | **none**                      | no               |
| Z    | (unused)    | none                          | no               |

- **X_MIN is wired to the X_LIMIT pin (D9), X_MAX to the free Y_LIMIT pin
  (D10).** GRBL 1.1 on the Uno has only one limit pin per axis, so it reports
  X_MAX as "Y limit" (`Pn:Y`). As a hard limit it stops the machine all the
  same.
- `$H` homes X toward X_MIN and does not look at X_MAX.
  The usable X length must be **measured once and stored in `$130`** — see
  [testing.md → TC5b-G "Teach the X-axis length"](testing.md#tc5b-g--teach-the-x-axis-length).
- **Y has no reference.** `Y = 0` is wherever the axis stands at power-up or
  after a reset of the Arduino. How to place the sheet for it:
  [Loading paper](README.md#loading-paper).
- Firmware: `HOMING_CYCLE_0 = (1 << X_AXIS)` (X only), `HOMING_FORCE_SET_ORIGIN`
  (X = 0 at the home position, positive positions).

### Solenoid polarity

- **De-energized = pen DOWN (drawing).** This is the safe resting state — no
  coil current, no heat.
- **Energized (`M3`) = pen UP.** Never leave it energized: keep travel moves
  short and make sure every plot ends on `M5`
  (see `pipeline/configs/grbl_a4_pen.toml`).
- The G-code profile (`grbl_a4_pen.toml`) pulls the pen up at full drive
  (`M3 S1000`) then holds it at `M3 S350` (~35 % PWM) to limit coil heat —
  **the hold value still needs tuning on the real machine**, see
  [Solenoid pen lift](#solenoid-pen-lift).

## Controller and shield

- **Arduino Uno** (ATmega328P) running GRBL v1.1
- **Arduino CNC Shield v3** stacked on top of the Uno

Only **2 of the 4 possible axes** on the CNC Shield are used:

- **X axis** -- carriage movement via timing belt, with X_MIN + X_MAX optical endstops
- **Y axis** -- paper feed (no endstop)

## Stepper drivers

- **A4988** (or DRV8825 as drop-in replacement) for X and Y axes
- Attach heat sinks before first use
- Set the current limit via the trimmer pot **before** connecting motors under load -- set to ~70 % of your motor's rated current per phase

## Power supply

- **12 V DC** for NEMA 17 motors and solenoid
- Use a supply rated for the **combined peak current** of both stepper motors and the solenoid. The solenoid alone takes 1.85 A
  (6.5 ohm, measured). With up to 1 A for each stepper (assumed) that is about **4 A**

### 12 V power supply

The 12 V supply connects to the **screw terminals on the CNC Shield** (labelled GND and V+), **not** to the Arduino's barrel jack.
From those terminals the voltage is passed through to the Arduino Uno's VIN pin via the shield's stacking header.
The Arduino's on-board voltage regulator converts VIN to the 5 V and 3.3 V rails used by the microcontroller and peripherals.
Use the 12 V supply to also power the MOSFET circuit power input as it will also drive the solenoid.

### USB and 12 V simultaneously

The Arduino Uno contains a power-path selector between the VIN from Stepper shield (and for its own barrel-jack) supply and the USB 5 V rail:

- **12 V via CNC Shield only** — the on-board regulator powers the Arduino; USB is not connected.
- **USB only (no 12 V via barrel jack/stepper shield)** — the Arduino runs from USB 5 V; the stepper drivers and solenoid are unpowered. Use this mode when flashing firmware without the motors connected.
- **Both 12 V and USB simultaneously** — this is the normal setup (UGS command sending from PC while the machine runs). The on-board Schottky diode prevents current from flowing back from the Arduino's 5 V rail into the host PC's USB port. No special precautions are needed.

## 5 V / GND distribution board

Several consumers need a regulated 5 V supply and a common GND:

| Consumer | Supply needed |
|----------|--------------|
| Optical endstops (× 2, both on X) | +5 V, GND |
| MOSFET gate circuit | GND (gate pull-down) |
| Button / switch strip (if fitted) | +5 V, GND |

The CNC Shield exposes only a limited number of 5 V and GND pins on its headers, which is not enough for all consumers at once.
The recommended solution is a small **stripboard / perfboard distribution board**.
> Keep the total current draw of 5 V consumers well below 500 mA — the Arduino's on-board regulator (when powered from 12 V via the shield) can supply roughly 300–400 mA at 5 V before thermal throttling. Optical endstops typically draw < 20 mA each, so two endstops + a MOSFET pull-down are well within budget.

## Pin mapping (CNC Shield v3 -> Arduino Uno)

| Function | CNC Shield label | Arduino pin | Notes |
|----------|-----------------|-------------|-------|
| X Step | X.STEP | D2 | |
| X Direction | X.DIR | D5 | |
| Y Step | Y.STEP | D3 | |
| Y Direction | Y.DIR | D6 | |
| Z Step (unused) | Z.STEP | D4 | |
| Z Direction (unused) | Z.DIR | D7 | |
| Stepper Enable | EN | D8 | active LOW |
| X endstop **X_MIN** | X- | D9 | GRBL `X_LIMIT` |
| X endstop **X_MAX** | Y- | D10 | GRBL `Y_LIMIT` (Y itself has no endstop), see [Endstops](#endstops) |
| Pen-lift solenoid | *(see below)* | **D11** | GRBL `SPINDLE_PWM` (needs `VARIABLE_SPINDLE`). Not on the "SpnEn" header — that is **D12**. Tap D11 at the **Z-endstop header** (hard-wired to D11 on the shield) or solder to the D11 pin. |
| *(Z_LIMIT — unused)* | SpnEn | D12 | relocated here by `VARIABLE_SPINDLE`; **connect to GND**, see [Endstops](#endstops) |
| Abort / Reset | -- | A0 | optional |
| Feed Hold | -- | A1 | optional |
| Cycle Start | -- | A2 | optional |

Verify pin assignments against `firmware/src/config.h` and the
[canonical table](#machine-configuration-canonical) above.

## Microstepping jumpers

**Leave all MS jumpers unpopulated** (MS1, MS2, MS3 all open) for **full-step operation**.
This matches `$100=5` and `$101=4.72` steps/mm (see
[firmware/README.md → Key GRBL settings](firmware/README.md#key-grbl-settings-first-run-checklist)).

| MS1 | MS2 | MS3 | Mode |
|-----|-----|-----|------|
| - | - | - | **Full step ← use this** |
| x | - | - | 1/2 |
| - | x | - | 1/4 |
| x | x | - | 1/8 |
| x | x | x | 1/16 |

## Wiring steps

1. Stack the CNC Shield v3 onto the Arduino Uno.
2. Leave all MS jumpers **unpopulated** (full-step operation, no jumpers needed).
3. Insert the A4988 stepper drivers for the X and Y slots; leave Z and A empty.
4. Attach heat sinks to the drivers.
5. Build and mount the 5 V / GND distribution board (see section above); connect it to the Arduino's 5 V and GND pins.
6. Route stepper motor and endstop cables through the frame openings into the enclosure.
7. Connect stepper motors to the X and Y terminals on the shield.
8. Connect the X optical endstops (3-pin: GND / 5 V / Signal): signal of **X_MIN** to the **X-** header (D9), signal of **X_MAX** to the **Y-** header (D10); take GND and 5 V from the distribution board. Connect **D12** ("SpnEn" header) to GND, see [Endstops](#endstops).
9. Connect the solenoid MOSFET gate circuit to **D11** (tap the Z-endstop header or solder the D11 pin — see [pin mapping](#pin-mapping-cnc-shield-v3---arduino-uno)); connect the gate pull-down GND to the distribution board (see solenoid section below).
10. Connect the 12 V supply to the **screw terminals on the CNC Shield** (not the Arduino barrel jack).
11. Secure all cables with cable ties and cable management clips to avoid interference with moving parts.
12. Screw the Arduino/Shield assembly onto the PCB holder, slide it onto the rods, and attach the housing.
13. Make sure the USB port and the CNC Shield power terminals remain accessible.

## Endstops

The design uses **two optical endstops, both on the X axis** — `X_MIN` at the
home end and `X_MAX` at the far end. **The Y axis (paper feed) has no
endstop.** See the [canonical table](#machine-configuration-canonical).

- X_MIN goes to the **X-** header (D9 = GRBL `X_LIMIT`), X_MAX to the **Y-**
  header (D10 = GRBL `Y_LIMIT`). In a status report `Pn:X` means X_MIN and
  `Pn:Y` means X_MAX. `$H` homes to X_MIN; the X_MAX position is
  taught into `$130` (see [testing.md → TC5b-G](testing.md#tc5b-g--teach-the-x-axis-length)).
- **Do not connect the two modules in parallel on one pin.** The one that is
  clear holds the line LOW while the other one wants to signal HIGH.
- The unused `Z_LIMIT` pin (D12) is pulled HIGH by GRBL. With `$5=1` (needed
  for the listed modules) that reads as **"triggered"**: connect D12 to GND.
  Otherwise GRBL starts in the alarm state when hard limits (`$21=1`) are on.
- With `$5=1` a module that is not connected also reads as triggered. A broken
  signal wire is noticed that way.
- Optical endstops need the +5 V supply pin; mechanical microswitches only need GND and Signal.
- Internal pull-ups are enabled by GRBL; no external resistors needed for the signal line.

The seller of the [listed module](BOM.md#electronics-high-level) states: signal
**LOW while the beam is clear, HIGH when it is blocked**. That fits `$5=1`
("pin HIGH = triggered").

> **TODO** ([TODO.md](TODO.md)): `$5=1` is taken from the seller's data and not
> measured. The test sketch `tc2_endstops` expects the same (HIGH = blocked).

## Solenoid pen lift

The solenoid is switched by the **GRBL spindle PWM output on D11** via an N-channel MOSFET.

**Which pin, and where to tap it.** GRBL's PWM/enable output is on **D11**
*only* when `VARIABLE_SPINDLE` is enabled in `firmware/src/config.h` (it is —
and it also moves the unused `Z_LIMIT` to D12). D11 is **not** the CNC Shield
"SpnEn" header (that pad is D12). Get D11 from:

- the **Z-endstop header** (`Z-` / `Z+`), which is hard-wired to D11 on the
  CNC Shield v3 — the same trick laser add-ons use; or
- a wire soldered directly to the Arduino D11 pin.

```
D11 --[100 Ohm]-- MOSFET gate
MOSFET drain     -- solenoid (-)
solenoid (+)     -- +12 V
Flyback diode    across solenoid coil (cathode -> +12 V)
MOSFET source    -- GND
gate --[10 kOhm]-- GND   (pull-down: MOSFET off at power-up)
```

- Use a logic-level N-channel MOSFET (e.g. IRLZ44N). A 2N7000 is too small for the solenoid (1.85 A).
- The flyback diode (e.g. 1N4007) is **mandatory** to protect the MOSFET from inductive kick.
- With the [listed MOSFET module](BOM.md#electronics-high-level) the MOSFETs and the parts at the gate are already on the board: D11 to
  `TRIG/PWM`, GND to `GND`, 12 V supply to `VIN+`/`VIN-`, solenoid to `OUT+`/`OUT-`. **No flyback diode is visible on the pictures of the
  module:** connect the 1N4007 at the solenoid terminals, ring (cathode) to `OUT+`. An optocoupler is not visible either.
- Test the solenoid switching with a bench supply and current-limited setup before connecting to the full system.
- If you use an opto-isolated MOSFET *module* rather than a bare MOSFET, note
  that GRBL's spindle PWM carrier is ~1 kHz — fine at `S1000` (steady on), but
  a slow module may not pass a partial duty cycle cleanly (relevant only for
  the holding-current idea below).

### Polarity (this build)

**De-energized = pen DOWN (drawing).** No coil current in the resting state,
so no heat. Energized (`M3`) = pen UP. The solenoid **must not stay energized
for long** — the coil overheats.

| G-code | Solenoid | Pen |
|--------|----------|-----|
| `M3 S1000` | energized (PWM ~100 %) | UP |
| `M5` | de-energized | DOWN (drawing) |

### Reduced holding current

A pull solenoid needs full current only to *move* the plunger; *holding* it
needs far less. `pipeline/configs/grbl_a4_pen.toml` exploits the PWM on D11:
each pen-up pulls in at `M3 S1000`, dwells 50 ms, then drops to `M3 S350`
(~35 % duty), and every file ends on `M5`. This keeps the coil at roughly a
third of full power during travel.

- Settings: nothing to change (`VARIABLE_SPINDLE` gives PWM, `$30=1000` maps
  `S1000` → 100 %).
- **Tune `S350` on the real machine** (`S_HOLD` in the toml, used in both
  `document_start` and `line_end`): the lowest value that still holds the pen
  fully up during a travel move. Raise it if the pen drifts down; lower it if
  the coil still gets more than warm after a long plot.
  Above `S350`, `SOLENOID_HOLD_PERCENT` in the firmware has to be raised as well.

### Current and time limit in the firmware

The coil must not overheat, even if the G-code is wrong or no `M5` arrives any
more, for example because the USB connection is lost with the pen up.
`firmware/src/solenoid_guard.c` therefore limits every pen-up phase by itself:

| Time after `M3` | Solenoid |
|-----------------|----------|
| 0 to 0.5 s | full current at `M3 S1000`, pulls the plunger in |
| 0.5 to 8 s | at most 35 % PWM, holds the pen up |
| after 8 s | off, the pen is down |

- **Why 35 %:** the seller of the TAU-0530 states that the coil gets 65 K warmer
  after about 12 s at 18 W, but only after 55 s at 7.2 W. The coil has 6.5 ohm
  (measured), so 22 W at full current and at most 8 W at 35 % PWM. One pen-up phase of 8 s puts about 70 J into the coil,
  a third of the 216 J (12 s at 18 W) that make it 65 K warmer. Calculated, the temperature is not measured.
- **Many short strokes heat the coil too:** the guard limits each pen-up phase, not the breaks between them. Each one costs about 11 J if
  it lasts 0.5 s at full current. Check the coil during the first plots with many short lines.
- **Why 8 s:** a move along the whole A4 sheet at 3000 mm/min takes about 6 s.
- The holding current is only enough if the plunger is pulled in **completely**.
- If a move with the pen up takes longer than 8 s (slower speed, feed hold), the
  pen comes down and the rest of the move draws a line.
- To change the values, set `SOLENOID_FULL_MS`, `SOLENOID_HOLD_PERCENT` or
  `SOLENOID_MAX_ON_SECONDS` in `platformio.ini`. More than 3 s with full current
  or 8 s in all is refused when the firmware is built.

## Hardware verification before flashing GRBL

Once the wiring above is complete, verify each subsystem independently with the
standalone test sketches in `firmware/test/` (X axis, endstops, Y axis, pen
lift) **before** flashing GRBL. They need no GRBL knowledge and print
PASS / FAIL on the serial monitor.

→ Procedure, expected values and failure diagnosis:
**[testing.md → Phase 1](testing.md#phase-1--standalone-arduino-tests-no-grbl)**.

Only proceed to flashing GRBL once all Phase 1 tests pass.
