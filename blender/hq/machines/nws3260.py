"""Sony NEWS NWS-3260, portable MIPS R3000 workstation of 1991, for the station newsos: open in working
position with its three-button mouse. Desk frame: origin at the desk-top centre, front -Y, millimetres.

How it comes apart (`panels`), in this order; no photo shows the work half done, so the travel is an estimate:
  1 panel_lid      the lid turns 110.5 degrees on its hinge line (y 69, z 81) until it lies flat on the
                   machine, then lifts off 230 mm for the picture. Without the lift it is simply closed.
  1 panel_memdoor  the memory door in the deck lifts out, 165 mm for the picture.
  2 panel_top      the upper housing, deck and riser in one, lifts 120 mm off the base.
The keyboard unit stays on the desk in front. Drive and connector panel stay with the base.
Set NWS_LID=closed for a build with the lid shut, to compare with the photos of the closed machine.
"""

import os
import sys

import commodore as cbm
import geo
import panels
import pipeline as pl
from parts import wide

from machines import nws3260_art as print_art
from machines import nws3260_case as case
from machines import nws3260_inside as inside
from machines import nws3260_inside_art as inside_art
from machines import nws3260_kbd as kbd
from machines import nws3260_lid as lids
from machines import nws3260_live as live
from machines import paint, place


def art(a):
    return print_art.artwork(a)


def open_art(a):
    return inside_art.artwork(a)


def open_kit(a, arts):
    return inside.open_kit(a, arts, build(a, arts))


def materials(a):
    g = {"grain": f"{a}/nws_grain"}
    m = {
        "shell": pl.material("shell", "#626467", 0.62, normal=0.1, **g),
        "mshell": pl.material("mshell", "#4c4c47", 0.66, normal=0.14, **g),
        "zinc": pl.material("zinc", "#b9b4a7", 0.42, 0.6),
        "steel": pl.material("steel", "#c2c3c0", 0.32, 0.9),
        "key": pl.material("key", "#d9d8d1", 0.55, tex=f"{a}/nws_keys.png"),
        "gkey": pl.material("gkey", "#929290", 0.55, tex=f"{a}/nws_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/nws_decals.png", blend=True),
        "print": pl.material("print", "#ffffff", 0.5, tex=f"{a}/nws_plates.png"),
        "screen": pl.material("screen", "#2b2d2e", 0.22),
        "edge": pl.material("edge", "#2b2d2e", 0.22),
    }
    for n, c in print_art.SWATCH.items():  # these end up in `print`, see cbm.swatch
        m[n] = pl.material(n, "#{:02x}{:02x}{:02x}".format(*c), 0.5)
    return m


def prints(m, arts):
    """Print on the deck; name, model line and transport label on the riser, all read from the front."""
    return [
        wide(m, arts, "news", 60, (126, -14.4, case.DECKZ + 0.06), (1, 0, 0), (0, 1, 0)),
        wide(m, arts, "news", 74, (111.3, 183.8, case.H + 0.06), (1, 0, 0), (0, 1, 0)),
        wide(m, arts, "t_model", 66, (115.7, 173.4, case.H + 0.06), (1, 0, 0), (0, 1, 0)),
        geo.decal("d_care", 48, 21.5, (121.5, 65, case.H + 0.06), (1, 0, 0), (0, 1, 0), m["print"], arts["care"][0]),
    ]


