"""Design calculation for the mechanics of the plotter.

Run it to write calculation.md, drawing_area.svg and pen_size.svg next to this file:

    python docs/design/calculation.py

"Measured" means measured in the Fusion design Plotter_V2, version 95, not on
the real plotter. All lengths in mm, forces in N.
"""

from cmath import exp
from math import asin, atan2, cos, degrees, pi, radians, tan
from pathlib import Path

G = 9.81

# ── Frame and belt ───────────────────────────────────────────────────────────
AXES_NOW = 291.85          # measured in version 95, distance between the pulley axes
CLEAR_NOW = 250.0          # measured in version 95, between frame_front and frame_back
PULLEY = 20 * 2            # 20 teeth, 2 mm pitch
belts = {b: (b - PULLEY) / 2 for b in (600, 620, 640)}
BELT = 600
WIDER = belts[BELT] - AXES_NOW   # negative: narrower
HALF = WIDER / 2           # each frame half moves by this

# ── Way of the carriage from its drawn position (pen at y = 140) ─────────────
PEN_Y, CENTRE = 140.0, CLEAR_NOW / 2
way = {                    # measured, front / back
    "beam": (122.0, 92.0),     # flag 5 mm deep in the fork, sensor completely covered
    "beam2": (121.0, 91.0),    # flag 4 mm deep, middle of the sensor (measured on the real part)
    "fork": (124.5, 94.5),     # carriage touches the fork
    "frame": (125.0, 95.0),    # carriage touches the frame
}
WALL = 211.0               # wanted between the side walls of the guides
LID, LID_PEN = 12.0, 2.0   # the lid of the guide covers this much paper: along the sheet, beside the pen
SHEET_W, SHEET_L = 210.0, 297.0
NECK = 2.4                 # neck of the pen in the model


# ── Pens: sleeve in version 112, heights above the paper ─────────────────────
BORE, GROOVE = 12.0, 5.2   # bore, distance from its middle to both sides of the groove (120 degrees)
PEN_MIN, PEN_MAX = 8.0, 11.0
SLEEVE_BOTTOM, SCREW_H, SHAFT_FROM, SHAFT_TO = 14.0, 32.0, 27.0, 35.0


def pen_shift(d):
    """How far a pen stands beside the middle of the sleeve, towards the rollers."""
    return (GROOVE - d / 2) / cos(radians(30))


def reach(event):
    """Pen position from the middle of the sheet, frame halves moved apart."""
    f, b = way[event]
    return CENTRE - (PEN_Y - f) + HALF, (PEN_Y + b) - CENTRE + HALF


beam, fork = reach("beam"), reach("fork")
TUBE = 13.5                # 12 mm tube with heat-shrink tube, measured on the real shaft
STEEL_GAP = 8.5            # shaft axis to flat steel
LID_AIR = 1.25             # height of the slot in the paper guides
to_lid = SHEET_W / 2 - LID_PEN - NECK / 2 - max(beam)   # pen down, after the trigger
travel = sum(beam)
PULL_OFF = 3.0             # with 5 mm the way would be shorter than the drawing width of 190 mm
DRAW_W, OFFSET_X = 190.0, 3.0   # target_width_mm and offset_x of the software
home_inside = SHEET_W / 2 - (beam[0] - PULL_OFF)   # home position inside the sheet edge

# ── Y: paper feed ────────────────────────────────────────────────────────────
PEN_TO_CLAMP = 13.6        # measured, pen beside the line shaft / rollers
HOLD = 5.0                 # assumed, paper the rollers need to hold the sheet
DRAW_H = 264.0             # target_height_mm of the software, it starts at Y = 0
ROLLER_W = 19.0             # width of a roller
STEEL_W = 15.0             # width of a flat steel
y_top = STEEL_GAP + STEEL_W - PEN_TO_CLAMP   # loading: edge of the sheet at the stop line, flush with the rear steel
y_strip = SHEET_L - y_top - DRAW_H
Y_MAX = 266.0              # $131
SHAFT_POS, HOUSING = 24.5, 63.0   # measured from the middle of the machine: shaft axis, end of the housing
STOP = SHAFT_POS - STEEL_GAP - STEEL_W       # stop line
before = SHEET_L + STOP - HOUSING
behind = DRAW_H - STOP - HOUSING


def clamped(y):
    """Paper that is still in front of the clamping line."""
    return SHEET_L - y_top - y - PEN_TO_CLAMP


# ── Pen lift ─────────────────────────────────────────────────────────────────
ARM_SPRING, ARM_STEEL, ARM_PEN = 9.77, 19.53, 35.03   # measured from the pivot of the pen holder
WEIGHT = 0.030 * G         # assumed: pen and holder 30 g
FLAT = 232.0               # longest flat steel of the pen lift, taken as the span
PLAY = 0.3                 # estimate, all joints together
CLEARANCE = 3.0            # wanted between tip and paper, worst case
MODULUS = {"steel": 210e3, "aluminium": 70e3}
INERTIA = 15 * 2**3 / 12
COIL = 6.5                 # ohm, measured on the real solenoid
SOLENOID = {               # gf over the way still to go, from the seller's curves
    "TAU-0530, 6.5 ohm": {0: 600, 1: 300, 2: 235, 3: 190, 4: 152, 5: 120, 6: 93, 7: 69, 8: 47},
}


