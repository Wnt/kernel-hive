"""Sun Ultra 45 (2006, UltraSPARC IIIi) with the Type 7 keyboard and mouse, imported unchanged from the Ultra 20's shared drawing.
The display beside it is a model of its own, mon_x7203a: the 24.1-inch LCD X7203A of August 2006.

MEASURED  tower 445 x 205 x 569.15 mm; with the stabilizer turned out 462.10 high, 274.78 wide, 580.19 deep (Service and
          Diagnostics Manual 819-1892-12, table B-1 and figures B-1, B-2).
SCALED    front and rear off Sun's straight-on photos (Sun System Handbook, Ultra45_front_zoom 2.30 px a mm,
          Ultra45_rear_zoom 2.31); side cover and stabilizer off a photo of a real unit, rectified by the case's own corners.
ESTIMATED depths of recesses, what shows through the holes, the right-hand side, the underside, the HD-15 plug.

How it opens, for the inside that is still to be drawn:
  panel_cover   press the two latches; the left side cover tilts out round its bottom edge, 62 degrees, then lifts away 200 mm
  panel_access  after the cover: the clear access panel, to the left, 130 mm
  panel_media   after both: the media module with the front controls, slides out forwards, 55 mm
  panel_supply  after both: the power supply, slides out backwards, 60 mm
The front bezel is part of the chassis (handbook, exploded view, item 1).
"""

import math

import geo
import pipeline as pl
from machines.ultra20 import desk as ultra
from machines.ultra20 import art as ultra_art
from machines.ultra20 import ports
from machines import merge, paint, place
from machines.mon_x7203a import model as display
from machines.ultra45 import art as drawn
from machines.ultra45 import case
from machines.ultra45 import live
from machines.ultra45 import rear
from machines.ultra20.live import gather

LEAN = math.degrees(math.asin((462.10 - 445 * math.cos(0.0304)) / 569.15))  # the open stabilizer lifts the front
AT, AT_MON, AT_KEYS, AT_MOUSE = (-315, 26, 0), (128, 10, 0), (92, -240, 0), (406, -256, 0)


def art(a):
    out = ultra_art.artwork(a)
    out["u45"] = drawn.artwork(a, case.CTRL, rear.IO_BOXES)
    return out


def materials(a):
    """The shared set, and the tower's own under the same keys, so that shared connectors draw on the tower's sheets."""
    m = ultra.materials(a)
    t = dict(m)
    t["silver"] = pl.material("tsilver", "#a9acad", 0.42, 0.3, normal=0.05, grain=a)
    t["galv"] = pl.material("tgalv", "#aeb3b1", 0.45, 0.35, normal=0.05, grain=a)
    t["decal"] = pl.material("tdecal", "#ffffff", 0.45, tex=f"{a}/u45_ink.png", blend=True)
    t["print"] = pl.material("tprint", "#ffffff", 0.45, tex=f"{a}/u45_print.png")
    t["meshb"] = pl.material("tmeshb", "#4a4a4b", 0.55, 0.3, tex=f"{a}/u45_rear.png", blend=True)
    t["meshf"] = pl.material("tmeshf", "#b6b6b4", 0.4, 0.3, tex=f"{a}/u45_front.png", blend=True)
    t["meshr"] = pl.material("tmeshr", "#b2b7b5", 0.45, 0.35, tex=f"{a}/u45_rear.png", blend=True)
    t["meshi"] = pl.material(
        "tmeshi", "#898d8b", 0.5, 0.35, tex=f"{a}/u45_rear.png", blend=True
    )  # in the shade of the recess
    for k, c in (
        ("meshi", "#5a5d5c"),
        ("meshf", "#414040"),
        ("meshb", "#5c5b5b"),
        ("meshr", "#767978"),
    ):  # average tone for the far version
        t[k]["far"] = pl.srgb(c)[:3]
    return m, t


def lean(y):
    """Height of the case's underside above the desk at y."""
    return (case.B - y) * math.tan(math.radians(LEAN))


def tilt(parts):
    for o in parts:
        geo.move(o, rot=(-LEAN, 0, 0), about=(0, case.B, 0))
    return place(parts, AT)


def spot(x, y, z):
    """Where a point of the upright case stands on the desk."""
    a, d = math.radians(-LEAN), y - case.B
    return (x + AT[0], case.B + d * math.cos(a) - z * math.sin(a) + AT[1], d * math.sin(a) + z * math.cos(a) + AT[2])


