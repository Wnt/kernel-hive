"""Canon LBP-CX (1984), the 300 dpi laser printer that PERQ Systems' software drove over a 37-way cable. A table machine beside the PERQ 1.

Origin under the middle of the case at the height of its feet, front -Y, millimetres. 475 wide, 415 deep, 290 high without trays and cords.
Measures: layout.py; what they rest on: sources.md.

The paper for a live printout is the node `paper`: one sheet of US Letter, face up in the print tray. The leading edge of a page, its top, comes
out first and lies nearest to the visitor, so a page reads from behind the printer: u = 0 (left edge of the text) is at +X, the top edge at the front.
spec.json gives `paper_out`: the line where the sheet comes out under the lip of the front panel.

Parts that work: right door (`door_cartridge`, the way of the EP cartridge), cassette (`tray_paper`), five lamps. The real machine is first swung open at
its hinge (upper body, 32 degrees); the lamps sit on that upper body, and a lamp cannot ride on an opening part, so this step is in the opened model only.
"""

import math

import geo
import pipeline as pl
from machines import paint
from machines.lbpcx import art as lbpcx_art
from machines.lbpcx import case
from machines.lbpcx import feed
from machines.lbpcx import layout as lay
from machines.lbpcx import open as opened


def open_art(a):
    return opened.open_art(a)


def open_kit(a, arts):
    m, p = pieces(a, arts)
    p["top"] += [lens for lens, _, _ in case.lamps(m).values()]
    return opened.kit(a, arts, p | {"paper": [feed.sheet(m)]})


def art(a):
    return lbpcx_art.artwork(a)


def materials(a):
    g = {"grain": a}
    m = {
        "case": pl.material("case", "#d6d0c2", 0.55, normal=0.4, **g),
        "dark": pl.material("dark", "#2f2c2a", 0.55, normal=0.4, **g),
        "steel": pl.material("steel", "#b9bab8", 0.35, 0.9),
        "pins": pl.material("pins", "#c8a050", 0.35, 0.9),
        "sheet": pl.material("sheet", "#ffffff", 0.5, tex=f"{a}/cx_print.png"),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/cx_decals.png", blend=True),
        "paper": pl.material("paper", "#ffffff", 0.8, tex=f"{a}/cx_paper.png"),
        "lens": pl.material("lens", "#3b3836", 0.25),
        "lens2": pl.material("lens2", "#a39c8c", 0.35),
        "bay": pl.material("bay", "#1b1a19", 0.75),
    }
    m["print"] = m["sheet"]
    return m


def fills(m):
    """Stand-ins for the inside: they close the openings, the opened model leaves them out."""
    x0, x1, y0, y1, z0, z1 = lay.BAY
    out = []

    def block(ax, bx, ay, by, az, bz, mat="bay"):
        out.append(geo.box("fill_core", (bx - ax, by - ay, bz - az), ((ax + bx) / 2, (ay + by) / 2, az), m[mat], 0))

    for q in (
        (x0 - 2, x0, y0, y1, z0, z1),
        (x0, x1, y0 - 2, y0, z0, z1),
        (x0, x1, y1, y1 + 2, z0, z1),
        (x0, x1, y0, y1, z0 - 2, z0),
        (x0, x1, y0, y1, z1, z1 + 1.5),
    ):
        block(*q)  # room of the cartridge
    block(-231, x0 - 8, -186, 173, 119, 212)
    block(-231, 228, 173, 203, 169, 212)
    block(x0 - 8, 216, -186, y0 - 3, 119, 212)
    block(x0 - 8, 228, y1 + 3, 173, 137, 212)
    block(-231, 231, -193, 200, 214.5, 247)
    block(-220, 220, -119, 198, 247, 279)
    block(-219, 219, -140, 166, 78, 114.8)  # under the upper body, behind the sheet's tail
    x0, x1 = lay.CASS[0] - 3, lay.CASS[1] + 3
    for q in (
        (x0 - 2, x0, -164, 121, 9, 76),
        (x1, x1 + 2, -164, 121, 9, 76),
        (x0, x1, 120, 122, 9, 76),
        (x0, x1, -164, 121, 76, 77.5),
    ):
        block(*q)  # well of the cassette
    a, b, c, d = lay.IO
    block(-204, -200, -90, 125, 40, 114)
    block(-214, -212, lay.SLATS[0] - 4, lay.SLATS[1] + 4, 70, 98)
    block(214, 217, -132, 142, 34, 78)
    block(x0 - 2, 219, 145, 160, 78, 118)
    return out