def pen_lift(spring, material):
    """Force at the tip, bending loss at the tip, lift the mechanism has to make."""
    tip = (spring * ARM_SPRING + WEIGHT * ARM_PEN) / ARM_PEN
    steel = tip * ARM_PEN / ARM_STEEL
    bend = steel * FLAT**3 / (48 * MODULUS[material] * INERTIA)
    lost = bend * ARM_PEN / ARM_STEEL
    return tip, lost, CLEARANCE + PLAY + lost


def turn(point, centre, degrees):
    return centre + (point - centre) * exp(1j * radians(degrees))


# Movement, version 114, x + z*1j. The slider pushes the lever with a ridge, the flat steel turns with the lever
# and lifts the pen holder with its front upper edge.
GAP = 0.5                  # between flat steel and pen holder, solenoid off
STROKE = 6.0               # of the plunger, from resting on the solenoid to fully pulled in
HOLE_OUT, HOLE_IN = 17.0, 9.0  # measured: solenoid to the middle of the hole in the plunger, at rest and fully pulled in
STEEL, HOLDER, TIP = -12.1 + 61.0j, -24.13 + 60.5j, 10.9 + 35.0j
EDGE = 7.5 + 1.0j          # upper edge of the flat steel from its axis
UNDER, SLOPE = 7.99 + 54.75j, -20.0    # lower side of the lever with the flat steel level: point, angle
RIDGE, RIDGE_R = 2.5, 1.0  # ridge of the slider: x of its middle, radius
SLIDER_TILT = 1.23         # friction, because the ridge pushes beside the middle of the slider (estimate)


def solve(f, low, high):
    """Zero of a growing function."""
    for _ in range(60):
        mid = (low + high) / 2
        low, high = (low, mid) if f(mid) > 0 else (mid, high)
    return low


def edge(angle):
    return turn(STEEL + EDGE, STEEL, angle)


def ridge_height(angle):
    """Height of the ridge when it touches the lever."""
    p, a = turn(UNDER, STEEL, angle), radians(SLOPE + angle)
    return p.imag + (RIDGE - p.real) * tan(a) - RIDGE_R / cos(a)


def holder_angle(angle):
    d = edge(angle) - HOLDER
    return max(0.0, degrees(atan2(d.imag, d.real) - asin(1.5 / abs(d))))


def tip_lift(angle):
    return (turn(TIP, HOLDER, holder_angle(angle)) - TIP).imag


REST = solve(lambda a: edge(a).imag - (62 - GAP), -40, 0)
stroke_at = lambda a: ridge_height(a) - ridge_height(REST)
UP = solve(lambda a: stroke_at(a) - STROKE, REST, 40)
free_stroke = stroke_at(0)
LOAD_STROKE = STROKE - free_stroke
tip_up = tip_lift(UP)


def curve(solenoid, way):
    """Force in N, way still to go."""
    c, i = SOLENOID[solenoid], min(int(way), max(SOLENOID[solenoid]) - 1)
    return (c[i] + (c[i + 1] - c[i]) * (way - i)) / 1000 * G


def reserve(spring, material):
    """Smallest ratio of force to load over the whole way with load."""
    force, worst = pen_lift(spring, material)[0], 99
    for i in range(50):
        a = UP * i / 50
        ratio = (tip_lift(a + .01) - tip_lift(a)) / (stroke_at(a + .01) - stroke_at(a))
        worst = min(worst, curve(NOW, STROKE - stroke_at(a)) / (force * ratio * SLIDER_TILT))
    return worst


NOW = "TAU-0530, 6.5 ohm"
tip1, lost1, lift1 = pen_lift(1.0, "aluminium")

# ── Spring at the pen holder ─────────────────────────────────────────────────
INSTALLED = 10.5           # measured, length with the pen down
WIRE, OUTER, COILS, FREE = 0.4, 7.1, 8, 21.0
mean = OUTER - WIRE
rate = 71500 * WIRE**4 / (8 * mean**3 * COILS)
force_down = rate * (FREE - INSTALLED)
squeeze = tip_up / ARM_PEN * ARM_SPRING
force_up = rate * (FREE - INSTALLED + squeeze)
stress = 8 * force_up * mean / (pi * WIRE**3)
solid = (COILS + 2) * WIRE

# ── Springs of the paper bail ────────────────────────────────────────────────
# Side view, measured in version 106 as x + z*1j. The paper bail turns about BAIL, the forks about FORK.
# Angle of the paper bail as in the design: 31 = closed at the stop, 27.4 = as drawn, -1 = open.
CLOSED, DRAWN, OPEN = 31.0, 27.4, -1.0
BAIL, FORK, ROLLER = 46.5 + 56.0j, 47.07 + 42.51j, 25.04 + 42.59j
SPRING_FORK, SPRING_HOLDER = 59.05 + 43.01j, 58.13 + 65.0j      # screws of a roller spring
SPRING_LEVER = 22.27 + 50.60j                                   # screw of the lever spring
HOLES = [22.06 + z * 1j for z in (4.62, 9.28, 13.95, 18.62)]    # in frame_back, lowest first
SHAFT = SHAFT_POS + (35.0 - TUBE / 2) * 1j
TOUCH = TUBE / 2 + 0.1 + 15 / 2     # shaft, paper, roller
FORK_TURN = 15.0           # the fork can turn this far to both sides
M3 = 3.0
FEED = 1.0                 # assumed, force to pull the sheet through
GRIP = {"non-slip tube": 0.4, "bare steel": 0.2}   # assumed, friction of the paper on the shaft
# wire, outer diameter, free length, largest length, largest force, initial tension, rate: from the shop
rollers = {
    "Sodemann E01800240750S": (0.61, 4.57, 19.05, 30.48, 12.79, 1.15, 1.01),
    "Sodemann E01800220750M": (0.56, 4.57, 19.05, 33.27, 11.57, 0.89, 0.77),
    "Gutekunst Z-060E-01I": (0.63, 5.0, 20.0, 40.02, 20.35, 1.571, 0.938),
}
levers = {
    "Sodemann E02400311500M": (0.79, 6.10, 38.10, 67.06, 23.58, 2.22, 0.74),
    "Sodemann 31480": (0.90, 6.30, 44.10, 73.80, 37.10, 5.62, 1.06),
    "Gutekunst Z-075FI": (0.80, 6.4, 36.4, 77.9, 31.46, 2.881, 0.689),
}
ROLLER_SPRING, LEVER_SPRING = next(iter(rollers)), next(iter(levers))
SCREW_ARM = 4.0            # loop of the lever spring to the plastic
SCREW_CORE = 2.39          # core diameter of an M3 thread