def cables(m, arts, usb=(60.4, 266.3), video=(48.1, 85.0), plug=rear.plug, screen=display.hd15):
    """`usb` and `video` are the rear sockets in use, `plug` draws the video plug and `screen` gives its mouth on the display."""
    back = AT[1] + case.B
    ux, uy, uz = spot(usb[0], rear.PLATE, usb[1])
    vx, vy, vz = spot(video[0], rear.CARDS, video[1])
    kx, my = AT_KEYS[0], AT_MOUSE[0]
    hx, hy, hz = (p + q for p, q in zip(screen(), AT_MON, strict=True))
    out = [
        geo.tube("kcable", [(kx - 166, -176, 5), (kx - 166, -150, 3.2), (kx - 200, -112, 3.2), (-164, -40, 3.2), (-172, 120, 3.2),
                            (-176, back + 20, 3.2), (-186, back + 66, 12), (-206, back + 84, 70), (ux + 8, back + 82, uz - 50),
                            (ux, back + 62, uz - 8), (ux, uy + 62, uz), (ux, uy + 45, uz)], 2.4, m["cable"], 7, 4),
        geo.tube("mcable", [(my + 5, -201, 10), (my + 8, -186, 6), (my - 4, -156, 2.2), (my - 60, -122, 2.2), (my - 160, -112, 2.2),
                            (kx + 88, -84, 2.2), (kx + 52, -72, 7), (kx + 46, -88, 14.6), (kx + 46, -117, 15.3)],
                 1.9, m["cable"], 6, 4),
        geo.tube("vcable", [(hx, hy - 1, hz - 56), (hx, hy + 1, hz - 84), (hx + 4, hy + 34, 66), (hx + 2, 170, 14), (hx - 26, 206, 4.2), (0, back + 14, 4.2),
                            (-110, back + 60, 4.2), (-176, back + 92, 14), (-222, back + 96, 56), (vx + 10, back + 76, vz - 2),
                            (vx, vy + 72, vz), (vx, vy + 58, vz)], 4.0, m["cable"], 9, 4),
    ]  # fmt: skip
    for ob in ports.usb_plug(m, arts, 2.4):
        out.append(geo.move(geo.move(ob, rot=(0, 90, 0)), (ux, uy + 0.6, uz)))
    out += place(plug(m), (vx, vy + 5.0, vz))
    for ob in plug(m):  # and its other end, up into the display's recess
        out.append(geo.move(ob, (hx, hy, hz - 5.0), (-90 + ultra.TILT, 0, 0)))
    for ob in ports.usb_plug(m, arts, 1.9):
        out.append(geo.move(ob, (kx + ultra.KPORT, -162.4, 15.3)))
    return out


def build(a, arts):
    return assemble(a, arts, arts["u45"], rear, drawn.FRONT, drawn.IO, case.CTRL, live.TABLE, cables)


def assemble(a, arts, own, rear, legends, plate, ctrl, table, cables):
    """The set round a tower of this case. The Ultra 40 comes with a rear, front controls, lamps and cables of its own."""
    m, t = materials(a)
    body = [
        *case.chassis(t, own),
        *case.bezel(t, own),
        *rear.panel(t, own),
        *rear.io(t, own, plate),
        *rear.cards(t, own),
        *rear.dim(t, own),
    ]
    tower = tilt(body) + place(case.stabilizer(t, own, lean), AT)
    s, c = math.sin(math.radians(LEAN)), math.cos(math.radians(LEAN))
    along = (0, c, -s)  # the case's own rearward direction

    def door(parts, at, order, **how):
        return {"of": "system", "parts": tilt(parts), "pivot": spot(*at), "order": order, **how}

    doors = {
        "panel_cover": door(
            case.cover(t, own), (-case.XO, 0, case.LIP + 0.6), 1, axis=along, deg=-62, move=(-200, 0, 0)
        ),
        "panel_access": door(case.access(t, own), (-86, 0, 250), 2, move=(-130, 0, 0)),
        "panel_media": door(case.media(t, own, legends, ctrl), (0, case.F, 405), 3, move=tuple(-55 * q for q in along)),
        "panel_supply": door(rear.supply(t, own), (0, case.B, 33), 3, move=tuple(60 * q for q in along)),
    }
    keys = place(ultra.keyboard(m, arts), AT_KEYS)
    mouse = place(ultra.mouse(m, arts), AT_MOUSE, -6)
    merge(keys, [(m["steel"], m["kcase"])])
    merge(mouse, [(m["black"], m["dark"]), (m["cable"], m["mlight"])])

    wires = cables(m, arts)
    merge(wires, [(m["steel"], m["cable"])])  # the plugs' shells are inside their sockets

    def far():
        return [*tilt(case.far(t, rear.ell(1.5, 1.5, r=0.5))), *place(case.far_foot(t, lean), AT),
                *place(ultra.far_keyboard(m), AT_KEYS), *place(ultra.far_mouse(m), AT_MOUSE, -6)]  # fmt: skip

    lo, hi = (-80, case.F + 80, 80), (98, case.B - 48, 415)
    groups = {"system": tower, "keyboard": keys, "mouse": mouse, "cables": wires}
    seen = groups | {
        "system": tower + [ob for d in doors.values() for ob in d["parts"]]
    }  # the front's module slides out
    return {
        "groups": groups,
        "controls": gather(seen, table),
        "ground": paint(t["silver"]),
        "far": far,
        "far_size": 2048,
        "noao": ("cables",),
        "ao_size": {"system": (2048, 2048), "mouse": (512, 512), "keyboard": (2048, 1024)},
        "planar": {"keyboard": ("key", "keymod")},
        "panels": doors,
        "bays": {"system": tuple(tuple(q + d for q, d in zip(p, AT, strict=True)) for p in (lo, hi))},
    }


from machines.ultra45.open import open_art, open_kit  # noqa: E402, F401
