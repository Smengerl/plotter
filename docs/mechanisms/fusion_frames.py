"""Takes the pictures for the animations in this folder from the Fusion design Plotter_V2.

1. Open Plotter_V2 in Fusion and leave it read-only.
2. Fusion > Utilities > Scripts and Add-Ins: run this file. It writes to docs/mechanisms/frames.
3. Close the design WITHOUT saving: visibility and positions were changed.
4. Run make_gifs.py.

All lengths in mm, seen in the coordinates of the design: x towards the user, y along the carriage, z up.
"""

import json
import math
import os

import adsk.core
import adsk.fusion

OUT = os.path.join(os.path.dirname(os.path.abspath(globals().get("__file__", "."))), "frames")
SIZE = (960, 720)

# Paper bail, measured in the design as drawn (x, z)
DRAWN, CLOSED, OPEN = 27.4, 31.0, -1.0      # degrees of the joint "Umdrehung 44"
BAIL, FORK, ROLLER = (46.5, 56.0), (47.07, 42.51), (25.04, 42.59)
FORK_SCREW, HOLDER_SCREW = (59.05, 43.01), (58.13, 65.0)      # roller spring
LEVER_SCREW, FRAME_SCREW = (22.3, 50.6), (22.1, 4.6)          # lever spring
FORK_TURN = 15.0                            # travel of the fork to both sides
# Pen lift: middle of the flat steel, pivot of the pen holder (x, z), stroke of the solenoid, turn of the flat steel
STEEL, HOLDER, LIFT_STROKE, STEEL_REST, STEEL_UP = (-12.1, 61.0), (-24.13, 60.5), 6.0, -3.8, 18.27
PRESS = (60.0, 67.0)                        # where the hands press on both levers
# Carriage: axes of the pulleys and the strand of the belt that is clamped
MOTOR, IDLER, STRAND = (-24.1, -23.3), (-24.1, 256.5), 40 / (2 * math.pi)

# name: visible parts, eye, target, size of the view, labels {text: (part or point, x, y of the text)}
SERIES = {
    "carriage": (
        ("carriage_assembly", "_Optical endstop", "_Paper A4", "_paper_intake"), (420, -330, 330), (-10, 128, 62), 290,
        {"Stepper motor": ("_6627T64_Stepper_Carriage", 200, 690), "Pulley": ("Timing Belt Pulley", 90, 400), "Belt": ((-18, 35, 45), 470, 660), "Idler": ("Idler Pulley", 860, 330),
         "Carriage": ("+carriage:1", 330, 60), "Optical endstop X_MIN": ("_Optical endstop:1", 170, 300), "Optical endstop X_MAX": ("_Optical endstop:2", 760, 60),
         "Round rods": ((-7, 22, 45), 760, 560)}),
    "pen_lift": (
        ("lever_assembly", "carriage_assembly", "_paper_intake", "_Paper A4"), (420, 520, 190), (0, 195, 50), 175,
        {"Solenoid": ("_Solenoid_TAU0530:1", 560, 680), "Slider": ("solenoid_slider", 860, 560), "Lever": ("flat_steel_lever", 860, 200),
         "Flat steel": ((-10, 205, 62), 600, 110), "Pen holder": ("carriage_penholder_base", 440, 60), "Pen": ("_Pen", 90, 60)}),
    "clamping": (
        ("paper_bail_assembly", "antrieb_assembly", "_Paper A4"), (-190, 600, 130), (30, 180, 54), 150,
        {"Lever": ("paper_bail_lever", 90, 90), "Lever spring": ((22, 268.5, 25), 130, 560), "Roller": ("paper_bail_roll:1", 420, 70),
         "Drive shaft": ("shaft_end_flange", 520, 600), "Sheet": ((-20, 190, 35), 800, 470)}),
    # the same movement from the side, without the parts in front of the roller
    "clamping_side": (
        ("paper_bail_assembly", "antrieb_assembly", "_Paper A4"), (40, 640, 46), (40, 197, 46), 78,
        {"Roller spring": ("spring", 110, 260), "Fork": ("paper_bail_roll_fork:1", 400, 560), "Roller": ("paper_bail_roll:1", 830, 260),
         "Drive shaft": ((24.5, 200, 28.2), 800, 560), "Sheet": ((3, 200, 35), 880, 400), "Paper bail": ("rod", 640, 170)}),
    "paper_feed": (
        ("antrieb_assembly", "_Paper A4", "paper_bail_assembly", "paper_guide", "carriage_assembly"), (480, 520, 420), (10, 120, 30), 420,
        {"Stepper motor": ("_6627T64_Stepper_Welle", 90, 160), "Drive shaft": ("shaft_end_flange", 720, 690), "Paper bail with rollers": ("paper_bail_roll:1", 560, 60),
         "Paper guide": ("paper_guide_back", 860, 330), "Pen": ("_Pen", 330, 60)}),
}