def arm(centre, a, b):
    """Lever arm of the line a-b about the centre."""
    return abs(((a - centre) * (b - a).conjugate()).imag) / abs(b - a)


def pull(spring, length):
    """Force of an extension spring, length inside the loops. 0 if it hangs loose."""
    _, _, free, _, _, initial, rate = spring
    return initial + rate * (length - free) if length > free else 0.0


def bail(angle):
    """Lengths and lever arms with the rollers lying on the shaft (only for a closed paper bail)."""
    fork, roller, screw, holder = (turn(p, BAIL, angle - DRAWN) for p in (FORK, ROLLER, SPRING_FORK, SPRING_HOLDER))
    low, high = -FORK_TURN, 0.0      # turn the fork until the roller only touches
    for _ in range(50):
        mid = (low + high) / 2
        low, high = (mid, high) if abs(turn(roller, fork, mid) - SHAFT) > TOUCH else (low, mid)
    roller, screw = turn(roller, fork, low), turn(screw, fork, low)
    return abs(screw - holder) + M3, arm(fork, screw, holder) / arm(fork, roller, SHAFT), arm(BAIL, roller, SHAFT)


def lever(angle, hole):
    screw = turn(SPRING_LEVER, BAIL, angle - DRAWN)
    return abs(screw - hole) + M3, arm(BAIL, screw, hole)


roller_length, ratio, bail_arm = bail(CLOSED)
roller_longest = max(abs(turn(SPRING_FORK, FORK, s * FORK_TURN) - SPRING_HOLDER) for s in (-1, 1)) + M3
pressure = {n: ratio * pull(s, roller_length) for n, s in rollers.items()}
press = pressure[ROLLER_SPRING]
lever_closed, lever_arm = lever(CLOSED, HOLES[0])
lever_open, open_arm = lever(OPEN, HOLES[0])
needed = 2 * press * bail_arm / lever_arm      # the lever spring holds against both rollers
lever_max = pull(levers[LEVER_SPRING], lever_open)
screw_stress = lever_max * SCREW_ARM / (pi * SCREW_CORE**3 / 32)
hole_press = {t: lever_max / (3 * t) * (4 + 6 * SCREW_ARM / t) for t in (3.0, 9.0)}   # M3 in plastic, t deep

# ── Lengths to cut ───────────────────────────────────────────────────────────
# Measured in version 105 along the carriage, front to back, in mm.
FRONT, BACK = 11.85, 250.0    # inner faces of the frame plates
CLEAR = BACK - FRONT
# part, quantity, min, recommended, max, what limits it
cuts = [
    ("Square rod 10 mm, frame", 1, 366, 368, 374,
     "Min: 10 mm in the sleeves of both housings, wherever it is clamped. Max: 1 mm free to both housing walls"),
    ("Square rod 10 mm, frame, at the power jack", 1, 306, 328, 334,
     "Min: 10 mm in the sleeve of `housing_front`, through `pcb_holder`. Max: the Arduino board, 6 mm behind the end"),
    ("Square rod 10 mm, paper bail", 1, 250, 260, 264,
     "Min: 10 mm in `paper_bail_pusher_front` and `paper_bail_lever`. Max: `pcb_holder`, 9 mm behind the lever"),
    ("Round rod 6 mm, carriage", 2, 259, 278, 284,
     "Min: 10 mm in both frame plates. Max: sticks out 10 mm on both sides, `pcb_holder` is 11 mm behind the frame plate"),
    ("Tube 12 x 1 mm, paper drive", 1, 250, 255, 256,
     "Min: 10 mm in the bought coupling. Max: bottom of the grooves in `shaft_end_flange` and `shaft_connector_flange`"),
    ("Flat steel 15 x 2 mm, paper support", 2, 229, 231, 235,
     f"Min: 5 mm under the lid of the pocket. Max: pockets are {249 - 12.85:.1f} mm apart"),
    ("Flat steel 15 x 2 mm, pen lift", 1, 230.5, 231, 232,
     f"Pockets only 4 mm deep, {247 - 14.85:.1f} mm from bottom to bottom"),
]


def table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + " --- |" * len(head)]
    return "\n".join(out + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows])


