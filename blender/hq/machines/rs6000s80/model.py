"""IBM RS/6000 Enterprise Server S80 (7017-S80, 1999) in its fullest configuration: the system rack with 24 processors and two I/O racks with the four
I/O drawers the system could have. Row from the left: second I/O rack, first I/O rack with the primary drawer, system rack. Origin on the
floor in the middle of the row, front -Y, millimetres.

The row is 2067 x 1041 x 1577 mm, the console beside it apart. Sources and estimates: sources.md.
"""

import pipeline as pl

from machines import paint
from machines.rs6000s80 import art as print_art
from machines.rs6000s80 import cable
from machines.rs6000s80 import case
from machines.rs6000s80 import drawer as drw
from machines.rs6000s80 import layout as lay
from machines.rs6000s80 import live
from machines.rs6000s80.kit import letters, Sheet, wall
from machines.rs6000s80.kit import rect as field

PAINT = "#303235"


def art(a):
    return print_art.artwork(a)


def materials(a):
    m = {
        "paint": pl.material("s80_paint", PAINT, 0.5, normal=0.5, grain=a),
        "void": pl.material("s80_void", "#0b0b0c", 0.75),
        "mesh": pl.material("s80_mesh", "#ffffff", 0.5, tex=f"{a}/s80_mesh.png", blend=True),
        "print": pl.material("s80_print", "#ffffff", 0.5, tex=f"{a}/s80_print.png", shine=f"{a}/s80_shine.png"),
        "lens": pl.material("s80_lens", "#24402a", 0.25),
        "lens2": pl.material("s80_lens2", "#5e4218", 0.25),
        "white": pl.material("s80_white", "#e4e4e0", 0.45),
    }
    m["mesh"]["far"] = pl.srgb("#2b2c2f")[:3]
    return m


def build(a, arts):
    m = materials(a)
    covers, cabinet, inside = [], [], []
    front = Sheet(arts).face("cec")
    for f in (True, False):
        for up in (True, False):
            covers += case.cover(m, f, up)
    case.mark(front, lay.IBM)
    q = lay.NAME
    covers.append(letters("name", arts["s80_name"], q[0], q[1], q[2], q[3], "cec", 0, m["white"]))
    covers += live.tag("door_panel", *case.panel_door(m))
    at = case.operator(m, front)
    covers.append(front.make("operator", m["print"]))
    covers += live.panel_lamps(m, at)
    cabinet += case.body(m)
    feet = Sheet(arts)
    for u in lay.UNITS:
        case.casters(feet.face(u), u)
    for u in lay.RACKS:
        s = Sheet(arts).face(u)
        covers += live.tag(
            f"door_front_{u}", *case.front_door(u, m, s, arts["s80_name"]), s.make("door_print", m["print"])
        )
        s = Sheet(arts).face(u, True)
        covers += live.tag(f"door_rear_{u}", *case.rear_door(u, m, s), s.make("door_print", m["print"]))
        cabinet += case.rack(u, m, feet.face(u))
        case.stabilizer(feet)
    cabinet.append(feet.make("feet", m["print"]))
    inside += insides(m, arts)
    groups = {"covers": covers, "cabinet": cabinet, "inside": inside}
    return {
        "groups": groups, "controls": live.controls(groups), "panels": {}, "ground": paint(m["paint"]), "far": lambda: far(m), "far_size": 2048,
        "ao_size": {"covers": (2048, 2048), "cabinet": (1536, 1536), "inside": (2048, 2048)}, "bays": {},
    }  # fmt: skip


def insides(m, arts):
    s, cords, tray = Sheet(arts), Sheet(arts), Sheet(arts)
    out = []
    for u in lay.RACKS:
        mesh = []
        for i, top in enumerate(lay.DRAWERS):
            drw.front(s.face(u), top, (u, i) == lay.PRIMARY, mesh)
            drw.back(s.face(u, True), u, top, (u, i) == lay.PRIMARY)
            out += live.drawer_lamps(m, u, i, top)
        drw.fillers(s.face(u))
        drw.uprights(s)
        drw.uprights(s.face(u, True), True)
        drw.strip(s.face(u, True))
        drw.cords(cords.face(u, True))
        cable.bundle(cords, u)
        polys = [q for *box, d in mesh for q in field(*box, d)]
        out.append(wall("bank_mesh", u, polys, [m["mesh"]], tile=case.TILE))
    cable.floor(cords.at())
    drw.cd_tray(tray.face(lay.PRIMARY[0]), lay.DRAWERS[lay.PRIMARY[1]] - 10 * lay.U)
    out += live.tag("tray_cd", tray.make("cd_tray", m["print"]))
    return [s.make("inside", m["print"]), cords.make("cables", m["print"], 60), *out]


def far(m):
    from machines.rs6000s80 import far as rs6000s80_far

    return rs6000s80_far.solids(m)


def open_art(a):
    from machines.rs6000s80 import inart as rs6000s80_inart

    return rs6000s80_inart.artwork(a)


def open_kit(a, arts):
    from machines.rs6000s80 import open as rs6000s80_open

    return rs6000s80_open.build(a, arts)