def ease(a, b, n):
    """n values from a to b, slow at both ends."""
    return [a + (b - a) * (1 - math.cos(math.pi * i / (n - 1))) / 2 for i in range(n)]


def turned(p, centre, degrees):
    """Turn a point (x, z) about a centre, anticlockwise with x to the right and z up."""
    a, x, z = math.radians(degrees), p[0] - centre[0], p[1] - centre[1]
    return centre[0] + x * math.cos(a) - z * math.sin(a), centre[1] + x * math.sin(a) + z * math.cos(a)


def fork_turn(bail):
    """The roller spring presses the roller on the paper until the fork reaches its stop. Returns the turn of the fork in its holder."""
    pivot, roller = turned(FORK, BAIL, bail), turned(ROLLER, BAIL, bail)
    low, high = -FORK_TURN, FORK_TURN           # a larger turn lowers the roller
    if turned(roller, pivot, high)[1] > ROLLER[1]:
        return high                             # at the stop, the roller is in the air
    for _ in range(40):
        mid = (low + high) / 2
        low, high = (low, mid) if turned(roller, pivot, mid)[1] < ROLLER[1] else (mid, high)
    return high


def holder_turn(stroke):
    """The flat steel lifts the pen holder with its front upper edge, after it has closed the gap."""
    edge = turned((STEEL[0] + 7.5, STEEL[1] + 1), STEEL, STEEL_REST + (STEEL_UP - STEEL_REST) * stroke / LIFT_STROKE)
    x, z = edge[0] - HOLDER[0], edge[1] - HOLDER[1]
    return max(0.0, math.degrees(math.atan2(z, x) - math.asin(1.5 / math.hypot(x, z))))


def lift_off():
    """Turn of the paper bail at which the rollers leave the paper."""
    return next(j / 10 for j in range(int(CLOSED * 10), int(OPEN * 10), -1) if fork_turn(j / 10 - DRAWN) >= FORK_TURN)


def point(x, y, z):
    return adsk.core.Point3D.create(x / 10, y / 10, z / 10)


def rotation(degrees, centre, axis):
    m = adsk.core.Matrix3D.create()
    m.setToRotation(math.radians(degrees), adsk.core.Vector3D.create(*axis), centre)
    return m