doc = f"""# Design calculation

Written by [`calculation.py`](calculation.py). Do not edit this file: change the
numbers there and run it again.

"Measured" means measured in the Fusion design `Plotter_V2`, version 95. Sections 1, 2
and 7 are built into the design since version 104 and were measured again there, section 8 since
version 107. Sections 4 to 6 are still proposals.

**Nothing here is measured on the real plotter.** Those checks are collected in
[issue 45](https://github.com/Smengerl/plotter/issues/45).

## 1. Frame and belt

A4 upright, closed 2GT belt, pulleys with 20 teeth.

{table(["Belt", "Distance of the axes", "Change of the frame width", "Clear distance"],
       [(f"{b} mm", f"{a:.0f} mm", f"{a - AXES_NOW:+.2f} mm", f"{CLEAR_NOW + a - AXES_NOW:.2f} mm") for b, a in belts.items()])}

**Built: {BELT} mm.** It gives the narrowest frame that still draws 190 mm wide. In the design the
front half moved {-WIDER:.2f} mm inwards, the back half stayed.
A closed belt can be mounted: the pocket for both strands in `carriage` is open at the bottom
and the clamp comes off downwards.

## 2. Paper guides and light barriers (X)

The side walls of the guides come {WALL:.0f} mm apart, 0.5 mm play on each side of the
sheet. Their lids cover {LID:.0f} mm of the paper, so a sheet that is not quite straight stays in
the guide. Only where the pen passes they cover {LID_PEN:.0f} mm. In between the edge runs in a smooth
curve over 32 mm. There is no notch and no corner that could catch the paper, and the edges in
the floor of the slot are rounded.

Pen position, measured from the middle of the sheet:

{table(["Event", "Front", "Back"],
       [("Edge of the sheet", "105.0 mm", "105.0 mm")] +
       [(n, *(f"{v:.1f} mm" for v in reach(k))) for n, k in
        (("Middle of the sensor covered, 4 mm", "beam2"), ("**Sensor completely covered, 5 mm**", "beam"),
         ("**First contact:** flag and bottom of the fork", "fork"), ("Carriage and frame", "frame"))])}

- Measured on the real light barrier: the middle of the sensor is at least 4 mm below the top edge of
  the fork. The flag should go in 5 mm to cover it completely. The slot is 7.5 mm deep. The data sheet of the ITR9606 says
  2.5 mm for the sensor, so that barrier is a different one.
- Distance from the trigger to the first contact: **{fork[0] - beam[0]:.1f} mm**. A longer flag does not
  help: it is the flag that touches the bottom of the fork first.
- The flag was too low for the front light barrier, its top edge was only 0.8 mm above the
  beam and rounded. It is 2 mm higher now.
- Checked in version 104: with the pen up nothing is touched before the fork. With the pen down a
  tip of {NECK} mm reaches the lid {to_lid:.1f} mm after the trigger.
- Way between the trigger points: {travel:.1f} mm. With {PULL_OFF:.0f} mm pull-off after homing and
  3 mm reserve that gives `$130` = {travel - PULL_OFF - 3:.0f}.
- The home position (X = 0) is {home_inside:.1f} mm inside the edge of the sheet.
- The drawing width of {DRAW_W:.0f} mm fits with 10 mm margin on both sides: offset {OFFSET_X:.0f} mm, so X goes
  from {OFFSET_X:.0f} to {OFFSET_X + DRAW_W:.0f} mm. `$130` must not be smaller than that.

Home with the pen up: then the pen passes above the lids.

### Shaft and flat steels

Since version 102 the top of the heat-shrink tube and the floor of the guides are at the same
height. The flat steels are only 0.15 mm lower, so they support the paper where the pen draws. Before, the tube stood
0.75 mm higher and lifted the sheet.

- The shaft axis is {TUBE / 2:.2f} mm below the paper: half of the measured tube diameter of {TUBE} mm.
  **With another tube measure it before you print the frame plates.** For another diameter set
  `d2777` in the design to half of it and move motor, coupling and rear bearing by the same amount.
- The sheet can catch where it leaves the shaft. The flat steels stay as bought, with sharp edges,
  {STEEL_GAP} mm away from the shaft axis. In front of them the ends of the guides have a bevel of 45°,
  which lifts the two side edges of the sheet over the steel. There a sheet passes as long as it is
  not curled tighter than a radius of about 14 to 19 mm (calculated).
- Between the guides nothing covers the edge of the steel. A sheet that is curled there tighter than
  a radius of about 200 mm can still touch it (calculated). Use flat paper.
- The slot for the paper is {LID_AIR} mm high. Between the lid and the carriage there is 0.9 mm of air.

## 3. Limits along the sheet (Y)

The pen draws {PEN_TO_CLAMP} mm beside the line where shaft and rollers hold the sheet. The
rollers need about {HOLD:.0f} mm of paper (assumed).

![Loading and drawing area](drawing_area.svg)

**Direction.** The sheet is loaded from the front, the side of the rollers and the bail, upper edge first.
It moves away from you while Y grows and comes back to the front at the end. X_MIN is on your left, so X runs to the
right and Y down the sheet, like in the image. Loading from the pen side would work too, with the image flipped.
Reasons for the front:

- You load and take out the sheet on the same side
- Growing Y moves fresh ink away from the rollers. From the other side it would pass under them after {PEN_TO_CLAMP} mm
- The plot ends where it began, at X = 0 and Y = 0, ready for the next sheet

Two disadvantages:

- Growing Y pushes the sheet under the pen instead of pulling it. The other direction would have the same problem when
  drawing back
- On the way back at the end, and whenever the drawing goes back, the ink passes under the two rollers. The last lines are
  only seconds old then: ink that dries slowly can smear in the two tracks of {ROLLER_W:.0f} mm

**Y = 0.** The upper edge of the sheet lies at the stop line on both paper guides. That is flush with the rear edge of the
flat steel under the pen.

{table(["Position", "Pen below the upper edge", "Paper in front of the clamping line"],
       [(n, f"{y_top + y:.1f} mm", f"{clamped(y):.1f} mm") for n, y in (("Y = 0, start and end", 0), (f"Y = {DRAW_H:.0f}, last line", DRAW_H), (f"Y = {Y_MAX:.0f}, `$131`", Y_MAX))])}

- **Drawing length: {DRAW_H:.0f} mm.** Up to {SHEET_L - y_top - PEN_TO_CLAMP - HOLD:.0f} mm would keep the assumed {HOLD:.0f} mm in the rollers. With {DRAW_H:.0f} mm the
  lower edge also stays {clamped(DRAW_H) - STEEL_GAP:.0f} mm on the front flat steel, so it does not have to climb onto it on the way back
- Strip without drawing: {y_top:.0f} mm at the upper edge, {y_strip:.0f} mm at the lower edge (rollers)
- The sheet needs {before:.0f} mm of free space in front and {behind:.0f} mm behind, measured from the housing
- The distance of {PEN_TO_CLAMP} mm between pen and clamping line cannot get smaller: a pen of 10 mm has only
  1.3 mm of air to the rollers
- The way back at the end takes up to {((DRAW_W + OFFSET_X)**2 + DRAW_H**2)**.5 / 50 + .25:.1f} s at 3000 mm/min. The firmware switches the solenoid off after 8 s
- **Not calculated:** how much paper can be pushed without buckling. That depends on friction and on how curled the paper is, so it
  needs the test on the real plotter
- Paper feed: the shaft with its tube moves {pi * TUBE:.1f} mm of paper per turn. With 200 full steps
  that gives `$101` = {200 / (pi * TUBE):.2f} steps/mm (`$100` = 5 for the belt). Calibrate it, the rollers
  press into the tube

## 4. Pens

![Which pens fit](pen_size.svg)

The sleeve is open at the bottom since version 112. The clamping screw pushes the pen into a V-groove
of 120° on the other side. It touches the pen along two lines, so the pen stands upright. Before, a cone with a
hole of 3 mm held the pen, and only pens with a thin neck of 15 mm reached the paper.

| | Limit | Why |
| --- | --- | --- |
| Shaft, largest | {PEN_MAX:.0f} mm | Bore of the sleeve {BORE:.0f} mm |
| Shaft, smallest | {PEN_MIN:.0f} mm | Thinner pens stand closer to the rollers and hit them when the pen is lifted. Wrap them with tape to {PEN_MIN:.0f} mm or more |
| Shaft, same thickness | from {SHAFT_FROM:.0f} to {SHAFT_TO:.0f} mm above the tip | Groove up to {SHAFT_TO:.0f} mm, screw at {SCREW_H:.0f} mm |
| Tip | at most 4 mm thick up to 4 mm above the paper, 6 mm up to 6 mm | Free space to the rollers with the pen up. Above that the full diameter fits |
| Weight | about 20 g | Pen and holder are calculated with 30 g. 10 g more press with 0.1 N more on the paper and take the same from the lift |
| Length | no limit | A long pen shakes more |

Checked in version 111 with cylinders of 5, 8 and 11 mm at the sleeve, pen down and up, at both ends of the travel and beside the
rollers. With 5 mm the tip touches the roller when it is lifted, with 8 mm there is room.

**Changing pens during a drawing:** the groove holds a pen at a place that depends on its thickness.

{table(["Shaft", "Pen beside the middle of the sleeve, towards the rollers"],
       [(f"{d} mm", f"{pen_shift(d):+.1f} mm") for d in (8, 9, 10, 11)])}

A pen that is 1 mm thicker draws {pen_shift(8) - pen_shift(9):.1f} mm further away from the rollers. Pens with the same shaft draw at the same place.

- Deep-hole markers only fit if the shaft has its full thickness {SHAFT_FROM:.0f} mm above the tip. Metal tip and cone together must not be longer than that.
- Measure your own pens. The shops rarely state these dimensions: only for the [STABILO point 88](https://www.digitec.ch/en/s1/product/stabilo-point-88-fineliner-1x-pens-5609860)
  there was a thickness (about 8 mm, hexagonal) and a weight (about 6 g).

## 5. Pen lift

At the tip: force = ({ARM_SPRING} x spring + {ARM_PEN} x weight) / {ARM_PEN}, with 30 g for pen and
holder. Wanted: {CLEARANCE:.0f} mm between tip and paper in the worst case. Added to that are the
bending of the flat steel (15 x 2 mm, {FLAT:.0f} mm, carriage in the middle) and {PLAY} mm play.

{table(["Spring, pen down", "Flat steel", "Force on the paper", "Lost by bending", "Lift needed"],
       [(f"{s} N", m, "{:.2f} N".format(pen_lift(s, m)[0]), "{:.1f} mm".format(pen_lift(s, m)[1]), "{:.1f} mm".format(pen_lift(s, m)[2]))
        for s in (1, 2, 4) for m in MODULUS])}

**How the parts move** (version 115, checked for collisions at three positions of the stroke, with the carriage in the middle and at both ends):

| Way of the plunger | Flat steel | Tip of the pen |
| --- | --- | --- |
| 0 mm, solenoid off | {REST:.1f}°, {GAP} mm below the pen holder | on the paper |
| {free_stroke:.1f} mm | touches the pen holder | on the paper |
| {STROKE:.0f} mm, plunger fully pulled in | {UP:.1f}° | {tip_up:.1f} mm up |

So the carriage runs without touching the flat steel while drawing, and the plunger starts without load.

{table(["Spring, pen down", "Flat steel", "Tip above the paper, worst case", "Smallest force reserve"],
       [(f"{s} N", m, f"{tip_up - PLAY - pen_lift(s, m)[1]:.1f} mm", f"{reserve(s, m):.1f} x") for s in (1, 2, 4) for m in MODULUS])}

Force reserve: force of the solenoid divided by the force needed, at the worst point of the way. It contains {SLIDER_TILT - 1:.0%} for
the friction of the slider, because the ridge pushes beside its middle (estimated). The aim is 2, for all other friction.

The coil has **{COIL} ohm** (measured): {12 / COIL:.2f} A and {144 / COIL:.0f} W at 12 V. The calculation uses the seller's curve for 18 W. That is what is left
when the coil is 65 K warmer ({144 / COIL / (1 + 0.0039 * 65):.0f} W), so cold it should be a little stronger. The force itself is not measured yet.

- **The spring has to be weak:** about 1 N, see the next section. With 4 N the solenoid may not lift the pen.
- Steel or aluminium makes little difference with that spring.
- **The plunger has to reach its end.** Measured from the solenoid to the middle of the hole in the plunger: {HOLE_OUT:.0f} mm at rest, {HOLE_IN:.0f} mm fully pulled in.
  With the slider resting on the solenoid the hole is at {HOLE_IN + STROKE:.0f} mm, so {STROKE:.0f} mm are left. If your solenoid differs, change the hole in `solenoid_slider`.
- The plunger could move {HOLE_OUT - HOLE_IN:.0f} mm (the seller says 10 mm). Only {STROKE:.0f} mm are used on purpose: further out it has hardly any force.

## 6. Spring at the pen holder

{table(["", "Value"],
       [("Space with the pen down (measured)", f"{INSTALLED} mm"), ("Wire, outer diameter", f"{WIRE} mm, {OUTER} mm"),
        ("Active coils, free length", f"{COILS}, {FREE:.0f} mm"), ("Rate", f"{rate:.2f} N/mm"),
        ("Force pen down / up", f"{force_down:.2f} N / {force_up:.2f} N"),
        ("Length pen up, length fully compressed", f"{INSTALLED - squeeze:.1f} mm, {solid:.1f} mm"),
        ("Stress in the wire", f"{stress:.0f} N/mm²")])}

A soft, long spring is better than a short, stiff one: the force then hardly changes when
the pen is lifted or not exactly at the right height.

No shop part with exactly these values was found yet. [Febrotec](https://www.febrotec.de/de-DE/druckfedern)
lets you filter by diameter, wire, length and rate. Similar values are fine: 0.8 to 1.2 N at
{INSTALLED} mm, at most 0.2 N/mm, outer diameter 7 to 7.5 mm.

## 7. Lengths to cut

For the {BELT} mm belt, measured in version 106. The Fusion design has the recommended lengths.

{table(["Part", "Quantity", "Min", "Recommended", "Max", "Limits"],
       [(n, q, f"{lo:g} mm", f"**{c} mm**", f"{hi:g} mm", t) for n, q, lo, c, hi, t in cuts])}

- **All three flat steels have the same length.** Saw them a little longer and file them to 231 mm, within 0.5 mm.
  All other parts may be 1 mm off.
- The pen lift is the tight one, and its pockets move apart when the belt is tensioned. The lengths are for
  {CLEAR:.0f} mm clear distance between the frame plates. If yours differs with a tight belt, change the flat steel of
  the pen lift by the same amount: **clear distance minus 7 mm**. For the tube of the paper drive it is
  clear distance plus 17 mm.
- The paper drive is a **tube with 10 mm inside diameter**, not a solid shaft: the printed flanges
  reach into it and around it. Aluminium is fine. The motor shaft reaches into it as well.
- The two frame rods can not have the same length. The longer one reaches 16 mm into the sleeve of
  `housing_back`, so it is held in both housings. On the other side the power jack of the Arduino is in the way,
  that rod ends in `pcb_holder`.
- Without the housing, or with a `housing_back` printed before version 106 (no sleeve), 328 mm is enough for both frame rods.
  Without the housing 276 mm still reaches from the front frame plate through `pcb_holder`.

## 8. Springs of the paper bail

Two springs press the rollers on the paper, a third one pulls the lever down and holds the paper bail closed.
Lengths are inside the loops, measured in version 106.

{table(["", "Roller spring", "Lever spring, lowest hole"],
       [("Closed, lever at its stop", f"{roller_length:.1f} mm", f"{lever_closed:.1f} mm"),
        ("Largest length", f"{roller_longest:.1f} mm, fork turned by {FORK_TURN:.0f}°", f"{lever_open:.1f} mm, paper bail open"),
        ("Room for the spring", "6 mm in diameter", "6.5 mm in diameter")])}

**How hard do the rollers have to press?** Assumed: {FEED:.0f} N to pull the sheet through, twice that for safety, shared by two rollers.

{table(["Shaft", "Friction (assumed)", "Pressure needed per roller"],
       [(n, f"{m}", f"{2 * FEED / 2 / m:.1f} N") for n, m in GRIP.items()])}

One roller presses with {ratio:.2f} times the force of its spring:

{table(["Roller spring", "Wire, outside, free length", "Force closed", "Pressure per roller", "Longest: force of the largest allowed"],
       [("**" + n + "**" if n == ROLLER_SPRING else n, f"{s[0]:.2f} x {s[1]:.2f} x {s[2]:.2f} mm", f"{pull(s, roller_length):.1f} N", f"{pressure[n]:.1f} N",
         f"{pull(s, roller_longest) / s[4]:.0%}") for n, s in rollers.items()])}

**How strong does the lever spring have to be?** Both rollers together push the paper bail open. With {press:.1f} N each the lever
spring needs at least **{needed:.1f} N** closed. If it is weaker, the paper bail comes off its stop and the rollers press less.

{table(["Lever spring", "Wire, outside, free length", "Force closed", "Reserve", "Force open", "Open: force of the largest allowed"],
       [("**" + n + "**" if n == LEVER_SPRING else n, f"{s[0]:.2f} x {s[1]:.2f} x {s[2]:.2f} mm", f"{pull(s, lever_closed):.1f} N", f"{pull(s, lever_closed) / needed:.1f} x",
         f"{pull(s, lever_open):.1f} N", f"{pull(s, lever_open) / s[4]:.0%}") for n, s in levers.items()])}

Which of the four holes in `frame_back`, with {LEVER_SPRING}:

{table(["Hole", "Length closed", "Force closed", "Holds {:.1f} N per roller".format(press)],
       [(n, f"{lever(CLOSED, h)[0]:.1f} mm", f"{pull(levers[LEVER_SPRING], lever(CLOSED, h)[0]):.1f} N",
         "yes" if pull(levers[LEVER_SPRING], lever(CLOSED, h)[0]) > needed else "no") for n, h in zip(("lowest", "second", "third", "highest"), HOLES)])}

- **Use the lowest hole.** The others are only useful for a shorter or stronger spring.
- Opening the paper bail by hand takes about {lever_max * open_arm / abs(ROLLER - BAIL):.0f} N at the rollers. It closes by itself: hold it open while you load the sheet.
- The spring needs 4 mm between the middle of its loops and the plastic, otherwise its coils rub on `frame_back`. That is why both
  screws are M3 x 16. Open, the screws bend with {screw_stress:.0f} N/mm², far below what a 4.6 screw takes (240 N/mm²).
- Their thread is 9 mm deep in the plastic of the lever, 11 mm in `frame_back`. That gives at most {hole_press[9.0]:.0f} N/mm² at the edge of the hole,
  with only 3 mm it would be {hole_press[3.0]:.0f} N/mm². PETG typically takes about 45 N/mm² for a short time.
- Free length and rate vary by up to 1.6 mm and 10 %. In the worst case the lever spring is a little too weak for the full pressure,
  then the rollers press with a little less.
- Spring data are from the shops ([Sodemann](https://www.sodemann-federn.de/produkte/zugfedern), [Gutekunst](https://www.federnshop.com/de/produkte/zugfedern.html)),
  read in December 2026. **Feed force and friction are assumed**, measure them on the real plotter. If the paper slips: more pressure with a stronger
  roller spring needs a stronger lever spring as well.
"""


