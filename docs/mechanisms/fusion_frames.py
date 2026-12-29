"""Takes the pictures for the animations in this folder from the Fusion design Plotter_V2.

1. Open Plotter_V2 in Fusion and leave it read-only.
2. Fusion > Utilities > Scripts and Add-Ins: run this file. It writes to docs/mechanisms/frames.
3. Close the design WITHOUT saving: visibility and positions were changed.
4. Run make_gifs.py.
"""

import json
import math
import os

import adsk.core
import adsk.fusion

OUT = os.path.join(os.path.dirname(os.path.abspath(globals().get("__file__", "."))), "frames")
SIZE, FRAMES = (960, 720), 20
BAIL_AXIS = (46.5, 56.0)                                      # x, z of the paper bail (mm)
SPRING = ((22.3, 268.5, 50.6), (22.1, 268.5, 4.6))            # lever spring: on the lever, on the frame

# name: visible parts, joint, start, end (mm or degrees), eye, target, size of the view (mm), labels {text: (part, x, y of the text)}
SERIES = {
    "carriage": (
        ("carriage_assembly", "_Optical endstop"), "Wagen faehrt", -92, 110.1, (420, -330, 330), (-10, 128, 62), 290,
        {"Stepper motor": ("_6627T64_Stepper_Carriage", 200, 690), "Belt": ((-18, 90, 45), 520, 560), "Idler": ("Idler Pulley", 860, 330),
         "Carriage": ("+carriage:1", 330, 60), "Optical endstop X_MIN": ("_Optical endstop:1", 170, 300), "Optical endstop X_MAX": ("_Optical endstop:2", 760, 60),
         "Round rods": ((-7, 175, 45), 700, 480)}),
    "pen_lift": (
        ("lever_assembly", "carriage_assembly", "_paper_intake", "_Paper A4"), "Solenoid hebt Schieber", 0, 8.5, (420, 520, 190), (0, 195, 50), 175,
        {"Solenoid": ("_Solenoid_TAU0530:1", 560, 680), "Slider": ("solenoid_slider", 860, 560), "Lever": ("flat_steel_lever", 860, 200),
         "Flat steel": ((-10, 205, 62), 600, 110), "Pen holder": ("carriage_penholder_base", 440, 60), "Pen": ("_Pen", 90, 60)}),
    "clamping": (
        ("paper_bail_assembly", "antrieb_assembly", "_Paper A4"), "Umdrehung 44", 27.4, -1, (-420, 560, 230), (30, 175, 35), 190,
        {"Lever": ("paper_bail_lever", 160, 60), "Spring": ((22, 268.5, 25), 90, 640), "Roller": ("paper_bail_roll:1", 420, 60),
         "Fork": ("paper_bail_roll_fork:1", 560, 120), "Drive shaft": ("shaft_end_flange", 330, 690), "Sheet": ((-60, 150, 35), 760, 620)}),
    "paper_feed": (
        ("antrieb_assembly", "_Paper A4", "paper_bail_assembly", "paper_guide", "carriage_assembly"), "Blatt gleitet", 138.6, -125.4, (480, 520, 420), (10, 120, 30), 420,
        {"Stepper motor": ("_6627T64_Stepper_Welle", 90, 160), "Drive shaft": ("shaft_end_flange", 720, 690), "Paper bail with rollers": ("paper_bail_roll:1", 560, 60),
         "Paper guide": ("paper_guide_back", 860, 330), "Pen": ("_Pen", 330, 60)}),
}


def point(p):
    return adsk.core.Point3D.create(*(v / 10 for v in p))


