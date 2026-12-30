# G-code pen plotter

## Where the files come from

| Files | Source |
| ----- | ------ |
| `print/stl`, `print/png`, `print/zsb/full.png`, `print/rendering` | Fusion design `Plotter_V2`, [AutoExporter](#exporting-the-print-files) |
| `docs/mechanisms/*.gif` | Fusion design `Plotter_V2`, `docs/mechanisms/fusion_frames.py` (runs in Fusion), then `make_gifs.py` |
| `print/full_export.f3z` | Fusion design `Plotter_V2`, *File > Export*, not in Git (see `.gitignore`) |

## Exporting the print files

The files are generated with the [AutoExporter](https://github.com/Smengerl/fusion-exporter), expected next to this
repository. Never edit them by hand. **Whenever something changes in Fusion that shows in a part or a picture, export again.**

With `Plotter_V2` open and active in Fusion, show the view `full`, then run from the root of this repository:

```bash
../fusion-exporter/fusion_export.py --doc Plotter_V2 export --out print \
    --width 800 --height 600 --visual shaded_edges --no-zsb \
    --render-width 842 --render-height 632
```

Expected result: the 23 STL files and part pictures listed in `BOM.md`, `print/zsb/full.png` and the renderings `full`, `inside`,
`electronics`, `lever_assembly`, `drive_assembly`, `carriage_assembly`, `paper_bail_roller_assembly` and `paper_bail_assembly`. The renderings
take several minutes. `--no-zsb` leaves out pictures of sub assemblies, the renderings replace them. The older views `Focus_*`
are rendered too, but not used (see `.gitignore`).

### Settings in the Fusion design

- The 23 printed parts have a print bed face. All bought and mirrored parts (names start with `_`) are excluded from print.
- Materials: `PETG`, housing feet `TPU`, metal parts steel. A new material also resets the colour, also of electronic parts.
- Colours: all printed parts red (`Kunststoff - matt (Rot)`), only `frame_front`, `frame_back`, `housing_front` and `housing_back` white (`Kunststoff - matt (Weiß)`), feet black.
- Stepper motors: laminated core (`Körper11`) matt black, end caps, shaft and screws metal, connector white. The cables are hidden.
- Holes: 2.53 mm where an M3 screw cuts into the plastic, 3.3 mm and more where it goes through.
- The square of `flat_steel_flange` fits through the 4 mm bearing and is solid (`Vierkant_voll`). It used to have a 2 mm hole
  that left walls of 0.34 mm.
- Shaft stepper: M3x20 through a 16 mm flange, 4 mm in the motor. If the flange changes, keep below 4.5 mm.
- Optical endstops, button module and MOSFET module are simplified. Button module: holes, button positions and slot come from the
  printed parts, heights are assumed.
- `_Optical endstop` follows the seller's drawing: board 35 x 11 mm, slot 6 mm wide and 3.2 mm off the middle, plug on the side of the
  fork. Height (10 mm) comes from the data sheet of the ITR9606, which has the same footprint. Checked on the real part: slot 7.5 mm deep, the middle
  of the sensor is at least 4 mm below the top edge of the fork, the flag has to go in 5 mm.
- `_MOSFET module` (34 x 17 x 12 mm): size from the seller, details measured in photos. It stands in a slot of `pcb_holder` (features `MOSFET_...`,
  17.4 mm wide, printable without supports) and is held by `_Cable tie 2.5 x 100 mm`. The sellers state different distances for its two 2 mm holes, so they are not used.
- `_shaft_heat_shrink_tube` is 210 mm long and 13.5 mm thick (measured). `d2777` in `Frame_Vorne` puts the
  shaft axis half of that (6.75 mm) below the paper. Frame plates, motor holes and guides follow, but motor, its four M3x20, both couplings, the
  rear bearing and the tube have to be moved by hand.
- Flat steels of the paper support: `d198` in `Frame_Vorne` is the distance between the two (32 mm), they stay symmetric to the shaft. The steels are used as bought: no bevel, no other work on them. `d195` is the distance of the
  round pins that hold the guides in the frame plates.
- `_Solenoid_TAU0530` follows the seller's photos. It is 15 mm deep (`d1147`) and 13 mm wide, both measured (the seller's text says 16.5 mm). `solenoid_slider` and the plunger follow `d1147`,
  but coil, label and cable (`Spule_Etikett_Kabel`), tip, ring and spring (`Spitze_Ring_Rueckholfeder`) and the length of the cap (`d2840` = `d1147` - 2 mm) have to be changed too.
  Measured from the body to the middle of the hole in the plunger: 17 mm at rest, 9 mm fully pulled in. The return spring on the plunger does not compress when the slider moves.
- The solenoid is held by two M3x4 (3 mm plate, 1 mm sheet). The M3x6 used before went 1.25 mm into the coil.
- `shaft_connector_flange` is the alternative to the bought coupling and sits in the same place: it is hidden in all views.
- The frame rod on the side of the Arduino power jack is 328 mm long and ends in `pcb_holder`, 6 mm before the Arduino board. The other one is 368 mm long and ends in a sleeve of `housing_back`
  (`Huelse fuer Rahmenstange`, made in version 106). There is no room for a second sleeve behind the power jack.
- Lengths to cut are in section 7 of the calculation (`cuts` in `calculation.py`), with minimum and maximum. If a length changes in the design, change it there, in `BOM.md` and in the
  cutting list in `README.md`. `_shaft` is a tube 12 x 1 mm. The joint `Umdrehung 44` holds the paper bail at the rear end of its rod: if you change the
  length there, change its offset `d583` by the same amount.
- `_Paper A4` lies upright between the guides, flat over the shaft and under the rollers. It is only visible in `full`: hide it in every other view.
- The lid of the paper guides covers the sheet by 12 mm, only 2 mm where the pen passes (`Rand am Stift schmaler`, a smooth curve). `Schlitzboden ohne Kanten`
  rounds the floor of the slot. Both are made in `paper_guide_back` before the mirror feature, so both guides get them. The ends of the floor towards
  the shaft have a bevel of 45° (`Lippe zur Welle schraeg links/rechts`): a rounded edge catches curled paper earlier. The slot is 1.25 mm high (`d2068`), `Abrundung12` has to stay
  below that (`d2300`). `d2779` ties the floor of the slot to the pins: without it a change of `d2068` lifts the floor instead of the lid.
- The sheet is loaded from the front (rollers, model +x), upper edge first. Arrow and stop line on top of both guides: `Skizze_Einlegerichtung`,
  0.5 mm deep, made in `paper_guide_back` before the mirror feature. The line is flush with the rear edge of the flat steel under the pen (x 1 mm). If that steel
  or the pen moves, move the line and change section 3 of the calculation, `target_height_mm` and `$131` in `firmware/grbl_settings.txt`.
- The numbers behind frame, belt and guides are in [docs/design/calculation.md](docs/design/calculation.md).
- The three extension springs (`_Extension spring ...`) are drawn hooked in and stretched: rollers 25 mm, lever 49 mm (inside the loops). They do not stretch
  when parts move. If a screw moves, build the spring again and swap the body in the base feature `Feder gespannt ...` (`updateBody`). The mirrored roller spring follows.
- The lever spring hangs on two M3x16. `d548` (5 mm, `frame_back`) and `d1930` (6.5 mm, lever) are the gaps under the screw heads. The head at `frame_back` has only
  1 mm to `pcb_holder`. Section 8 of the calculation has the forces.
- `print/zsb/full.png` shows what is visible on the screen. The motor cables (`Körper4` to `Körper7`, `Körper16` to `Körper19` of both steppers) and `shaft_connector_flange`
  have to be hidden. Isolating a part and ending it switches them on again.
- Named views store hidden parts by name. After renaming or replacing a component, hide it again in `paper_bail_roller_assembly` and the other views
  (`fusion_export.py view NAME --keep --hide PART --save`).
- `carriage_penholder_connector_screw` is open at the bottom (`Huelse_unten_offen`) and has a 120° groove opposite the clamping screw (`V_Nut_gegenueber_Schraube`), for pens from 8 to 11 mm.
  Thinner pens stand closer to the rollers and hit them when lifted. If the groove changes, change section 4 of the calculation (`GROOVE`) and `README.md`.
- `_Pen` and `_Timing belt` are simplified bought parts. The pen is 10 mm thick, its tip is on the paper (z 35 mm) and it is
  fixed to `carriage_penholder_base`. For another pen diameter change `d2598` and `d2594` (clamping screw) by the same amount in
  opposite directions, together in one `design.modifyParameters` call: `d2598` alone moves the whole carriage.
- The belt has no teeth and is straight. The clamp presses it 0.6 mm to the side, so it overlaps the clamp by 43 mm³ in the model.
- After moving a joint for good, capture the position (`snapshots.add()`), otherwise it jumps back at the next recompute.
- Paper bail: `Umdrehung 44` turns it, from 31° (lower stop) to -1° (open). It is drawn at 27.4°, where the rollers touch the paper on the shaft. The stops are where the lever hits its window in
  `frame_back`. The forks turn by 15° to both sides (`Umdrehung 109`, `Gabel links dreht`), the rollers turn on their bearings.
- Pen lift (since version 114): drive `Solenoid hebt Schieber`, 0 (off, the slider rests on the solenoid) to 6 mm (plunger fully pulled in). Two motion links turn the lever with the flat steel
  (`Umdrehung 50`, -3.8° to 18.3°) and the pen holder (`Stifthalter wippt`, 0 to -6.93°, tip 4.4 mm up). Off, the front edge of the flat steel is 0.5 mm below the pen holder. The link lifts the holder
  from the start, really it only moves after 1.1 mm. If one of these parts changes, change section 5 of the calculation and the links.
- `d1137` in `Solenoid_Hebel` is how far the plunger is out (6 mm), `d1139` (11.5 mm) how far it stands out when fully pulled in, `d1141` (2.5 mm) hole to end. Hole of the slider and plunger follow, but its length (`d1266` = `d1139` + `d1137`), tip, ring and return spring have to be changed too.
- `solenoid_slider` pushes the lever with a ridge at x 2.5 mm (`Kappe_mit_Steg`), closer to the shaft than its middle: that gives more lift per millimetre. `Freischnitt_Flachstahl` in `carriage_penholder_base`
  gives room for the tilted flat steel, the plastic there is only 1.1 mm thick.
- `d2549` (3 mm) is the height of the clamping screw of the pen above the holder. With 2 mm its head was 0.75 mm inside the plastic.
- Carriage: `Wagen faehrt`, -92.0 to 110.1 mm, where the light beams are covered. The flag touches the bottom of the fork at -94.5 and 112.7 mm. The compression spring and the belt do not change their shape.
- `Wagen in Ausgangslage` in the timeline cancels 5 mm from the older `Position5`. Do not delete it: the pen would no longer sit in its holder.
- Paper feed: `Blatt gleitet` moves `_Paper A4`, 138.6 mm (loaded, Y 0) to -127.4 mm (Y 266, `$131`). `Welle schiebt Blatt` turns the shaft with it, 42.41 mm per turn. For another tube diameter change that
  value. Tube, coupling and flanges turn with `_shaft` (`Welle dreht`), the rollers do not.
- Animations for `README.md`: run `fusion_frames.py` with the design open and read-only, close it without saving, then run `make_gifs.py`. The springs of the paper bail are drawn by the script, because those in the
  design do not stretch. The script moves forks, rollers and pulleys itself (measures of the paper bail at its top). The rollers leave the sheet at 13° of `Umdrehung 44`, with the forks at their 15° stop. Make them again when a mechanism changes.
- Never set `Umdrehung 109` or another joint without readable `occurrenceOne`/`occurrenceTwo` from a script: Fusion crashes. Move it with
  the mouse.
- Known warnings in the timeline: `Abrundung6`, `Starre Gruppe 71`, and "Die Schraube passt nicht mehr" on screws whose hole was
  changed to 2.53 mm. Parts and positions are correct.
- `frame_back` and the lever shaft can jump when joints or positions change: compare the positions afterwards.
- Changing a dimension takes 25 to 50 s. Change several with one `design.modifyParameters` call.

### After the export

- Look at the pictures, then check `git diff --stat`. An STL can differ only in how finely curves are divided: that is not a change.
- Compare the hardware in `BOM.md` with `fusion_export.py --doc Plotter_V2 bom` and the components `_Cylinder head screw *`:
  6 x M3x4, 47 x M3x6, 7 x M3x16, 4 x M3x20, 14 x M3 nut, M2x12 with nut, M4x16 pin.
- If an STL changed, slice it again and update weight and print time in `BOM.md`.
- The design is kept read-only (limit of 10 editable documents). If you unlock it for a change, save and lock it again.