def sketch():
    """Top view while loading, and the drawing area on the sheet. 1 unit = 1 mm."""
    cy = 85                                    # middle of the machine in the picture
    edge, shaft = cy + STOP, cy + SHAFT_POS
    pen_x, pen_y = 26 + home_inside, shaft - PEN_TO_CLAMP
    sx, sy = 420, edge                         # second sheet, right
    ax, ay = sx + (SHEET_W - DRAW_W) / 2, sy + y_top
    guide = lambda x: f'<rect x="{x}" y="{cy - 67}" width="24" height="134" fill="#e57373"/>'
    mark = lambda x: (f'<path d="M{x - 7} {edge}h14" stroke="#7f0000" stroke-width="2"/>'
                      f'<path d="M{x} {edge + 22}v-17" stroke="#7f0000" stroke-width="2.5" marker-end="url(#d)"/>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="-70 0 790 412" font-family="Helvetica, Arial, sans-serif" font-size="11" fill="#222">
<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 10 5 0 10z" fill="#c62828"/></marker>
<marker id="d" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="4" markerHeight="4" orient="auto"><path d="M0 0 10 5 0 10z" fill="#7f0000"/></marker></defs>
<rect x="-70" y="0" width="790" height="412" fill="#fff"/>
<rect x="12" y="{edge}" width="238" height="{STEEL_W}" fill="#b8c4ce"/><rect x="12" y="{shaft + STEEL_GAP}" width="238" height="{STEEL_W}" fill="#b8c4ce"/>
<rect x="26" y="{shaft - TUBE / 2}" width="210" height="{TUBE}" fill="#777"/>
<rect x="26" y="{edge}" width="{SHEET_W}" height="{SHEET_L}" fill="#fffbe9" fill-opacity=".85" stroke="#a08c4a"/>
{guide(12)}{guide(226)}
<rect x="-58" y="{cy - HOUSING}" width="70" height="{2 * HOUSING}" rx="6" fill="#e6e6e6" stroke="#999"/>
<rect x="250" y="{cy - HOUSING}" width="70" height="{2 * HOUSING}" rx="6" fill="#e6e6e6" stroke="#999"/>
{mark(21)}{mark(241)}
<text x="-23" y="{cy - 12}" text-anchor="middle">Motors<tspan x="-23" dy="14">X_MIN</tspan></text>
<text x="285" y="{cy - 12}" text-anchor="middle">Arduino<tspan x="285" dy="14">X_MAX</tspan></text>
<rect x="56" y="{shaft - 8}" width="19" height="16" rx="3" fill="#c62828"/><rect x="187" y="{shaft - 8}" width="19" height="16" rx="3" fill="#c62828"/>
<text x="131" y="{shaft + 4}" text-anchor="middle" font-size="10">shaft and rollers</text>
<text x="131" y="{edge - 22}" text-anchor="middle">Upper edge of the sheet at the<tspan x="131" dy="13">lines on both guides = Y 0</tspan></text>
<circle cx="{pen_x + 8}" cy="{pen_y}" r="4" fill="#111"/><text x="{pen_x + 16}" y="{pen_y + 3}">pen</text>
<path d="M131 330V215" stroke="#c62828" stroke-width="3" marker-end="url(#a)"/><text x="141" y="262">Sheet moves<tspan x="141" dy="14">this way</tspan><tspan x="141" dy="14">while Y grows</tspan></text>
<text x="131" y="402" text-anchor="middle" font-weight="bold">You sit here, on the side of the rollers</text>
<rect x="{sx}" y="{sy}" width="{SHEET_W}" height="{SHEET_L}" fill="#fffbe9" stroke="#a08c4a"/>
<rect x="{ax}" y="{ay}" width="{DRAW_W}" height="{DRAW_H}" fill="#dcebfa" stroke="#1565c0"/>
<text x="{sx + 105}" y="{sy + 135}" text-anchor="middle" font-size="14" font-weight="bold">Drawing area<tspan x="{sx + 105}" dy="18">{DRAW_W:.0f} x {DRAW_H:.0f} mm</tspan></text>
<path d="M{ax + 6} {ay + 6}h60" stroke="#c62828" stroke-width="2" marker-end="url(#a)"/><path d="M{ax + 6} {ay + 6}v60" stroke="#c62828" stroke-width="2" marker-end="url(#a)"/>
<text x="{ax + 72}" y="{ay + 10}">X</text><text x="{ax + 3}" y="{ay + 80}">Y</text>
<text x="{sx + SHEET_W + 6}" y="{sy + 9}">{y_top:.0f} mm</text><text x="{sx + SHEET_W + 6}" y="{sy + 160}">10 mm</text><text x="{sx - 6}" y="{sy + 160}" text-anchor="end">10 mm</text>
<text x="{sx + SHEET_W + 6}" y="{sy + SHEET_L - 8}">{y_strip:.0f} mm</text>
<text x="{sx + 105}" y="{sy + SHEET_L - 8}" text-anchor="middle" font-size="10">needed by the rollers</text>
<text x="{sx + 105}" y="{sy - 10}" text-anchor="middle">A4 sheet, 210 x 297 mm, as you see it</text>
</svg>
"""


def pen_sketch():
    """Side view of a pen with its limits. 1 mm = 8 units, paper at y = 400."""
    k, x, y = 8, 230, 400
    h = lambda mm: y - mm * k
    dim = lambda mm, text: f'<path d="M{x + 70} {h(mm)}H{x + 165}" stroke="#888" stroke-dasharray="3 3"/><text x="{x + 170}" y="{h(mm) + 4}">{text}</text>'
    r, w = PEN_MAX / 2 * k, 7 * k
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 430" font-family="Helvetica, Arial, sans-serif" font-size="13" fill="#222">
<rect width="720" height="430" fill="#fff"/>
<rect x="{x - w}" y="{h(SHAFT_TO)}" width="{2 * w}" height="{(SHAFT_TO - SLEEVE_BOTTOM) * k}" fill="#e57373"/>
<rect x="{x - 6 * k}" y="{h(SHAFT_TO)}" width="{12 * k}" height="{(SHAFT_TO - SLEEVE_BOTTOM) * k}" fill="#fff"/>
<path d="M{x - r} 40V{h(6)}H{x - 3 * k}V{h(4)}H{x - 2 * k}V{h(0)}H{x + 2 * k}V{h(4)}H{x + 3 * k}V{h(6)}H{x + r}V40z" fill="#dcebfa" stroke="#1565c0" stroke-dasharray="5 3"/>
<path d="M{x - r} 40V{h(20)}L{x - 1.2 * k} {h(5)}V{h(1)}L{x} {h(0)}L{x + 1.2 * k} {h(1)}V{h(5)}L{x + r} {h(20)}V40z" fill="#444"/>
<rect x="{x - 15 * k}" y="{h(SCREW_H) - 12}" width="{15 * k - r}" height="24" fill="#9e9e9e"/><text x="{x - 15 * k - 8}" y="{h(SCREW_H) + 4}" text-anchor="end">clamping screw</text>
<text x="{x - w - 8}" y="{h(20)}" text-anchor="end">sleeve</text>
<path d="M40 {y}H400" stroke="#a08c4a" stroke-width="3"/><text x="40" y="{y + 18}">paper</text>
<path d="M{x - r} 30H{x + r}" stroke="#222"/><text x="{x}" y="22" text-anchor="middle">shaft {PEN_MIN:.0f} to {PEN_MAX:.0f} mm</text>
{dim(SHAFT_TO, f"{SHAFT_TO:.0f} mm")}{dim(SHAFT_FROM, f"{SHAFT_FROM:.0f} mm: from here up the shaft has its full thickness")}
{dim(SLEEVE_BOTTOM, f"{SLEEVE_BOTTOM:.0f} mm: lower edge of the sleeve")}{dim(6, "up to 6 mm: at most 6 mm thick")}{dim(4, "up to 4 mm: at most 4 mm thick")}
<text x="{x + 170}" y="{y + 18}" fill="#1565c0">blue: free space for the pen</text>
</svg>
"""


if __name__ == "__main__":
    Path(__file__).with_name("pen_size.svg").write_text(pen_sketch(), encoding="utf-8")
    Path(__file__).with_name("drawing_area.svg").write_text(sketch(), encoding="utf-8")
    Path(__file__).with_name("calculation.md").write_text(doc, encoding="utf-8")