def draw_spring(group, top, bottom):
    """The spring of the design does not stretch: draw it between its two screws."""
    turns, steps, r = 26, 12, 2.6
    axis = [b - a for a, b in zip(top, bottom)]
    length = math.sqrt(sum(v * v for v in axis))
    u = [v / length for v in axis]
    n = (0, 1, 0)
    w = (u[1] * n[2] - u[2] * n[1], u[2] * n[0] - u[0] * n[2], u[0] * n[1] - u[1] * n[0])
    xyz = [v / 10 for v in top]
    for i in range(turns * steps + 1):
        t = 4 + (length - 8) * i / (turns * steps)
        a = 2 * math.pi * i / steps
        xyz += [(top[k] + u[k] * t + r * (math.cos(a) * n[k] + math.sin(a) * w[k])) / 10 for k in range(3)]
    xyz += [v / 10 for v in bottom]
    lines = group.addLines(adsk.fusion.CustomGraphicsCoordinates.create(xyz), list(range(len(xyz) // 3)), True)
    lines.weight = 2.5
    lines.color = adsk.fusion.CustomGraphicsSolidColorEffect.create(adsk.core.Color.create(90, 90, 90, 255))


def series(name, frames=FRAMES, out=OUT):
    app = adsk.core.Application.get()
    doc = app.activeDocument
    assert doc.name.startswith("Plotter_V2") and doc.dataFile.isReadOnly, "open Plotter_V2 read-only"
    design = adsk.fusion.Design.cast(app.activeProduct)
    root = design.rootComponent
    visible, joint_name, start, end, eye, target, size, labels = SERIES[name]

    joint = next(j for c in design.allComponents for l in (c.asBuiltJoints, c.joints) for j in l if j.name == joint_name)
    if joint.parentComponent != root:
        joint = joint.createForAssemblyContext(next(o for o in root.allOccurrences if o.component == joint.parentComponent))
    assert joint.occurrenceOne and joint.occurrenceTwo, "joint without parts: moving it would crash Fusion"
    motion = joint.jointMotion
    turns = hasattr(motion, "rotationValue")

    def move(v):
        if turns:
            motion.rotationValue = math.radians(v)
        else:
            motion.slideValue = v / 10
        adsk.doEvents()

    rest = math.degrees(motion.rotationValue) if turns else motion.slideValue * 10
    bulbs = [(o, o.isLightBulbOn) for o in root.occurrences]
    for o, _ in bulbs:
        o.isLightBulbOn = o.isLightBulbOn and o.name.startswith(visible)
    for c in design.allComponents:
        c.isJointsFolderLightBulbOn = c.isConstructionFolderLightBulbOn = c.isOriginFolderLightBulbOn = c.isSketchFolderLightBulbOn = False
    design.activateRootComponent()
    app.userInterface.activeSelections.clear()

    view = app.activeViewport
    for _ in range(2):                                        # the first call only switches to the parallel view
        cam = view.camera
        cam.isSmoothTransition = False
        cam.cameraType = adsk.core.CameraTypes.OrthographicCameraType
        cam.eye, cam.target, cam.upVector, cam.viewExtents = point(eye), point(target), adsk.core.Vector3D.create(0, 0, 1), size / 10
        view.camera = cam
        view.refresh()
        adsk.doEvents()

    parts = {t: a if isinstance(a, tuple) else next(o for o in root.allOccurrences if a in o.fullPathName + ":") for t, (a, _, _) in labels.items()}
    spring = next(o for o in root.allOccurrences if "_Extension spring lever" in o.name) if name == "clamping" else None
    if spring:
        spring.isLightBulbOn = False
    os.makedirs(os.path.join(out, name), exist_ok=True)
    anchors = []
    for i in range(frames):
        value = start + (end - start) * (1 - math.cos(math.pi * i / (frames - 1))) / 2
        move(value)
        group = None
        if spring:
            a = math.radians(value - rest)                    # the lever turns with the joint
            x, z = SPRING[0][0] - BAIL_AXIS[0], SPRING[0][2] - BAIL_AXIS[1]
            top = (BAIL_AXIS[0] + x * math.cos(a) - z * math.sin(a), SPRING[0][1], BAIL_AXIS[1] + x * math.sin(a) + z * math.cos(a))
            group = root.customGraphicsGroups.add()
            draw_spring(group, top, SPRING[1])
        view.refresh()
        adsk.doEvents()
        view.saveAsImageFile(os.path.join(out, name, f"{i:02d}.png"), *SIZE)
        frame = {}
        for t, p in parts.items():
            if isinstance(p, tuple):
                frame[t] = p
            else:
                b = p.boundingBox
                frame[t] = [(u + v) * 5 for u, v in zip(b.minPoint.asArray(), b.maxPoint.asArray())]
        anchors.append(frame)
        if group:
            group.deleteMe()
    move(rest)
    if spring:
        spring.isLightBulbOn = True
    for o, on in bulbs:
        o.isLightBulbOn = on
    with open(os.path.join(out, name, "labels.json"), "w", encoding="utf-8") as f:
        json.dump({"eye": eye, "target": target, "size": size, "text": {t: (x, y) for t, (_, x, y) in labels.items()}, "anchors": anchors}, f)
    return f"{name}: {frames} pictures"


def run(_context):
    print([series(n) for n in SERIES])
