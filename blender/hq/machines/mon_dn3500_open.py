"""The Apollo 15-inch colour monitor taken apart in a service man's order: cover, neck board, yoke, tube, boards. The whole inside is an
ESTIMATE; what is known of it is in table 11-2 of the maker's manual. Sources: mon_dn3500.sources.md, "Inside"."""

import commodore as cbm
import geo
import openable as op
import pipeline as pl

from machines import mon_dn3500_case as case
from machines import mon_dn3500_dim as dim
from machines import mon_dn3500_inart as inart
from machines import mon_dn3500_inside as ins
from machines import mon_dn3500_layout as lay
from machines.h500_open import POSES, Pose, limits, way

STEPS = [
    "Turn the monitor sideways on its foot, then undo the four screws at the rear",
    "Draw the cover off backwards and set it down",
    "Take off the shield, then pull the neck board off the tube",
    "Loosen the clamp and slide the yoke off the neck",
    "Draw the tube back out of the front and stand it on its face",
    "Lift the degaussing coil off the tube, then take out the video board",
    "Lift out the power supply and the deflection board",
    "Take the small board of the controls out of the front",
]
B, S = (1024, 1024), (512, 512)
NAMES = {
    "foot": ("Foot", "The head turns and tilts on it.", S),
    "front": ("Front", "Holds the tube, the marks of the controls and the power light.", B),
    "chassis": ("Chassis with the sockets", "Three BNC sockets take red, green and blue; the green line carries the sync too.", B),
    "screws": ("Four screws", "They hold the cover.", None),
    "cover": ("Cover", "Its rear part is lower, where the tube is only a thin neck.", (2048, 2048)),
    "neck_shield": ("Shield", "Tin box that keeps the fast picture signals from disturbing radios.", None),
    "neck_board": ("Neck board", "Its three output stages drive the red, green and blue beams.", None),
    "yoke": ("Deflection yoke", "Its windings bend the three beams across and down the screen.", None),
    "tube": ("Colour picture tube", "16 inches across the glass, dots 0.31 mm apart. Never touch one: it holds a charge for days.", B),
    "screen": ("Picture", "The part of the glass that glows: 267 x 200 mm.", None),
    "degauss": ("Degaussing coil", "Clears stray magnetism from the tube at every start, so that the colours stay pure.", None),
    "video_board": ("Video board", "Takes the three signals from the sockets and splits the sync from the green one.", None),
    "supply": ("Power supply", "Makes the voltages of the monitor from 115 or 230 volts, less than 200 watts.", None),
    "deflection": ("Deflection board", "Draws 50,000 lines a second. Its flyback transformer also makes the high voltage for the tube.", None),
    "controls": ("Control board", "Brightness, contrast, power switch and light.", None),
}  # fmt: skip


def open_art(a):
    return inart.open_art(a)


REAR_UP, LEFT_UP = ((1, 0, 0), 90), ((0, 1, 0), 90)  # what looks to the rear, to the left, comes to look up
SIDEWAYS = 90  # the head turned on its foot, rear to the left: behind the desk is no room to draw the cover off


def squared(*turns):
    """The turn back from SIDEWAYS and then `turns`, as one: two turns about a point do not add up in the player."""
    m = geo.Matrix.Rotation(geo.math.radians(-SIDEWAYS), 3, "Z")
    for axis, deg in turns:
        m = geo.Matrix.Rotation(geo.math.radians(deg), 3, geo.Vector(axis)) @ m
    axis, angle = m.to_quaternion().to_axis_angle()
    return [(tuple(axis), geo.math.degrees(angle))]


def ways(box):
    head = POSES["front"] = Pose()
    head.r = geo.Matrix.Rotation(geo.math.radians(SIDEWAYS), 3, "Z")

    def w(n, step, a, b, first, to, turns=(), parent="front", **k):
        turns = squared(*turns) if parent == "front" and n != "cover" else turns
        return way(n, step, a, b, box[n], first, to, turns, parent=parent, **k)

    return {
        "foot": [], "front": [op.hinge(1, (0, 0, 0), (0, 0, 1), SIDEWAYS, (0, 0.5))], "chassis": [],
        "screws": w("screws", 1, 0.5, 1, [(0, 60, 0)], (410, -350), [REAR_UP], high=430),
        "cover": w("cover", 2, 0, 1, [(0, 372, 35.0)], (-640, 276), high=70),
        "neck_shield": w("neck_shield", 3, 0, 0.5, [(0, 60, 0)], (-490, -235), [REAR_UP], high=430),
        "neck_board": w("neck_board", 3, 0.5, 1, [(0, 40, 0)], (-350, -215), [REAR_UP], high=430),
        "yoke": w("yoke", 4, 0, 1, [(0, 180, 0)], (460, -130), [REAR_UP], high=430),
        "tube": w("tube", 5, 0, 1, [(0, 62, 0)], (400, 125), [REAR_UP], high=430, floor=8.6),
        "screen": [],
        "degauss": w("degauss", 6, 0, 0.5, [(0, 330, 0)], (-640, -45), [((0, 0, 1), 180)], high=430, parent="tube"),
        "video_board": w("video_board", 6, 0.5, 1, [(-30, 0, 0)], (-350, -70), [LEFT_UP], high=430),
        "supply": w("supply", 7, 0, 0.5, [(0, 0, 30)], (-360, 130), high=430),
        "deflection": w("deflection", 7, 0.5, 1, [(0, 0, 30)], (300, -130), high=430),
        "controls": w("controls", 8, 0, 1, [(0, 50, 0)], (0, -290), [((1, 0, 0), -90)], high=430),
    }  # fmt: skip


