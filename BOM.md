# Bill of Materials (BOM)

This file provides a Bill of Materials for the G-code Pen Plotter project. Quantities and approximate references are included. Use this as a shopping checklist or to create a parts order.

> Note: Supplier part numbers are examples where available. Replace links and part numbers with preferred suppliers.


> Note: Quantities below are the recommended default for an A4-capable plotter with 2 paper rollers. Adjust quantities and rod lengths for other paper sizes and more/less rollers.

## 3D-printed parts

All `.stl` files are in the `print/stl/` folder. Preview images are available in `print/png/` and assembly images in `print/rendering/`.


### 3D-Printed Parts

| Quantity | Part | Material | Notes |
| ------- | ---- | -------- | ----- |
| 1 | `./print/stl/carriage_penholder_base.stl`</BR><img src="./print/png/carriage_penholder_base.png"/> | PLA / PETG | Recutting the thread after printing recommended |
| 1 | `./print/stl/carriage_penholder_connector_screw.stl`</BR><img src="./print/png/carriage_penholder_connector_screw.png"/> | PLA / PETG | |
| 1 | `./print/stl/carriage.stl`</BR><img src="./print/png/carriage.png"/> | PLA / PETG | The file contains two pieces: the carriage and the belt clamp |
| 2 | `./print/stl/flat_steel_flange.stl`</BR><img src="./print/png/flat_steel_flange.png"/> | PLA / PETG |  |
| 1 | `./print/stl/flat_steel_lever.stl`</BR><img src="./print/png/flat_steel_lever.png"/> | PLA / PETG |  |
| 1 | `./print/stl/frame_back.stl`</BR><img src="./print/png/frame_back.png"/> | PLA / PETG |  |
| 1 | `./print/stl/frame_front.stl`</BR><img src="./print/png/frame_front.png"/> | PLA / PETG |  |
| optional | `./print/stl/housing_back.stl`</BR><img src="./print/png/housing_back.png"/> | PLA / PETG | In case a housing is required. |
| optional | `./print/stl/housing_front.stl`</BR><img src="./print/png/housing_front.png"/> | PLA / PETG | In case a housing is required |
| optional: 4 | `./print/stl/housing_feet.stl`</BR><img src="./print/png/housing_feet.png"/> | TPU | Only required if housing is required and no standard rubber dampers are used instead, e.g. [AliExpress](https://de.aliexpress.com/item/1005008240903321.html) |
| 1 | `./print/stl/paper_guide_back.stl`</BR><img src="./print/png/paper_guide_back.png"/> | PLA / PETG |  |
| 1 | `./print/stl/paper_guide_front.stl`</BR><img src="./print/png/paper_guide_front.png"/> | PLA / PETG |  |
| 1 | `./print/stl/paper_bail_lever.stl`</BR><img src="./print/png/paper_bail_lever.png"/> | PLA / PETG |  |
| 1 | `./print/stl/paper_bail_pusher_front.stl`</BR><img src="./print/png/paper_bail_pusher_front.png"/> | PLA / PETG |  |
| 1 | `./print/stl/paper_bail_pusher_back.stl`</BR><img src="./print/png/paper_bail_pusher_back.png"/> | PLA / PETG |  |
| 2 | `./print/stl/paper_bail_roll.stl`</BR><img src="./print/png/paper_bail_roll.png"/> | PLA / PETG |  |
| 2 | `./print/stl/paper_bail_roll_fork.stl`</BR><img src="./print/png/paper_bail_roll_fork.png"/> | PLA / PETG |  |
| 2 | `./print/stl/paper_bail_roll_holder.stl`</BR><img src="./print/png/paper_bail_roll_holder.png"/> | PLA / PETG |  |
| optional | `./print/stl/shaft_connector_flange.stl`</BR><img src="./print/png/shaft_connector_flange.png"> | PLA / PETG | Only required if standard couplers are not used. |
| 1 | `./print/stl/shaft_end_flange.stl`</BR><img src="./print/png/shaft_end_flange.png"> | PLA / PETG |  |
| 1 | `./print/stl/solenoid_slider.stl`</BR><img src="./print/png/solenoid_slider.png"> | PLA / PETG | If a pull solenoid is used. |
| optional | `./print/stl/pcb_holder.stl`</BR><img src="./print/png/pcb_holder.png"/> | PLA / PETG |  |
| optional | `./print/stl/cable_management.stl`</BR><img src="./print/png/cable_management.png"> | PLA / PETG | Print as needed |

### Print time and material

**Slicer settings:** Bambu Studio, printer Bambu Lab H2D 0.4 mm nozzle, process *0.20mm Standard @BBL H2D* (2 walls, 5 top / 3 bottom layers), textured PEI plate, one part per plate. PETG (housing feet: TPU), 15 % grid infill, supports (tree, auto) only for `housing_back` and `carriage`.

The STL files are already turned into print orientation: load them as they are (the picture shows each part on the bed). Times and weights are slicer estimates, not measured prints.

**Required**

| Part | On the print bed | Qty | Orientation | Time each | Weight each |
| ---- | ---------------- | --- | ----------- | --------- | ----------- |
| `carriage_penholder_base.stl` | <img src="print/png/carriage_penholder_base.png" width="200"/> | 1 | as loaded | 21 min | 4.0 g |
| `carriage_penholder_connector_screw.stl` | <img src="print/png/carriage_penholder_connector_screw.png" width="200"/> | 1 | as loaded | 20 min | 1.4 g |
| `carriage.stl` | <img src="print/png/carriage.png" width="200"/> | 1 | as loaded, enable supports | 54 min | 12 g |
| `flat_steel_flange.stl` | <img src="print/png/flat_steel_flange.png" width="200"/> | 2 | as loaded | 12 min | 0.6 g |
| `flat_steel_lever.stl` | <img src="print/png/flat_steel_lever.png" width="200"/> | 1 | as loaded | 15 min | 1.0 g |
| `frame_back.stl` | <img src="print/png/frame_back.png" width="200"/> | 1 | as loaded | 1 h 05 min | 26 g |
| `frame_front.stl` | <img src="print/png/frame_front.png" width="200"/> | 1 | as loaded | 2 h 10 min | 45 g |
| `paper_guide_back.stl` | <img src="print/png/paper_guide_back.png" width="200"/> | 1 | as loaded | 38 min | 8.0 g |
| `paper_guide_front.stl` | <img src="print/png/paper_guide_front.png" width="200"/> | 1 | as loaded | 39 min | 8.0 g |
| `paper_bail_lever.stl` | <img src="print/png/paper_bail_lever.png" width="200"/> | 1 | as loaded | 20 min | 3.0 g |
| `paper_bail_pusher_front.stl` | <img src="print/png/paper_bail_pusher_front.png" width="200"/> | 1 | as loaded | 18 min | 2.0 g |
| `paper_bail_pusher_back.stl` | <img src="print/png/paper_bail_pusher_back.png" width="200"/> | 1 | as loaded | 18 min | 2.0 g |
| `paper_bail_roll.stl` | <img src="print/png/paper_bail_roll.png" width="200"/> | 2 | as loaded | 17 min | 1.4 g |
| `paper_bail_roll_fork.stl` | <img src="print/png/paper_bail_roll_fork.png" width="200"/> | 2 | as loaded | 14 min | 2.0 g |
| `paper_bail_roll_holder.stl` | <img src="print/png/paper_bail_roll_holder.png" width="200"/> | 2 | as loaded | 29 min | 4.3 g |
| `shaft_end_flange.stl` | <img src="print/png/shaft_end_flange.png" width="200"/> | 1 | as loaded | 12 min | 0.8 g |
| `solenoid_slider.stl` | <img src="print/png/solenoid_slider.png" width="200"/> | 1 | as loaded | 14 min | 1.5 g |
| **Total** | | | | **10 h 08 min** | **131 g** |

**Tip:** print the small parts on one plate. Two `flat_steel_flange`, two `paper_bail_roll`, `flat_steel_lever`, `shaft_end_flange`, `solenoid_slider` and `carriage_penholder_connector_screw` take 39 min together instead of about 2 h one by one.

**Optional**

| Part | On the print bed | Qty | Orientation | Time each | Weight each |
| ---- | ---------------- | --- | ----------- | --------- | ----------- |
| `housing_front.stl` | <img src="print/png/housing_front.png" width="200"/> | 1 | as loaded | 2 h 27 min | 54 g |
| `housing_back.stl` | <img src="print/png/housing_back.png" width="200"/> | 1 | as loaded, enable supports | 2 h 15 min | 49 g |
| `housing_feet.stl` | <img src="print/png/housing_feet.png" width="200"/> | 4 | as loaded | 13 min | 2.4 g |
| `shaft_connector_flange.stl` | <img src="print/png/shaft_connector_flange.png" width="200"/> | 1 | as loaded | 19 min | 1.7 g |
| `pcb_holder.stl` | <img src="print/png/pcb_holder.png" width="200"/> | 1 | as loaded | 45 min | 8.7 g |
| `cable_management.stl` | <img src="print/png/cable_management.png" width="200"/> | 1 | as loaded | 17 min | 1.4 g |

## Mechanical hardware 

| Quantity | Part | Notes |
| ------- | ---- | ----- |
| 1 | Pull Solenoid 12V TAU-0530 | 10 mm stroke, 30 x 16.5 x 13 mm (seller's data). The pen lift uses 8.5 mm of it. [AliExpress](https://de.aliexpress.com/item/32748229525.html) |
| 2 | Stepper Motor NEMA 17 | Square body recommended, e.g. McMaster Carr Part No: 6627T64 |
| 2 | 10 mm square rod aluminium/steel | Frame rods, 380 mm long in the model (with housing). The pockets in the printed parts are 10.3 mm wide. One rod runs through the place of the Arduino power jack, see [issue 11](https://github.com/Smengerl/plotter/issues/11) |
| 1 | 10 mm square rod aluminium/steel | Paper bail, 282 mm long in the model |
| 3 | Flat steel 15 x 2 mm | 242 mm long: one for the pen lift, two as paper support |
| 2 | 6 mm round rod aluminium/steel | Guides of the carriage, 290 mm long in the model |
| 1 | 12 mm steel shaft | Paper drive, 270 mm long in the model |
| 2 | Linear ball Bearing (6mm ID, 12mm OD, 19mm length) | example McMaster Carr Part No: 3766n13 |
| optional: 1 | 5mm/12mm shaft diameter couplings | Alternatively use printed version |
| 7 | F624ZZ flanged bearings (4mm ID, 13mm OD) | example McMaster Carr Part No: 57155K563 |
| 1 | Compression spring, >=10 mm Long, 7-9 mm OD | McMaster Carr Part No: 94125K203 |
| 1 | Extension Spring with Loop Ends 30mm idle / >=50mm extended, loops for M3 screws | Paper bail lever. Hooked in it is 50, 45, 41 or 36 mm long (inside the loops), depending on which of the four holes in `frame_back` is used. Example McMaster Carr Part No: 8464n179 |
| 2 | Extension Spring with Loop Ends 17mm idle / >=25mm extended, loops for M3 screws | Paper bail rollers. Hooked in it is 25 mm long (inside the loops). Example McMaster Carr Part No: 5108N951. In its CAD model the loops are only 2.5 mm wide: bend them open for the M3 screws |
| optional: 4 | Rubber foam dampers | Optional; can also be 3D-printed. [AliExpress](https://de.aliexpress.com/item/1005008240903321.html) |
| 1 | 2GT timing belt pulley, 20 teeth, 5 mm bore, for 6 mm belt | Example for the dimensions: McMaster Carr Part No: 3684N12. That part has the HTD tooth shape: buy pulley, idler and belt with the same one (2GT) |
| 1 | 2GT timing belt, open, 2 mm pitch, 6 mm wide, 650 mm long | The way around both pulleys is 624 mm, calculated from the model. The rest is for clamping and tensioning: cut it off after tensioning. E.g. aliexpress.com/item/1005006322039198.html |
| 1 | 2GT timing belt idler pulley, 20 teeth, for 6 mm belt | Example for the dimensions: McMaster Carr Part No: 3693N11 (HTD as well) |
| 1 | Pen, up to 11 mm in diameter | The model shows a simple pen with 10 mm |


### Fasteners and small hardware


| Quantity | Part | Notes |
| ------- | ---- | ----- |
| 1 | M2 x 12 hex socket screw (DIN EN ISO 4762) | For solenoid pin |
| 1 | M2 x 0.4 hex nut (DIN 439-2) | For solenoid pin |
| 4 | M3 x 4 hex socket screws (DIN EN ISO 4762) | Optical endstops |
| 1 | M3 x 5 hex socket screw (DIN EN ISO 4762) | Holds the spring of the paper bail lever at `frame_back`. Leave 2 mm between head and frame for the loop, also at the M3 x 6 in `paper_bail_lever` |
| 42 | M3 x 6 hex socket screws (DIN EN ISO 4762) | General assembly, including solenoid and carriage stepper |
| optional: 8 | M3 x 6 hex socket screws (DIN EN ISO 4762) | Housing and PCB holder (4), Arduino (4) |
| 5 | M3 x 16 hex socket screws (DIN EN ISO 4762) | Tension springs in the rollers (4), pen holder (1) |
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
| 1 | TZT1 MOSFET Driver | drives solenoid, e.g. aliexpress.com/item/32803005422.html |
| 1 | 4 pushbutton module | aliexpress.com/item/1005007272677522.html |
| 2 | Optical endstop | e.g. aliexpress.com/item/1005006173344380.html |
