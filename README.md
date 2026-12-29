# G-code Pen Plotter

[![Status](https://img.shields.io/badge/status-WIP-orange)](TODO.md)
[![3D Printing](https://img.shields.io/badge/3D_printing-STL-green)](#)
[![Firmware](https://img.shields.io/badge/firmware-GPL--3.0--or--later-blue)](firmware/LICENSE)
[![Pipeline](https://img.shields.io/badge/pipeline-MIT-blue)](pipeline/LICENSE)
[![Hardware & docs](https://img.shields.io/badge/hardware%20%26%20docs-CC%20BY--SA%204.0-blue)](LICENSE.txt)

This plotter draws vector graphics in G-code format using a pen. It is compatible with pens from 8 to 11 mm in diameter, relies on inexpensive and widely available components, and uses a mostly 3D-printed frame with a few off-the-shelf mechanical parts. A set of test cases guides the user to verify the functionality of each hardware component before running GRBL.

The plotter's firmware is based on GRBL v1.1, which is a widely used open-source CNC controller firmware.
It comes with a GUI toolset to transform images provided by the user to drawings in different styles via AI (technical drawing, pencil drawing, oil painting etc.) to send them to the plotter for drawing.

![Assembly overview](./print/rendering/full.png)

> ⚠️ **Work in progress.** Hardware wiring, firmware configuration and the software pipeline are still changing. Known issues are tracked in **[TODO.md](TODO.md)**.

## One photo, four ways to draw it

The pipeline turns any image into pen-ready line art. All of these were generated from the same input photo (an AI-generated image, not a real person):

| Photo | ControlNet | Canny | Adaptive |
| :---: | :---: | :---: | :---: |
| <img src="./docs/examples/photo.png" width="200" alt="Input photo"> | <img src="./docs/examples/controlnet.png" width="200" alt="ControlNet line art"> | <img src="./docs/examples/canny.png" width="200" alt="Canny edges"> | <img src="./docs/examples/adaptive.png" width="200" alt="Adaptive threshold"> |


# Table of contents

- [Overview](#overview)
- [Features](#features)
- [Bill of Materials](#bill-of-materials)
- [Assembly](#assembly)
- [Loading paper](#loading-paper)
- [Electronics](#electronics) — see [electronics.md](electronics.md) for full details
- [Firmware](#firmware) — see [firmware/README.md](firmware/README.md) for full details
- [Testing & commissioning](#testing) — see [testing.md](testing.md) for the full procedure
- [Software for host computer](#software-for-host-computer) — see [pipeline/README.md](pipeline/README.md) for full details
- [Acknowledgements](#acknowledgements)
- [License](#license)

## Overview

This pen plotter is meant for hobbyists and makers who want a low-cost machine to draw vector artwork on paper. It uses two stepper-driven axes, a simple pen carriage with a lift mechanism via solenoid for automated pen up/down control. Most structural parts are 3D-printed and a number of standard mechanical parts (rods, bearings, springs, belt and pulleys) complete the build.

## Features

- Compatible with [pens from 8 to 11 mm diameter](#choosing-and-inserting-a-pen): fineliner, ballpoint, gel pen
- Mostly 3D-printed components for easy reproduction
- Designed for A4-sized paper by default (adjustable)
- Open-source firmware based on GRBL v1.1
- Test suite to verify hardware functionality before running GRBL
- GUI toolset for image-to-G-code conversion with AI-based drawing styles (technical, pencil, oil painting etc.)

## Bill of Materials

Below are the main 3D-printed parts and standard hardware used in the project. See the [full BOM](BOM.md) and the `print/` directory for the source STL/PNG files and visual references.

### 3D-printed parts (selected)

Refer to the `print/stl/` and `print/png/` folders for all printable parts and preview images.

- `frame_front.stl`, `frame_back.stl` — frame halves
- `housing_front.stl`, `housing_back.stl`, `housing_feet.stl` — optional housing
- `carriage_penholder_base.stl`, `carriage_penholder_connector_screw.stl` — carriage and pen holder
- `flat_steel_flange.stl`, `flat_steel_lever.stl` — parts that interface with the steel pen-raising strip
- `paper_bail_*.stl` — paper bail and rollers
- `paper_guide_front.stl`, `paper_guide_back.stl` — paper guide
- `shaft_end_flange.stl`, `shaft_connector_flange.stl` — shaft support parts
- `solenoid_slider.stl` — slider to make the pull solenoid a push solenoid (optional)
- `cable_management.stl` — optional cable management clips

### Standard hardware (selected)

- 10 mm square rods
- 15 x 2 mm flat steel
- 6 mm round rods
- 12 mm tube (1 mm wall) with a non-slip heat-shrink tube
- 2x 6mm linear ball bearings
- 2x NEMA 17 stepper motors
- 2GT timing belt (closed loop, 6 mm wide, 600 mm long), timing pulley and idler pulley (20 teeth)
- Assorted M2/M3/M4 screws and nuts (quantities in the BOM)
- Bearings: F624ZZ bearings used in the rollers
- Springs: compression and extension springs as needed for pen lift and paper drive
- Pull solenoid 12 V (example: TAU-0530)

For a complete part list including quantities and McMaster/AliExpress references, see the [BOM](BOM.md).

## Assembly

The pictures show how the parts fit together.

![View without housing](./print/rendering/inside.png)

### Cut the rods first

| Part | Quantity | Recommended length |
| ---- | -------- | ------------------ |
| 10 mm square rod, frame | 1 | 368 mm |
| 10 mm square rod, frame, on the side of the power jack | 1 | 328 mm |
| 10 mm square rod, paper bail | 1 | 260 mm |
| 6 mm round rod, carriage | 2 | 278 mm |
| 12 mm tube, 1 mm wall, paper drive | 1 | 255 mm |
| 15 x 2 mm flat steel, pen lift and paper support | 3 | 231 mm |

- Saw the flat steels a little longer and file them to length, within 0.5 mm. The other parts may be 1 mm off.
- Remove the burrs, also inside the tube.
- Try every piece in its pockets before you assemble anything. The carriage has to slide freely on the round rods.
- The flat steel of the pen lift sits only 4 mm deep. Check its length again when the belt is tight (step 4): clear distance
  between the frame plates minus 7 mm.

Minimum and maximum lengths are in the [BOM](BOM.md#rods-to-cut).

### Steps

The high-level assembly steps are:

1. Prepare the back frame: press in M3 nuts, install bearings, fit the timing-belt pulley and mount the optical endstop and solenoid. Fix the solenoid with two M3 x 4 screws: longer ones press into its coil.

2. Prepare the front frame: press in M3 nuts, install bearings, attach stepper motor and shaft coupler, and mount the drive pulley and endstop.

3. Join both frame halves: insert the paper guide rods, the shaft, the two flat steels that support the paper and the movable flat-steel strip used for pen lifting.

Fully assembled lever mechanism:
<img src="./print/rendering/lever_assembly.png">

Fully assembled drive shaft:
<img src="./print/rendering/drive_assembly.png">

4. Slide the carriage onto the guide rods. Remove the belt clamp from the underside of the carriage, put the closed belt around the drive and idler pulleys and into the open pocket of the carriage, then fit the clamp again. Tension the belt by pulling the frame halves apart on the square rods, about 238 mm clear distance, and tighten the screws of the frame.

Fully assembled carriage and timing belt mechanism:
<img src="./print/rendering/carriage_assembly.png">

5. Assemble and install the paper bail rollers and springs that hold and move the paper.

   - Hook each roller spring in between its two M3 x 16 screws, in the middle of the fork.
   - The lever spring hangs on two more M3 x 16 screws: one in `paper_bail_lever`, one in the **lowest** of the four holes in `frame_back`. Do not turn them in all the way: leave 6.5 mm between head and lever and 5 mm between head and frame, so that the spring does not rub on the frame.
   - The lever spring pulls the paper bail down. To open it, press down the levers at both ends and hold them while you load a sheet, then let go slowly. Keep your fingers away from the rollers and the springs.

Detail for each paper bail roller:
<img src="./print/rendering/paper_bail_roller_assembly.png">

Fully assembled paper bail:
<img src="./print/rendering/paper_bail_assembly.png">

6. Optionally assemble and attach the housing halves for a finished enclosure.

Important: some assembly steps (press-fitting nuts and bearings, re-threading printed holes) may require light machining or careful rework for reliable operation.

## How it works

The animations come from the 3D design. The names of the parts are the same as in the [bill of materials](BOM.md).

**Carriage (X axis).** A stepper motor turns a pulley and pulls the carriage along two round rods with a closed belt. The orange mark shows how the pulley turns. At each end a flag on the carriage enters an optical endstop before anything touches.

<img src="./docs/mechanisms/carriage.gif" alt="The carriage moves between both optical endstops" width="640">

**Pen lift.** Without power a small spring presses the pen onto the paper. The solenoid pulls the slider up, the lever turns the flat steel, and the flat steel lifts the pen holder at any position of the carriage. While drawing there is a gap of 0.5 mm between flat steel and pen holder, so the carriage runs freely. The solenoid closes the gap first and then lifts the tip by 4.4 mm.

<img src="./docs/mechanisms/pen_lift.gif" alt="The solenoid lifts the pen" width="640">

**Clamping the paper.** At rest the rollers clamp the sheet on the drive shaft: the lever spring pulls the paper bail down, and the roller springs press the rollers on the sheet through the forks.

To load a sheet, press down the levers at both ends of the paper bail. First only the forks give way: their springs keep the rollers on the sheet. When the forks reach their stop, after about half of the way, the rollers lift and the sheet is free.

<img src="./docs/mechanisms/clamping.gif" alt="Pressing both levers: first the forks give way, then the rollers lift off the sheet" width="640">

**Paper feed (Y axis).** The second motor turns the drive shaft, which moves the sheet under the pen: 42.4 mm per turn. The paper guides hold it at both sides.

<img src="./docs/mechanisms/paper_feed.gif" alt="The drive shaft moves the sheet under the pen" width="640">

### Drawing area

190 x 264 mm on an A4 sheet, see the picture in [Loading paper](#loading-paper).

| Side of the sheet | Margin | What limits it |
| ----------------- | ------ | -------------- |
| Left and right | 10 mm each | The endstops: home is 6.9 mm inside the edge of the sheet, 196 mm of travel are left |
| Top | 10 mm | The loading position: there the pen stands 9.9 mm below the edge |
| Bottom | 23 mm | The rollers have to hold the sheet until the last line |

The numbers are calculated from the design and not tested on the real plotter yet, see [calculation.md](docs/design/calculation.md).

## Choosing and inserting a pen

<img src="./docs/design/pen_size.svg" alt="Dimensions of a pen that fits" width="720">

- **Shaft:** 8 to 11 mm, with the same thickness from 27 to 35 mm above the tip. Wrap thinner pens with tape.
- **Tip:** at most 4 mm thick in the lowest 4 mm, at most 6 mm up to 6 mm above the paper. Otherwise the pen hits the rollers when it is lifted.
- **Weight:** up to about 20 g. A long pen shakes more.
- Deep-hole markers only fit if metal tip and cone together are not longer than 27 mm.

Insert the pen while the solenoid is off:

1. Load a sheet, see below, and move the carriage over it by hand.
2. Hold the pen holder so that the lower edge of its sleeve is 14 mm above the paper.
3. Push the pen in from above until the tip touches the paper.
4. Tighten the clamping screw by hand. It pushes the pen into the groove on the other side, so the pen stands upright.

For a drawing with several colours use pens with the same shaft: a pen that is 1 mm thicker draws about 0.6 mm further back. The limits are calculated, no pen has been tried with this sleeve yet, see [calculation.md](docs/design/calculation.md#4-pens).

## Loading paper

<img src="./docs/design/drawing_area.svg" alt="Loading direction and drawing area" width="800">

Sit in front of the plotter, on the side of the rollers, with the motors on your left. The sheet is loaded from your side and comes out there again. An arrow on both paper guides shows the direction, a line next to it shows how far the sheet goes in.

1. Leave about 25 cm free in front of the plotter and 20 cm behind it: the sheet moves through while drawing.
2. Home the X axis with `$H`, before the sheet is in: without power the pen is down and would draw a line. After a complete plot the carriage already stands there.
3. Press down the levers at both ends of the paper bail and hold them.
4. Lift the pen holder by hand and push an A4 sheet into both paper guides, the upper edge of the drawing first.
5. Push it until its edge lies at the lines on both guides. If both sides match, the sheet is straight.
6. Let go of the levers slowly. The rollers now hold the sheet.
7. Press the reset button of the Arduino or plug in USB again. The carriage and the sheet now stand at X = 0 and Y = 0. After a complete plot this is not needed.

The plotter draws on 190 x 264 mm, from top to bottom. The strip of 23 mm at the lower edge stays empty, the rollers need it. At the end the sheet comes back to the front: open the paper bail and take it out.

If the sheet moves towards you while Y grows, the motor turns the wrong way: see [TC8-G](testing.md#tc8-g--y-axis-movement-via-grbl). The numbers are calculated and not tested on the real plotter yet, see [calculation.md](docs/design/calculation.md#3-limits-along-the-sheet-y).

## Electronics

The electronics are intentionally simple: an Arduino Uno with a CNC Shield v3 and two A4988 stepper drivers.
A solenoid controlled via a MOSFET handles pen lift.

> [!IMPORTANT]
> **Safety: the firmware protects the solenoid.** Its coil overheats when it stays energized. The firmware therefore
>
> - reduces the current to 35 % after 0.5 seconds, enough to hold the pen up, and
> - switches the solenoid off after 8 seconds at the latest, also when the USB connection is lost, the computer hangs or the G-code is wrong.
>
> The host software also switches it off when a plot ends, fails or is cancelled. The limits only work with the firmware from this repository, not with a standard GRBL. They are not tested on the real plotter yet, see [issue 45](https://github.com/Smengerl/plotter/issues/45). Details: [electronics.md](electronics.md#current-and-time-limit-in-the-firmware).

For full details on wiring, pin mapping, microstepping, endstops and the solenoid circuit see **[electronics.md](electronics.md)**.

Assembly steps:

1. Route the stepper motor and endstop cables through the frame openings into the enclosure.
2. Secure cables with cable ties and cable management clips to avoid interference with moving parts.
3. Prepare the PCB holder by pressing in the M3 nuts. Screw the Arduino to it. Add the CNC Shield and the stepper drivers.
4. Solder the signal wires to the MOSFET module. Then push it from above into the slot of the PCB holder, screw terminals up and to the outside, and fix it with a cable tie in the two notches. The two small holes of the module are not used. Finally slide the PCB holder over the rods.

   ![Electronics without housing](./print/rendering/electronics.png)

5. Assemble all wires according to [electronics.md](electronics.md).
6. Attach the housing and fix it to the PCB holder and rods with M3 screws. Make sure the USB port and power jack are accessible. The frame rod on that side is the shorter one, it ends before the power jack. The longer one goes into the sleeve at the end of the back housing.

## Firmware

The plotter runs [GRBL](https://github.com/gnea/grbl) v1.1 on the Arduino Uno.
All firmware sources live in `firmware/`; GRBL is included as a Git submodule under `firmware/grbl/`.

For build instructions, flashing, GRBL parameter setup and G-code tooling see **[firmware/README.md](firmware/README.md)**.

Quick start:

```bash
git clone --recurse-submodules https://github.com/Smengerl/plotter.git
cd plotter/firmware
pio run -t upload   # build and flash
pio run -t settings # write the GRBL settings of the plotter, asks before
pio device monitor  # open serial console at 115200 baud
```

## Testing

**[testing.md](testing.md) is the single source for the whole test and
commissioning sequence** — from the standalone hardware checks, through
flashing GRBL, to a full end-to-end plot:

| Phase | What it covers |
| --- | --- |
| [Phase 0](testing.md#phase-0--prerequisites) | Assembly, wiring and software install (pointers) |
| [Phase 1](testing.md#phase-1--standalone-arduino-tests-no-grbl) | Standalone Arduino sketches TC1–TC4 (no GRBL) |
| [Phase 2](testing.md#phase-2--grbl-integration-tests) | GRBL integration tests TC5-G–TC9-G |
| [Phase 3](testing.md#phase-3--pipeline-software-tests) | Host-side Python pipeline tests TC-P1–TC-P3 |
| [Phase 4](testing.md#phase-4--full-system-end-to-end-plot) | Full system end-to-end plot TC-E1–TC-E3 |

## Software for host computer

A set of CLI tools to send G-code files to the plotter is included in pipeline.
The tool allows to configure individual processing pipelines by pure configuration without changing the code for images including adaptation of styles via prompt to a provided image, the necessary vectorization and sending the G-code.

A GUI frontend is provided for convenient usage of these mechanism including management of the raw images, applying various pipelines to them, previewing the adapted images and eventually sending the images to the plotter.

See **[pipeline/README.md](pipeline/README.md)** for the full procedure.

## Acknowledgements

The firmware is built on [GRBL](https://github.com/gnea/grbl) by Sungeun K. Jeon
(Gnea Research LLC), Simen Svale Skogsrud and Jens Geisler. Thanks to the
open-source community and the suppliers of affordable components. Third-party
notices are collected in [NOTICE](NOTICE).

## Development

Contributions are welcome.  
See `CONTRIBUTING.md` for details and follow the `CODE_OF_CONDUCT.md` when contributing.

All .stl, .png and assembly pictures are automatically exported via my Fusion add-in, see [here](https://github.com/smengerl/fusion-exporter)

## License

This project is **licensed per component** — the parts have different origins
and obligations:

| Part | License | Why |
| --- | --- | --- |
| Firmware — [`firmware/`](firmware/LICENSE) (except the submodule) | **GPL-3.0-or-later** | It is a derivative of [GRBL](https://github.com/gnea/grbl): it reuses GRBL headers, is compiled and linked into one binary with the GRBL sources, and [`firmware/src/grbl_main_shim.c`](firmware/src/grbl_main_shim.c) is copied from GRBL's `main.c`. GRBL is GPLv3, so the combined firmware must be too. |
| GRBL — [`firmware/grbl/`](firmware/grbl/COPYING) | **GPL-3.0** | Upstream `gnea/grbl`, included unchanged as a git submodule. |
| Host software — [`pipeline/`](pipeline/LICENSE) | **MIT** | Separate Python program that only talks to GRBL over the serial port (arm's-length, no shared code), so it is not bound by GRBL's license and is kept permissive. |
| Hardware design (`print/`, `BOM.md`) and documentation (`*.md`) | **CC BY-SA 4.0** — see [`LICENSE.txt`](LICENSE.txt) | Not software; ShareAlike keeps derivative hardware/docs open. |

Each area carries its own `LICENSE` file and, for `firmware/`, SPDX headers in
the source. Third-party attributions: [NOTICE](NOTICE).

## Authors

- Simon Gerlach <https://github.com/Smengerl>

---

If something in this README is missing or unclear, please open an issue in the repository so the instructions can be improved.
