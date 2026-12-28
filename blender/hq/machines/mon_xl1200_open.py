"""The Symbolics console display PE36-PCONS taken apart from the rear, as the photos show it: four screws, then the back slides out with the
boards on its L-shaped chassis. The steps after that are estimates. Sources: mon_xl1200.sources.md, "Inside"."""

import commodore as cbm
import geo
import openable as op
import pipeline as pl

from machines import mon_xl1200_case as case
from machines import mon_xl1200_inart as inart
from machines import mon_xl1200_inside as ins
from machines import mon_xl1200_layout as lay
from machines.h500_open import limits, way

STEPS = [
    "Raise the flap over the sockets and undo the four screws at the back",
    "Slide out the back; the boards come with it on their chassis",
    "Pull the video amplifier off the neck of the tube",
    "Unscrew the brass sheet, then take off the power supply",
    "Take off the deflection board",
    "Lift the console controller out of its tray",
    "Slide the yoke off the neck, then draw the front of the head forward with the tube",
    "Lift the front off the tube",
]
OUT = 420.0  # how far the back slides
B, S = (1024, 1024), (512, 512)
NAMES = {
    "shell": ("Case", "The head tilts in front of the upright part. Slots in the foot let in the air.", (2048, 2048)),
    "flap": ("Flap", "Covers the sockets for keyboard, mouse and headphones.", S),
    "screws": ("Four screws", "They hold the back.", None),
    "back": ("Back and chassis", "Carries every board but one. The mains inlet, the switch and the sockets are in it.", (2048, 2048)),
    "amplifier": ("Video amplifier", "Drives the electron gun; the board sits right on the neck.", None),
    "guard": ("Brass sheet", "An earthed shield over the sockets.", None),
    "supply": ("Power supply", "Made by Todd Products, 200 watts at the input.", S),
    "deflection": ("Deflection board", "Moves the beam across and down the screen. Its white pots set the size, place and focus of the picture.", None),
    "controller": ("Console controller", "Takes the picture, sound, keys and mouse of the Lisp machine over one cable. It has its own processor and a loudspeaker.", None),
    "yoke": ("Deflection yoke", "Its copper windings bend the beam.", None),
    "front": ("Front of the head", "Paint over moulded plastic.", B),
    "tube": ("Picture tube", "19 inches, black and white. Never touch one: it holds a charge for days.", B),
    "screen": ("Picture", "The part of the glass that glows: white, 1024 by 846 dots.", None),
    "high_voltage": ("High-voltage supply", "Feeds the tube through the red lead.", S),
}  # fmt: skip


def open_art(a):
    return inart.open_art(a)


UP, DOWN, REST = ((1, 0, 0), -90), ((1, 0, 0), 90), -3.0


def ways(box):
    def w(n, step, a, b, first, to, turns=(), slid=OUT, **k):
        """`to` is a place on the table; what has come out with the back starts from there."""
        y = to[1] - (slid if step > 2 else 0)
        head = [op.move(2, (0, slid, 0))] if slid else []
        return head + way(n, step, a, b, box[n], first, (to[0], y), turns, floor=REST, **k)

    y, z = case.PIVOT
    return {
        "shell": [],
        "high_voltage": [],
        "flap": [op.hinge(1, (0, y, z), (1, 0, 0), -90, (0, 0.4))],
        "screws": w("screws", 1, 0.4, 1, [(0, 60, 0)], (0, 900), [DOWN], slid=0, high=300),
        "back": [op.move(2, (0, OUT, 0))],
        "amplifier": w("amplifier", 3, 0, 1, [(0, 60, 0)], (330, 40), [DOWN], slid=0, high=470),
        "guard": w("guard", 4, 0, 0.42, [(0, -60, 0)], (570, 470), [UP], high=470),
        "supply": w("supply", 4, 0.42, 1, [(0, -40, 0)], (-390, 560), [UP], high=470),
        "deflection": w("deflection", 5, 0, 1, [(0, -40, 0)], (370, 560), [UP], high=470),
        "controller": w("controller", 6, 0, 1, [(0, -75, 3)], (-540, 200), high=480),
        "yoke": w("yoke", 7, 0, 0.45, [(0, 90, 0)], (330, 200), [DOWN], slid=0, high=470),
        "tube": [op.move(7, (0, -430, 0), (0.5, 0.9)), op.move(7, (0, 0, REST - case.Z0), (0.9, 1))],
        "front": [
            op.move(7, (0, -430, 0), (0.5, 0.9)),
            op.move(7, (0, 0, REST - case.Z0), (0.9, 1)),
            op.move(8, (0, -120, 0), (0, 0.35)),
            op.move(8, (560, 0, 0), (0.35, 1)),
        ],
        "screen": [],
    }