def leads():
    def lead(wires, r, a, b, reach, **more):
        return {"wires": wires, "r": r, "a": op.end(*a), "b": op.end(*b), "reach": reach} | more

    dx, dy, dz = lay.DEFL
    sx, sy, sz = lay.SUPP
    vx, vy, vz = lay.VIDEO
    nx, ny, nz = lay.NECK
    y0 = ins.YOKE[0]
    out = [
        lead(["#b52a2c", "#3a4a9c", "#d8c02c", "#2f8a4c"], 1.3, ("yoke", (0, y0 + 30, ins.CZ + 53), (0, 0.6, 1), (8, 0, 0)), ("deflection", (dx + 122, dy + 14, dz + 11), (0, 0, 1), (6.4, 0, 0)), [30, 40]),
        lead(["#b03a34"], 2.6, ("deflection", (dx + lay.FLYBACK[0] + 8, dy + lay.FLYBACK[1], dz + 61), (0, 0, 1), (1, 0, 0)), ("tube", (112, -66, ins.CZ + 69), (0.6, 0.5, 0.6), (1, 0, 0)), [30, 34]),
        lead(["#1d1d1f", "#1d1d1f"], 1.6, ("degauss", (-110, -98, ins.CZ - 108), (0, 1, 0), (5, 0, 0)), ("supply", (sx + 118, sy + 224, sz + 11), (0, 0, 1), (6.4, 0, 0)), [40, 40]),
        lead(["#c8c4b4", "#8a5a34", "#c8703a"], 1.0, ("controls", (lay.CTRL[0] + 84, -180, lay.CTRL[2] + 20), (0, -0.5, 1), (6.4, 0, 0)), ("deflection", (dx + 60, dy + 3, dz + 3), (0, -0.4, 1), (4, 0, 0)), [16, 24]),
        lead(["#b5803a", "#2a4a9c", "#3c8a44"], 1.5, ("chassis", (dim.INLET[0], 228.5, dim.INLET[1]), (0, -1, 0.3), (7, 0, 0)), ("supply", (sx + 96, sy + 224, sz + 11), (0, 0, 1), (6.4, 0, 0)), [16, 24]),
    ]  # fmt: skip
    for i, (c, tone) in enumerate((("R", "#b52a2c"), ("G", "#2f8a4c"), ("B", "#3a4a9c"))):
        y = 20 + 27 * i
        out.append(
            lead(
                [tone],
                1.7,
                ("chassis", (dim.BNC[c], dim.PANEL[1] - 2, dim.BNC_Z + 3), (0, -1, 0), (1, 0, 0)),
                ("video_board", (vx - 15, vy - 12, vz + y), (-1, 0, 0), (0, 0, 1)),
                [18, 24],
            )
        )
        out.append(
            lead(
                [tone],
                1.3,
                ("video_board", (vx - 5, vy - 132, vz + y), (-1, 0, 0), (0, 0, 1)),
                ("neck_board", (nx - 20 - 28 * i, ny + 10, nz + 95), (0, 0.5, 1), (1, 0, 0)),
                [20, 24],
            )
        )
    return out


def materials(m, a):
    return m | {
        "inside": pl.material("dnmon_inside", "#ffffff", 0.5, tex=f"{a}/dnmon_inside.png"),
        "zinc": pl.material("zinc", "#b9bab4", 0.42, 0.6),
        "dag": pl.material("dag", "#2b2c2d", 0.6),
        "shell": pl.material("shell", "#bdb299", 0.7),
    }


def open_kit(a, arts):
    from machines import mon_dn3500 as mon

    m = materials(mon.materials(a), a)
    shut = mon.parts(m, arts)
    for ob in shut["fill"]:
        geo.bpy.data.objects.remove(ob)
    # the head turns on the foot with its tray; the dark strip of the seam stays at the front
    seam = [ob for ob in shut["cover"] if ob.name.startswith("seam")]
    objs = {
        "foot": shut["foot"], "front": shut["front"] + shut["tray"] + seam, "chassis": ins.chassis(m) + shut["panel"], "screws": shut["screws"],
        "cover": [ob for ob in shut["cover"] if ob not in seam], "neck_shield": ins.shield(m), "neck_board": ins.neck(m, arts), "yoke": ins.yoke(m, arts),
        "tube": ins.tube(m, arts) + shut["border"], "screen": shut["glass"], "degauss": ins.degauss(m, arts), "video_board": ins.video(m, arts), "supply": ins.supply(m, arts),
        "deflection": ins.deflection(m, arts), "controls": ins.controls(m, arts),
    }  # fmt: skip
    geo.one_surface([*shut["glass"], *shut["border"]])
    for n, obs in objs.items():
        if n != "screen":
            cbm.swatch(obs, arts["swatch"], m["print"])
    move = ways({n: limits(obs) for n, obs in objs.items()})
    parts = [
        op.Part(
            n,
            title,
            objs[n],
            move[n],
            {"foot": None, "front": None, "screen": "tube", "degauss": "tube"}.get(n, "front"),
            ao=ao,
            note=note,
        )
        for n, (title, note, ao) in NAMES.items()
    ]
    return {"parts": parts, "steps": STEPS, "replaces": ["monitor"], "at": mon.AT, "cables": leads()}


__all__ = ["case", "open_art", "open_kit"]