def draw_spring(root, top, bottom, y, r):
    """The springs of the design do not stretch: draw them between their screws, given as (x, z)."""
    group = root.customGraphicsGroups.add()
    turns, steps = 26, 12
    dx, dz = bottom[0] - top[0], bottom[1] - top[1]
    length = math.hypot(dx, dz)
    ux, uz = dx / length, dz / length
    xyz = [top[0] / 10, y / 10, top[1] / 10]
    for i in range(turns * steps + 1):
        t, a = 3 + (length - 6) * i / (turns * steps), 2 * math.pi * i / steps
        side = r * math.sin(a)
        xyz += [(top[0] + ux * t - uz * side) / 10, (y + r * math.cos(a)) / 10, (top[1] + uz * t + ux * side) / 10]
    xyz += [bottom[0] / 10, y / 10, bottom[1] / 10]
    lines = group.addLines(adsk.fusion.CustomGraphicsCoordinates.create(xyz), list(range(len(xyz) // 3)), True)
    lines.weight = 2.5
    lines.color = adsk.fusion.CustomGraphicsSolidColorEffect.create(adsk.core.Color.create(90, 90, 90, 255))
    return group


class Design:
    def __init__(self):
        self.app = adsk.core.Application.get()
        doc = self.app.activeDocument
        assert doc.name.startswith("Plotter_V2") and doc.dataFile.isReadOnly, "open Plotter_V2 read-only"
        self.design = adsk.fusion.Design.cast(self.app.activeProduct)
        self.root = self.design.rootComponent
        self.all = list(self.root.allOccurrences)
        self.start, self.driven = {}, []

    def part(self, text):
        return next(o for o in self.all if text in o.fullPathName)

    def joint(self, name):
        joint = next(j for c in self.design.allComponents for l in (c.asBuiltJoints, c.joints) for j in l if j.name == name)
        if joint.parentComponent != self.root:
            joint = joint.createForAssemblyContext(next(o for o in self.all if o.component == joint.parentComponent))
        assert joint.occurrenceOne and joint.occurrenceTwo, "joint without parts: moving it would crash Fusion"
        self.driven.append((joint.jointMotion, joint.jointMotion.slideValue))
        return joint.jointMotion

    def place(self, moves):
        """Move parts from their drawn position, whatever their joints say: [(part, matrix)]."""
        parts, matrices = [], []
        for o, m in moves:
            first = self.start.setdefault(o.fullPathName, o.transform2)
            t = first.copy()
            t.transformBy(m)
            parts.append(o)
            matrices.append(t)
        assert self.root.transformOccurrences(parts, matrices, True)


def poses(d, name, frames):
    """Yields for every picture: function that sets it, extra information for make_gifs.py."""
    if name == "carriage":
        motion, wheels = d.joint("Wagen faehrt"), [(d.part("Timing Belt Pulley"), MOTOR), (d.part("Idler Pulley"), IDLER)]
        stepper = d.part("_6627T64_Stepper_Carriage")
        shaft = next(b for b in stepper.bRepBodies if b.name == "Körper15")
        copy = adsk.fusion.TemporaryBRepManager.get().copy(shaft)
        shaft.isLightBulbOn = False
        for y in ease(-92, 110.1, frames):
            def pose(y=y):
                motion.slideValue = y / 10
                adsk.doEvents()
                turn = math.degrees(y / STRAND)
                d.place([(o, rotation(turn, point(*c, 0), (0, 0, 1))) for o, c in wheels])
                group = d.root.customGraphicsGroups.add()
                body = group.addBRepBody(copy)
                body.transform = rotation(turn, point(*MOTOR, 0), (0, 0, 1))
                body.color = adsk.fusion.CustomGraphicsSolidColorEffect.create(adsk.core.Color.create(170, 170, 165, 255))
                a = math.radians(turn)             # mark on the pulley, shows that it turns
                mark = group.addLines(adsk.fusion.CustomGraphicsCoordinates.create(
                    [v / 10 for k in (3, 7.4) for v in (MOTOR[0] + k * math.cos(a), MOTOR[1] + k * math.sin(a), 56.3)]), [0, 1], True)
                mark.weight = 7
                mark.color = adsk.fusion.CustomGraphicsSolidColorEffect.create(adsk.core.Color.create(255, 140, 0, 255))
                return [group]
            yield pose, {}
    elif name == "pen_lift":
        motion = d.joint("Solenoid hebt Schieber")
        holder = [d.part(n) for n in ("carriage_penholder_base", "carriage_penholder_connector_screw", "_Pen:", "carriage_assembly:1+Innensechskantschraube DIN EN ISO 4762 - M3 x 16")]
        for v in ease(0, LIFT_STROKE, frames):
            def pose(v=v):
                motion.slideValue = v / 10
                adsk.doEvents()
                # the motion link lifts the holder from the start, really there is a gap first
                d.place([(o, rotation(-holder_turn(v), point(HOLDER[0], 0, HOLDER[1]), (0, 1, 0))) for o in holder])
                return []
            yield pose, {}
    elif name == "paper_feed":
        motion = d.joint("Blatt gleitet")
        for v in ease(138.6, -125.4, frames):
            def pose(v=v):
                motion.slideValue = v / 10
                return []
            yield pose, {}
    elif name.startswith("clamping"):
        side = name == "clamping_side"
        bail, forks = [], []
        for o in d.all:
            if side and "antrieb_assembly:1+" in o.fullPathName and "_shaft" not in o.name:
                o.isLightBulbOn = False
            if "paper_bail_assembly:1+" not in o.fullPathName or not o.bRepBodies.count:
                continue
            b = o.boundingBox
            x, y, z = ((u + v) * 5 for u, v in zip(b.minPoint.asArray(), b.maxPoint.asArray()))
            if "_Extension spring" in o.name or side and (y > 212 or y < 150 and "flange" not in o.name or "lever" in o.name or "pusher" in o.name):
                o.isLightBulbOn = False
            elif math.hypot(x - FRAME_SCREW[0], z - FRAME_SCREW[1]) < 3:
                pass                            # this screw sits in the frame
            elif "roll_fork" in o.name or min(math.hypot(x - c[0], z - c[1]) for c in (ROLLER, FORK_SCREW)) < 1:
                forks.append(o)
            else:
                bail.append(o)
        off = lift_off()
        first = max(3, frames * 3 // 5)
        steps = ease(CLOSED, off, first) + ease(off, OPEN, frames - first + 1)[1:]
        axis = point(BAIL[0], 0, BAIL[1])
        for i, v in enumerate(steps):
            def pose(v=v):
                a = v - DRAWN
                f = fork_turn(a)
                pivot = turned(FORK, BAIL, a)
                whole = rotation(-a, axis, (0, 1, 0))
                fork = whole.copy()
                fork.transformBy(rotation(-f, point(pivot[0], 0, pivot[1]), (0, 1, 0)))
                d.place([(o, whole) for o in bail] + [(o, fork) for o in forks])
                screw = turned(turned(FORK_SCREW, BAIL, a), pivot, f)
                holder = turned(HOLDER_SCREW, BAIL, a)
                return [draw_spring(d.root, holder, screw, y, 2.0) for y in (65, 197)] + [] if side else \
                    [draw_spring(d.root, holder, screw, y, 2.0) for y in (65, 197)] + \
                    [draw_spring(d.root, turned(LEVER_SCREW, BAIL, a), FRAME_SCREW, 268.5, 2.7)]
            a = v - DRAWN
            hand = turned(PRESS, BAIL, a)
            holder, screw = turned(HOLDER_SCREW, BAIL, a), turned(turned(FORK_SCREW, BAIL, a), turned(FORK, BAIL, a), fork_turn(a))
            yield pose, {
                "spring": [(holder[0] + screw[0]) / 2, 197, (holder[1] + screw[1]) / 2],
                "arrows": [[hand[0], y, hand[1]] for y in (245, 16)] if i and not side else [],
                "rod": [BAIL[0], 210, BAIL[1]],
                "pause": i in (0, first - 1, len(steps) - 1),
                "caption": "At rest: the rollers clamp the sheet on the drive shaft" if i == 0 else
                           "Press both levers: the forks give way, the rollers stay on the sheet" if i < first else
                           "Forks at their stop: now the rollers lift, the sheet is free"}


def series(name, frames=None, out=OUT):
    d = Design()
    visible, eye, target, size, labels = SERIES[name]
    frames = frames or {"carriage": 48, "paper_feed": 48, "clamping": 32, "clamping_side": 32}.get(name, 20)
    shown = [(o, o.isLightBulbOn) for o in list(d.root.occurrences) + d.all]
    for o in d.root.occurrences:
        o.isLightBulbOn = o.isLightBulbOn and o.name.startswith(visible)
    for c in d.design.allComponents:
        c.isJointsFolderLightBulbOn = c.isConstructionFolderLightBulbOn = c.isOriginFolderLightBulbOn = c.isSketchFolderLightBulbOn = False
    d.design.activateRootComponent()
    d.app.userInterface.activeSelections.clear()

    view = d.app.activeViewport
    for _ in range(2):                          # the first call only switches to the parallel view
        cam = view.camera
        cam.isSmoothTransition = False
        cam.cameraType = adsk.core.CameraTypes.OrthographicCameraType
        cam.eye, cam.target, cam.upVector, cam.viewExtents = point(*eye), point(*target), adsk.core.Vector3D.create(0, 0, 1), size / 10
        view.camera = cam
        view.refresh()
        adsk.doEvents()

    folder = os.path.join(out, name)
    os.makedirs(folder, exist_ok=True)
    parts = {t: d.part(a) if isinstance(a, str) and a not in ("spring", "rod") else a for t, (a, _, _) in labels.items()}
    info = []
    for i, (pose, extra) in enumerate(poses(d, name, frames)):
        drawn = pose()
        view.refresh()
        adsk.doEvents()
        view.saveAsImageFile(os.path.join(folder, f"{i:02d}.png"), *SIZE)
        anchors = {}
        for t, p in parts.items():
            if p in ("spring", "rod"):
                anchors[t] = extra[p]
            elif isinstance(p, tuple):
                anchors[t] = p
            else:
                b = p.boundingBox
                anchors[t] = [(u + v) * 5 for u, v in zip(b.minPoint.asArray(), b.maxPoint.asArray())]
        info.append({"anchors": anchors, **extra})
        for g in drawn:
            g.deleteMe()
    for motion, value in d.driven:              # back to the drawn state for the next series
        motion.slideValue = value
        adsk.doEvents()
    if d.start:
        d.root.transformOccurrences([d.part(n) for n in d.start], list(d.start.values()), True)
    for o, on in shown:
        o.isLightBulbOn = on
    for o in d.all:
        if "_6627T64_Stepper_Carriage" in o.name:
            next(b for b in o.bRepBodies if b.name == "Körper15").isLightBulbOn = True
    with open(os.path.join(folder, "labels.json"), "w", encoding="utf-8") as f:
        json.dump({"eye": eye, "target": target, "size": size, "text": {t: (x, y) for t, (_, x, y) in labels.items()}, "frames": info}, f)
    return f"{name}: {len(info)} pictures"


def run(_context):
    print([series(n) for n in SERIES])