def leads():
    def lead(wires, r, a, b, reach, **more):
        return {"wires": wires, "r": r, "a": op.end(*a), "b": op.end(*b), "reach": reach} | more

    nx, ny, nz = lay.NECK
    dx, dy, dz = lay.DEFL
    sx, sy, sz = lay.SUPP
    defl, supp = lay.deflection(), lay.supply()
    j2, j4 = defl.mm(1638, 620), defl.mm(1490, 728)
    j5 = supp.mm(200, 1225)
    cx, cy, cz = lay.CTRL
    return [
        lead(["#d8c02c", "#1d1d1f", "#b52a2c", "#3a4a9c", "#7a3f96", "#c8703a"], 1.2, ("amplifier", (nx - 14, ny - 26, nz + 88), (0, -0.6, 0.6), (3.4, 0, 0)), ("deflection", (dx + j2[0], dy - 15, dz + j2[1]), (0, -1, 0), (0, 0, 3.4)), [50, 40]),
        lead(["#1d1d1f"], 2.2, ("amplifier", (nx - 58, ny - 10, nz + 42), (0, -0.4, -1), (1, 0, 0)), ("controller", (cx + 172, cy + 244, cz + 9), (0, -0.6, 1), (1, 0, 0)), [40, 60]),
        lead(["#b52a2c", "#3a4a9c", "#d8c02c", "#2f8a4c"], 1.4, ("yoke", (0, 262, ins.CZ - 50), (0, 0.3, -1), (3, 0, 0)), ("deflection", (dx + j4[0], dy - 11, dz + j4[1]), (0, -1, 0), (6.4, 0, 0)), [50, 40]),
        lead(["#dcd8c8"] * 15, 0.9, ("supply", (sx + j5[0], sy - 13, sz + j5[1]), (0, -1, 0), (0, 0, 3.96)), ("controller", (cx + 28, cy + 249, cz + 11), (0, -0.5, 1), (3.96, 0, 0)), [40, 40]),
        lead(["#4c8a4a"], 1.6, ("guard", (-41, 261.6, 136), (0, -1, 0.4), (1, 0, 0)), ("supply", (sx + 160, sy - 3, sz + 150), (0, -1, 0), (1, 0, 0)), [30, 40]),
        lead(["#c0505c"], 2.6, ("high_voltage", (-176, 219, 337), (0, 0.2, -1), (1, 0, 0)), ("tube", (-103, 122, ins.CZ + 89), (-0.6, 0.6, 0.6), (1, 0, 0)), [40, 40]),
    ]  # fmt: skip


def materials(m, a):
    m |= {
        "inside": pl.material("xlmon_inside", "#ffffff", 0.5, tex=f"{a}/xlmon_inside.png"),
        "white": pl.material("lining", "#d9d8d2", 0.5),
        "zinc": pl.material("zinc", "#b4b6b2", 0.4, 0.7),
        "brass": pl.material("brass", "#b39a5c", 0.38, 0.75),
        "chromate": pl.material("chromate", "#c9c08a", 0.42, 0.5),
        "dag": pl.material("dag", "#2b2d2c", 0.7),
        "shell": pl.material("shell", "#4b4a47", 0.75),
    }
    return m


def open_kit(a, arts):
    from machines import mon_xl1200 as mac

    m = materials(mac.materials(a), a)
    shut = mac.parts(m, arts)
    objs = {n: [] for n in NAMES}
    border = [ob for ob in shut["head"] if ob.name.startswith("tube_edge")]
    for ob in shut["head"]:
        if ob not in border:
            objs["front" if ob.name.startswith(("bezel", "word")) else "shell"].append(ob)
    for ob in shut["body"]:
        objs["controller" if ob.name.startswith("jack") else "shell"].append(ob)
    objs["shell"] += ins.lining(m)
    objs["flap"], objs["screws"] = shut["flap"], shut["screws"]
    objs["back"] = shut["cover"] + ins.chassis(m, arts)
    objs["amplifier"], objs["yoke"] = ins.amplifier(m, arts), ins.yoke(m, arts)
    objs["guard"], objs["supply"] = ins.guard(m, arts), ins.supply(m, arts)
    objs["deflection"] = ins.deflection(m, arts)
    objs["controller"] += ins.controller(m, arts)
    objs["high_voltage"] = ins.high_voltage(m, arts)
    objs["tube"] = ins.tube(m, arts) + border
    objs["screen"] = shut["glass"]
    geo.one_surface([*objs["screen"], *border])
    gone = [ob for n in objs for ob in objs[n] if ob.name.startswith("fill_")]
    for n in objs:
        objs[n] = [ob for ob in objs[n] if ob not in gone]
    for ob in gone:
        geo.bpy.data.objects.remove(ob)
    for n, obs in objs.items():
        if n != "screen":
            cbm.swatch(obs, arts["swatch"], m["print"])
    move = ways({n: limits(obs) for n, obs in objs.items()})
    parts = [
        op.Part(n, title, objs[n], move[n], {"screen": "tube", "high_voltage": "shell"}.get(n), ao=ao, note=note)
        for n, (title, note, ao) in NAMES.items()
    ]
    return {"parts": parts, "steps": STEPS, "replaces": ["monitor"], "at": mac.AT, "cables": leads()}