def far_solids(m):
    def b(size, at):
        return geo.box("f", size, at, m["shell"], 0)

    def slab(pts, x0, x1):
        return geo.prism("f", pts, "x", x0, x1, m["shell"])

    # riser round the notch of the hinge block, its floor, deck, lower round, tray, rear wall and swelling
    x0, x1, y1 = case.NOTCH
    front = [(42, 50), (207.5, 50), (207.5, 93), (206.6, 95.2), (204.5, 96), (49, 96), (44.2, 93.5), (42, 88)]
    out = [slab(front, -174, x0), slab(front, x1, 174), slab([(y1, 50), (207.5, 50), (207.5, 93), (206.6, 95.2), (204.5, 96), (y1, 96)], x0, x1)]
    out += [b((348, 243.9, 19), (0, 85.55, 31)), b((343, 239, 8), (0, 85.55, 23.4)), b((337, 284, 27), (0, 63, 1)), b((9, 107, 30), (172.5, 19.4, 15)), b((343, 93, 12), (0, -129.3, 0.4))]
    out += [slab([(205, 1.6), (212.9, 1.6), (214.2, 34), (214.2, 38), (212.2, 53), (209.5, 66), (207.5, 73), (205, 73)], -167, 167)]
    out += [kbd.lay(p) for p in (b((348, 169, 15), (0, -84.5, -15)), b((296, 96, 8), (-0.7, -103, 0)), b((250, 19, 8), (13, -38, 0)))]
    lid = [b((348, 29, 249), (0, -2, 29)), slab(lids.ROOF, *lids.BLOCK), b((341, 12, 8), (0, -29, 266.6))]
    for s in (-1, 1):
        lid += [b((8, 12, 156), (s * 166.5, -29, 111)), b((55, 6.4, 249), (s * 146, -19.8, 29))]
    lid += [b((238, 6.4, 41), (0, -19.8, 29)), b((238, 6.4, 42), (0, -19.8, 236))]
    out += [geo.move(p, lids.HINGE, (lids.OPEN, 0, 0)) for p in lid]
    q = kbd.shape(4, 3)
    body = geo.loft("f", [q[i] for i in (1, 3, 5, 7, 9, 11)], m["shell"])
    return [*out, geo.move(body, kbd.MOUSE)]


def ride_along(glass, d):
    """The picture is an object of its own that `panels` leaves where it is: give it the lid's own hinge."""
    geo.move(glass, [-c for c in d["pivot"]])
    glass.location = d["pivot"]
    glass["group"], glass["order"], glass["deg"] = d["of"], d["order"], float(d["deg"])
    glass["axis"], glass["move"] = panels.gl(d["axis"]), panels.gl(d["move"], 0.001)


def build(a, arts):
    m = materials(a)
    angle = lids.CLOSED if os.environ.get("NWS_LID") == "closed" else lids.OPEN
    top = [case.housing(m), case.swelling(m), *case.louvre(m), *case.tabs(m), *prints(m, arts)]
    memdoor = case.door(m)
    drive = place([*case.floppy(m), live.drive_box(m)], (168.2, 19.4, 30.5))
    body = case.base(m, arts) + drive + case.rear(m, arts) + case.fills(m) + live.bay(m)
    lid, screen = lids.lid(m, arts, angle)
    keys = kbd.keyboard(m, arts)
    pointer = kbd.mouse(m, arts)
    cords = kbd.cord(m)
    for group in (top, memdoor, body, lid, keys, pointer, cords):
        cbm.swatch(group, arts["swatch"], m["print"])
    doors = {
        "panel_lid": {"of": "lid", "parts": lid, "pivot": lids.HINGE, "axis": (1, 0, 0), "deg": lids.CLOSED - lids.OPEN, "move": (0, 0, 230), "order": 1},
        "panel_memdoor": {"of": "system", "parts": memdoor, "pivot": (-91, 0, 50), "move": (0, 0, 165), "order": 1},
        "panel_top": {"of": "system", "parts": top, "pivot": (0, 85, 60), "move": (0, 0, 120), "order": 2},
    }
    working = live.controls({"system": body + top + memdoor, "lid": lid})
    if "--case" in sys.argv:
        ride_along(screen, doors["panel_lid"])
    return {
        "controls": working,
        "groups": {"system": body, "lid": [], "keyboard": keys, "mouse": pointer, "cables": cords},
        "glass": screen, "ground": paint(m["shell"]), "far": lambda: far_solids(m), "noao": (), "far_size": 2048,
        "ao_size": {"system": (2048, 2048), "lid": (2048, 2048), "keyboard": (2048, 1024), "mouse": (512, 512), "cables": (512, 512)},
        "planar": {"keyboard": ("key", "gkey")},
        "panels": doors,
        "bays": {"system": ((-160, -26, 4), (155, 185, 30))},
    }  # fmt: skip
