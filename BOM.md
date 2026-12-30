# Bill of Materials (BOM)

This file provides a Bill of Materials for the G-code Pen Plotter project. Quantities and approximate references are included. Use this as a shopping checklist or to create a parts order.

> Note: Supplier part numbers are examples where available. Replace links and part numbers with preferred suppliers.


> Note: Quantities below are the recommended default for an A4-capable plotter with 2 paper rollers. Adjust quantities and rod lengths for other paper sizes and more/less rollers.

## 3D-printed parts

All `.stl` files are in the `print/stl/` folder. Preview images are available in `print/png/` and assembly images in `print/rendering/`.


### 3D-Printed Parts

Material and colour are as in the pictures. Other colours work as well.

| Quantity | Part | Material | Notes |
| ------- | ---- | -------- | ----- |
| 1 | `./print/stl/carriage_penholder_base.stl`</BR><img src="./print/png/carriage_penholder_base.png"/> | PETG, red | Recutting the thread after printing recommended |
| 1 | `./print/stl/carriage_penholder_connector_screw.stl`</BR><img src="./print/png/carriage_penholder_connector_screw.png"/> | PETG, red | |
| 1 | `./print/stl/carriage.stl`</BR><img src="./print/png/carriage.png"/> | PETG, red | The file contains two pieces: the carriage and the belt clamp |
| 2 | `./print/stl/flat_steel_flange.stl`</BR><img src="./print/png/flat_steel_flange.png"/> | PETG, red |  |
| 1 | `./print/stl/flat_steel_lever.stl`</BR><img src="./print/png/flat_steel_lever.png"/> | PETG, red |  |
| 1 | `./print/stl/frame_back.stl`</BR><img src="./print/png/frame_back.png"/> | PETG, white |  |
| 1 | `./print/stl/frame_front.stl`</BR><img src="./print/png/frame_front.png"/> | PETG, white |  |
| optional | `./print/stl/housing_back.stl`</BR><img src="./print/png/housing_back.png"/> | PETG, white | In case a housing is required. |
| optional | `./print/stl/housing_front.stl`</BR><img src="./print/png/housing_front.png"/> | PETG, white | In case a housing is required |
| optional: 4 | `./print/stl/housing_feet.stl`</BR><img src="./print/png/housing_feet.png"/> | TPU, black | Only required if housing is required and no standard rubber dampers are used instead, e.g. [AliExpress](https://de.aliexpress.com/item/1005008240903321.html) |
| 1 | `./print/stl/paper_guide_back.stl`</BR><img src="./print/png/paper_guide_back.png"/> | PETG, red |  |
| 1 | `./print/stl/paper_guide_front.stl`</BR><img src="./print/png/paper_guide_front.png"/> | PETG, red |  |
| 1 | `./print/stl/paper_bail_lever.stl`</BR><img src="./print/png/paper_bail_lever.png"/> | PETG, red |  |
| 1 | `./print/stl/paper_bail_pusher_front.stl`</BR><img src="./print/png/paper_bail_pusher_front.png"/> | PETG, red |  |
| 1 | `./print/stl/paper_bail_pusher_back.stl`</BR><img src="./print/png/paper_bail_pusher_back.png"/> | PETG, red |  |
| 2 | `./print/stl/paper_bail_roll.stl`</BR><img src="./print/png/paper_bail_roll.png"/> | PETG, red |  |
| 2 | `./print/stl/paper_bail_roll_fork.stl`</BR><img src="./print/png/paper_bail_roll_fork.png"/> | PETG, red |  |
| 2 | `./print/stl/paper_bail_roll_holder.stl`</BR><img src="./print/png/paper_bail_roll_holder.png"/> | PETG, red |  |
| optional | `./print/stl/shaft_connector_flange.stl`</BR><img src="./print/png/shaft_connector_flange.png"> | PETG, red | Only required if standard couplers are not used. |
| 1 | `./print/stl/shaft_end_flange.stl`</BR><img src="./print/png/shaft_end_flange.png"> | PETG, red |  |
| 1 | `./print/stl/solenoid_slider.stl`</BR><img src="./print/png/solenoid_slider.png"> | PETG, red | If a pull solenoid is used. |
| optional | `./print/stl/pcb_holder.stl`</BR><img src="./print/png/pcb_holder.png"/> | PETG, red | Holds the Arduino and the MOSFET module. |
| optional | `./print/stl/cable_management.stl`</BR><img src="./print/png/cable_management.png"> | PETG, red | Print as needed |

### Print time and material

**Slicer settings:** Bambu Studio, printer Bambu Lab H2D 0.4 mm nozzle, process *0.20mm Standard @BBL H2D* (2 walls, 5 top / 3 bottom layers), textured PEI plate, one part per plate. PETG (housing feet: TPU), 15 % grid infill, supports (tree, auto) only for `housing_back` and `carriage`.

The STL files are already turned into print orientation: load them as they are (the picture shows each part on the bed). Times and weights are slicer estimates, not measured prints.

**Required**

| Part | On the print bed | Qty | Orientation | Time each | Weight each |
| ---- | ---------------- | --- | ----------- | --------- | ----------- |
| `carriage_penholder_base.stl` | <img src="print/png/carriage_penholder_base.png" width="200"/> | 1 | as loaded | 21 min | 4.0 g |
| `carriage_penholder_connector_screw.stl` | <img src="print/png/carriage_penholder_connector_screw.png" width="200"/> | 1 | as loaded | 20 min | 1.2 g |
| `carriage.stl` | <img src="print/png/carriage.png" width="200"/> | 1 | as loaded, enable supports | 54 min | 12 g |
| `flat_steel_flange.stl` | <img src="print/png/flat_steel_flange.png" width="200"/> | 2 | as loaded | 12 min | 0.6 g |
| `flat_steel_lever.stl` | <img src="print/png/flat_steel_lever.png" width="200"/> | 1 | as loaded | 15 min | 1.0 g |
| `frame_back.stl` | <img src="print/png/frame_back.png" width="200"/> | 1 | as loaded | 1 h 05 min | 26 g |
| `frame_front.stl` | <img src="print/png/frame_front.png" width="200"/> | 1 | as loaded | 2 h 10 min | 46 g |
| `paper_guide_back.stl` | <img src="print/png/paper_guide_back.png" width="200"/> | 1 | as loaded | 49 min | 10 g |
| `paper_guide_front.stl` | <img src="print/png/paper_guide_front.png" width="200"/> | 1 | as loaded | 50 min | 10 g |
| `paper_bail_lever.stl` | <img src="print/png/paper_bail_lever.png" width="200"/> | 1 | as loaded | 20 min | 3.0 g |
| `paper_bail_pusher_front.stl` | <img src="print/png/paper_bail_pusher_front.png" width="200"/> | 1 | as loaded | 18 min | 2.0 g |
| `paper_bail_pusher_back.stl` | <img src="print/png/paper_bail_pusher_back.png" width="200"/> | 1 | as loaded | 18 min | 2.0 g |
| `paper_bail_roll.stl` | <img src="print/png/paper_bail_roll.png" width="200"/> | 2 | as loaded | 17 min | 1.4 g |
| `paper_bail_roll_fork.stl` | <img src="print/png/paper_bail_roll_fork.png" width="200"/> | 2 | as loaded | 14 min | 2.0 g |
| `paper_bail_roll_holder.stl` | <img src="print/png/paper_bail_roll_holder.png" width="200"/> | 2 | as loaded | 29 min | 4.3 g |
| `shaft_end_flange.stl` | <img src="print/png/shaft_end_flange.png" width="200"/> | 1 | as loaded | 12 min | 0.8 g |
| `solenoid_slider.stl` | <img src="print/png/solenoid_slider.png" width="200"/> | 1 | as loaded | 15 min | 1.8 g |
| **Total** | | | | **10 h 30 min** | **137 g** |

**Tip:** print the small parts on one plate. Two `flat_steel_flange`, two `paper_bail_roll`, `flat_steel_lever`, `shaft_end_flange`, `solenoid_slider` and `carriage_penholder_connector_screw` take 39 min together instead of about 2 h one by one.

**Optional**

| Part | On the print bed | Qty | Orientation | Time each | Weight each |
| ---- | ---------------- | --- | ----------- | --------- | ----------- |
| `housing_front.stl` | <img src="print/png/housing_front.png" width="200"/> | 1 | as loaded | 2 h 27 min | 54 g |
| `housing_back.stl` | <img src="print/png/housing_back.png" width="200"/> | 1 | as loaded, enable supports | 2 h 21 min | 51 g |
| `housing_feet.stl` | <img src="print/png/housing_feet.png" width="200"/> | 4 | as loaded | 13 min | 2.4 g |
| `shaft_connector_flange.stl` | <img src="print/png/shaft_connector_flange.png" width="200"/> | 1 | as loaded | 19 min | 1.7 g |
| `pcb_holder.stl` | <img src="print/png/pcb_holder.png" width="200"/> | 1 | as loaded | 55 min | 11 g |
| `cable_management.stl` | <img src="print/png/cable_management.png" width="200"/> | 1 | as loaded | 17 min | 1.4 g |

## Mechanical hardware

### Rods to cut

What limits the lengths is in the [calculation](docs/design/calculation.md#7-lengths-to-cut). Cut to the recommended length.

| Quantity | Part | Min | Recommended | Max | Notes |
| ------- | ---- | --- | ----------- | --- | ----- |
| 1 | 10 mm square rod aluminium/steel | 366 mm | **368 mm** | 374 mm | Frame rod, held in both housings. The pockets in the printed parts are 10.3 mm wide |
| 1 | 10 mm square rod aluminium/steel | 306 mm | **328 mm** | 334 mm | Frame rod on the side of the Arduino power jack. It ends in `pcb_holder`, 6 mm before the Arduino board |
| 1 | 10 mm square rod aluminium/steel | 250 mm | **260 mm** | 264 mm | Paper bail. A longer one hits `pcb_holder` |
| 2 | 6 mm round rod aluminium/steel | 259 mm | **278 mm** | 284 mm | Guides of the carriage |
| 1 | 12 mm tube aluminium/steel, 1 mm wall (10 mm inside) | 250 mm | **255 mm** | 256 mm | Paper drive. A solid shaft does not fit the printed flanges |
| 1 | Flat steel 15 x 2 mm | 230.5 mm | **231 mm** | 232 mm | Pen lift |
| 2 | Flat steel 15 x 2 mm | 229 mm | **231 mm** | 235 mm | Paper support |

### Bought parts

| Quantity | Part | Notes |
| ------- | ---- | ----- |
| 1 | Pull Solenoid 12V TAU-0530 | 10 mm stroke (8 mm measured), body 30 x 15 x 13 mm, 2 x M3 thread, plunger 6 mm (seller's drawing). The pen lift uses the last 6 mm of the stroke, where the solenoid is strong. For the force see [below](#solenoid-force). [AliExpress](https://de.aliexpress.com/item/32748229525.html). Alternative with the same body and stroke: [JF-0530B](https://www.otronic.nl/en/solenoid-12v-push-and-pull-300ma-jf-0530b), check the mounting holes, they are M2.5 or M3 depending on the seller |
| 2 | Stepper Motor NEMA 17 | Square body recommended, e.g. McMaster Carr Part No: 6627T64 |
| 1 | Non-slip heat-shrink tube 18 mm, black, 210 mm long | Grip for the paper on the drive shaft. Shrinks to 11 mm or less, so it sits tight on 12 mm. 13.5 mm outside after shrinking (measured). With another tube measure it before you print the frame plates, see [calculation](docs/design/calculation.md#shaft-and-flat-steels). Cut it longer, shrink it (60 to 105 °C), then trim it to 210 mm: it must not run into the frames. [AliExpress](https://de.aliexpress.com/item/1005008548313778.html), choose 18 mm. Alternative: [Quadrios 23CA218](https://www.rapidonline.com/quadrios-23ca218-heatshrink-1m-black-18mm-non-slip-2-1-shrinkage-06-3447), 18 mm, 2:1, non-slip |
| 2 | Linear ball Bearing (6mm ID, 12mm OD, 19mm length) | example McMaster Carr Part No: 3766n13 |
| optional: 1 | 5mm/12mm shaft diameter couplings | Alternatively use printed version |
| 7 | F624ZZ flanged bearings (4mm ID, 13mm OD) | example McMaster Carr Part No: 57155K563 |
| 1 | Compression spring, 0.8 to 1.2 N at 10.5 mm length, 7 to 7.5 mm outer diameter | Presses the pen on the paper. It has to be weak: from about 2 N the solenoid may be too weak. Example: wire 0.4 mm, 8 active coils, 21 mm long, see the [calculation](docs/design/calculation.md#6-spring-at-the-pen-holder). The force of the part used before (McMaster-Carr 94125K203) is not known |
| 1 | Extension spring 0.79 x 6.1 x 38.1 mm (wire, outside, free length inside the loops) | Paper bail lever, **lowest hole** in `frame_back`. Rate 0.74 N/mm, initial tension 2.2 N, up to 67 mm long and 23.6 N, loops 4.5 mm wide inside. Hooked in it is 47.5 mm long, 61 mm with the paper bail open. [Sodemann](https://www.sodemann-federn.de/produkte/zugfedern) E02400311500M, sells to private customers. Alternatives: Sodemann 31480, [Gutekunst Z-075FI](https://www.federnshop.com/de/produkte/zugfedern/z-075fi.html) (companies only) |
| 2 | Extension spring 0.61 x 4.57 x 19.05 mm (wire, outside, free length inside the loops) | Paper bail rollers. Rate 1.01 N/mm, initial tension 1.15 N, up to 30.5 mm long and 12.8 N, loops 3.35 mm wide inside. Hooked in it is 25.7 mm long. Not thicker than 6 mm. [Sodemann](https://www.sodemann-federn.de/produkte/zugfedern) E01800240750S, stainless. Alternatives: Sodemann E01800220750M (softer), [Gutekunst Z-060E-01I](https://www.federnshop.com/de/produkte/zugfedern/z-060e-01i.html) (companies only) |
| optional: 4 | Rubber foam dampers | Optional; can also be 3D-printed. [AliExpress](https://de.aliexpress.com/item/1005008240903321.html) |
| 1 | 2GT timing belt pulley, 20 teeth, 5 mm bore, for 6 mm belt | Example for the dimensions: McMaster Carr Part No: 3684N12. That part has the HTD tooth shape: buy pulley, idler and belt with the same one (2GT) |
| 1 | 2GT timing belt, closed loop, 600 mm (300 teeth), 2 mm pitch, 6 mm wide | Standard length, fits an axis distance of 280 mm. Tension it by pulling the frame halves apart on the rods. Example: [3D Printing USA](https://3dprintingusa.com/products/gt2-6mm-timing-belt-loop-600mm). An open belt of at least 610 mm works as well, if both ends are held in the clamp of the carriage |
| 1 | 2GT timing belt idler pulley, 20 teeth, for 6 mm belt | Example for the dimensions: McMaster Carr Part No: 3693N11 (HTD as well) |
| 1 | Pen, shaft 8 to 11 mm in diameter | Fineliner, ballpoint or gel pen, up to about 20 g. [Which pens fit](README.md#choosing-and-inserting-a-pen). The model shows a simple pen with 10 mm |

How the extension springs were chosen, and what to change if the paper slips: [calculation](docs/design/calculation.md#8-springs-of-the-paper-bail).


### Solenoid force

Read from the curves of the [seller](https://de.aliexpress.com/item/32748229525.html) of the TAU-0530, not measured. 0 mm is fully pulled in, 100 gf are about 1 N.

| Way still to go | 18 W (10 % duty) | 7.2 W (25 %) | 3.6 W (50 %) |
| --------------- | ---------------- | ------------ | ------------ |
| 0 mm | 600 gf | 530 gf | 480 gf |
| 1 mm | 300 gf | 190 gf | - |
| 2 mm | 235 gf | 130 gf | 70 gf |
| 4 mm | 152 gf | 62 gf | 28 gf |
| 6 mm | 93 gf | 28 gf | - |
| 8 mm | 47 gf | - | - |

- Measured on the solenoid of this build: **6.5 ohm**, so 1.85 A and 22 W at 12 V. The column for 18 W applies, also with a warm coil. The seller states both 25 ohm and about 18 W: if yours has 25 ohm (5.8 W), it is too weak.
- Fully pulled out there is **hardly any force**. That is why the pen lift only uses the last 6 mm, see the [calculation](docs/design/calculation.md#5-pen-lift).
- Measured from the body to the middle of the hole in the plunger: 17 mm at rest, **9 mm fully pulled in**. `solenoid_slider` is made for that. Check yours before you print the slider.
- Same size, other makers: [Transmotec F0530L](https://transmotec.com/product/F0530L-12V/) has 205 gf at 4 mm and 72 gf at 8 mm with 17 W, but a body of 10 x 15 x 30 mm.

### Fasteners and small hardware


| Quantity | Part | Notes |
| ------- | ---- | ----- |
| 1 | M2 x 12 hex socket screw (DIN EN ISO 4762) | For solenoid pin |
| 1 | M2 x 0.4 hex nut (DIN 439-2) | For solenoid pin |
| 6 | M3 x 4 hex socket screws (DIN EN ISO 4762) | Optical endstops (4), solenoid (2). **Do not use longer ones for the solenoid:** they press into its coil |
| 39 | M3 x 6 hex socket screws (DIN EN ISO 4762) | General assembly, including carriage stepper |
| optional: 8 | M3 x 6 hex socket screws (DIN EN ISO 4762) | Housing and PCB holder (4), Arduino (4) |
| 7 | M3 x 16 hex socket screws (DIN EN ISO 4762) | Springs of the rollers (4), spring of the paper bail lever (2, one in `paper_bail_lever`, one in `frame_back`), pen holder (1) |
| 4 | M3 x 20 hex socket screws (DIN EN ISO 4762) | Shaft stepper. They go 4 mm into the motor, NEMA 17 threads are typically at least 4.5 mm deep |
| 10 | M3 x 0.5 hex nuts (DIN 439-2) | Press into printed part to counter screws where indicated |
| optional: 4 | M3 x 0.5 hex nuts (DIN 439-2) | Housing and PCB holder |
| 1 | M4 x 16 threaded pin (DIN EN ISO 4027) | For timing belt idler |



## Electronics (high-level)

| Quantity | Part | Notes |
| ------- | ---- | ----- |
| 1 | Arduino Uno |  |
| 1 | Arduino Uno CNC Shield incl. 2 Stepper Drivers (DRV8825, A4988, or similar) |  |
| 1 | 12V Power supply, 5.5 x 2.1mm | e.g. aliexpress.com/item/32874871456.html |
| 1 | MOSFET switch module "XY-MOS", 2 x AOD4184 (D4184) in parallel, 5-36 V, 15 A | Switches the solenoid. Trigger 3.3-20 V, PWM up to 20 kHz, 34 x 17 x 12 mm, two 2 mm holes. [AliExpress](https://de.aliexpress.com/item/32803005422.html). The same type is sold by many shops as "D4184 dual MOSFET module 15 A 400 W", e.g. [Bastelgarage](https://www.bastelgarage.ch/15a-400w-mosfet-driver-5-36v-dc) or [ProtoSupplies](https://protosupplies.com/product/high-power-dual-mosfet-switch-module/) |
| 1 | Cable tie 2.5 x 100 mm | Holds the MOSFET module in `pcb_holder` |
| 1 | Diode 1N4007 | Flyback diode across the solenoid, mandatory. None is visible on the MOSFET module, see [electronics.md](electronics.md#solenoid-pen-lift) |
| 1 | 4 pushbutton module | aliexpress.com/item/1005007272677522.html |
| 2 | Optical endstop, 35 x 11 mm board, holes 28 mm apart, 6 mm slot, 3-pin XH plug, 1 m cable | 2.7-5 V, output HIGH when the beam is blocked (seller's data). [AliExpress](https://de.aliexpress.com/item/1005006173344380.html), shown as no longer available in December 2026. Alternatives must have the same board: the pocket in the frame is 36 x 12 mm. The [PiBot endstop Rev2.3](https://www.pibot.com/laser-engraver/pibot-optical-endstop-rev2-3.html) has the same holes, but is 15 mm wide and **does not fit**. The fork itself looks like the standard type [ITR9606](https://datasheet.chipsmall.com/ITR9606-F/131535.pdf) (14 x 6 x 10 mm, 5 mm slot) |