def pieces(a, arts):
    """The closed machine, sorted by the parts it comes apart into."""
    m = materials(a)
    return m, {
        "top": case.top(m, arts), "front": case.front(m), "left": case.left(m, arts), "right": case.right(m), "door": case.door(m),
        "rear": case.rear(m, arts), "pedestal": [*case.pedestal(m, arts), *case.interface(m, arts)], "bar": feed.front_bar(m, arts), "tray": feed.print_tray(m, arts),
        "manual": feed.manual_tray(m, arts), "cassette": feed.cassette(m, arts), "cartridge": feed.cartridge(m, arts),
        "cord": feed.power_cord(m), "video": feed.video_cable(m),
    }  # fmt: skip


def far(m):
    def box(x0, x1, y0, y1, z0, z1, mat):
        return geo.box("f", (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), m[mat], 0)

    w = lay.HX
    side = [
        (-207, 128),
        (-198, lay.LIP),
        (-190, lay.SIDE),
        (lay.REARLOW, lay.SIDE),
        (lay.REARLOW, lay.REAR),
        (lay.B, lay.CUT),
        (lay.B, 254),
        (-198, 254),
        (lay.F, lay.SEAM),
    ]
    out = [geo.prism("f", side, "x", -w, w, m["case"])]
    lid = [
        [(-230, -142, 254.5), (230, -142, 254.5), (230, 207, 254.5), (-230, 207, 254.5)],
        [(-224, -127, 290), (224, -127, 290), (224, 205, 290), (-224, 205, 290)],
    ]
    out.append(geo.hull("f", *lid, m["case"]))
    out.append(box(-227, -96, -182, 172, 18, 116, "case"))
    out += [
        box(171, 227, -182, 172, 18, 79, "case"),
        box(-96, 171, -150, 172, 18, 110, "case"),
        box(-212, 212, -166, 156, 0.5, 18, "case"),
        box(216, 227, -182, 172, 79, 116, "case"),
    ]
    x0, x1, y0, y1, z0, h = lay.CASS
    out.append(geo.move(box(x0, x1, 0, 80, 0, h, "dark"), (0, y0, z0), (-lay.CLEAN, 0, 0)))
    x0, x1, y0, y1, z0, z1 = lay.BAR
    out.append(box(x0, x1, y0, y1 + 3, z0, z1, "dark"))
    L = lay.TRAY
    pts = [(151, 4), (-75, 4), (-75, -52), (-64, -56), (-56, -L), (112, -L), (121, -L + 10), (141, -62), (151, -54)]
    out.append(feed.on_tray(geo.prism("f", pts, "z", -2.6, 0.6, m["dark"])))
    x0, x1, y0, y1, z = lay.MANUAL
    out.append(box(x0, x1, y0 - 8, y1, z - 3.2, z, "dark"))
    return out


def build(a, arts):
    m, p = pieces(a, arts)
    paper = feed.sheet(m)
    body = [o for v in p.values() for o in v] + fills(m)
    controls = {}
    for name, (lens, at, lit) in case.lamps(m).items():
        body.append(lens)
        controls[name] = {"of": "printer", "parts": [lens], "at": at, "on": lit}
    y0, y1, z0, _ = lay.DOOR
    controls["door_cartridge"] = {
        "of": "printer", "parts": p["door"], "at": (lay.HX - 1, (y0 + y1) / 2, z0 + 1), "name": "Right door, for the cartridge",
        "open": {"axis": (0, 1, 0), "deg": 84, "time": 0.6},
    }  # fmt: skip
    run = lay.PULL
    s, c = math.sin(math.radians(lay.CLEAN)), math.cos(math.radians(lay.CLEAN))
    controls["tray_paper"] = {
        "of": "printer", "parts": p["cassette"], "at": (lay.MID, lay.CASS[2], 45), "name": "Paper cassette",
        "open": {"move": (0, -run * c, run * s), "time": 1.2},
    }  # fmt: skip
    return {
        "groups": {"printer": body}, "glass": paper, "ground": paint(m["case"]), "far": lambda: far(m), "controls": controls,
        "ao_size": {"printer": (2048, 2048)}, "under": 40, "far_size": 2048,
    }  # fmt: skip
