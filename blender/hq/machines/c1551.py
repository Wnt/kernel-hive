"""Commodore 1551 disk drive for the Commodore 16 and Plus/4, round its own origin: middle of the case, standing on
z = 0, front at -y. The case is the moulding of the 1541 (commodore.py) in the dark plastic of the Plus/4. The lead is
fixed to the drive and ends in a flat plug for the computer's expansion port, itself with a socket at its rear.
Artwork: plus4_art.py. Sizes and sources: plus4.sources.md. The drive stays shut: no bay."""

import math

import commodore as cbm
import geo
from commodore import DD, DH, DP, rounded
from commodore_live import named
from parts import mark, wide

from machines.plus4_case import flat

try:
    from mathutils import Vector
except ImportError:
    Vector = None

F, B = -DD / 2, DD / 2
RUN = DH - 9 - DP  # height over which the walls of the upper half lean


def on_front(x, z, d=0.0):
    lean = Vector((0, 6.0, RUN)).normalized()
    return Vector((x, F + (z - DP) * 6.0 / RUN, z)) + Vector((0, -lean.z, lean.y)) * d


def drive(m, arts):
    k = {**m, "fd": m["case"]}
    shell, tray = cbm.hull1541(k)
    cbm.paint(tray, m["seam"], lambda f: f.normal.z > 0.9 and f.center.z > DP - 1)
    core = geo.prism("core", geo.rrect(198.6, DD - 1.4, 4.4, 5), "z", DP - 2, DP + 2, m["seam"])
    tools = []
    for i in range(23):  # grooves over the rear, down the flanks as well
        y, x = 69.9 + i * 4.21, 100
        pts = [(-x, DH + 3), (-x, DH - 14), (-x + 6.2, DH - 14), (-x + 9.5, DH - 2.6), (x - 9.5, DH - 2.6), (x - 6.2, DH - 14), (x, DH - 14), (x, DH + 3)]
        tools.append(geo.prism("rib", pts, "y", y - 1.0, y + 1.0, None))
    geo.cut(shell, tools, m["dark"])
    p = [core, wide(flat(m), arts, "embdrive", 28, (0, 36.2, DH + 0.05), (1, 0, 0), (0, 1, 0))]
    p += front(m, arts, (shell, tray, core)) + rear(m, arts, (shell, tray, core))
    for sx in (-1, 1):
        for y in (-150, 150):
            p.append(geo.cylinder("foot", 7, 0, 5, "z", m["rubber"], (sx * 78, y), 14))
    return [*p, *vents(m), shell, tray]


def vents(m):
    """Underside: 20 and 21 rows of three slots, drawn as dark strips."""
    rows, z, p = [148 - 6.9 * i for i in range(20)] + [-8 - 7.0 * i for i in range(21)], 3.2, []
    for y in rows:
        for x in (-50.4, 0, 50.4):
            p.append(geo.face("vent", [Vector((x + a, y + b, z - 0.06)) for a, b in ((-22, -1.25), (22, -1.25), (22, 1.25), (-22, 1.25))], (0, 0, -1), m["void"]))
    p.append(geo.cylinder("knob", 9.6, z - 1.0, z + 1, "z", m["ramp"], (0, 3.5), 18, 0))
    return p


def front(m, arts, hull):
    p, lean = [], Vector((0, 6.0, RUN)).normalized()
    p.append(rounded(flat(m), arts, "badge1551", 185, 20.2, 2.0, on_front(0, 74.0, 0.3), (1, 0, 0), lean))
    rim = geo.box("rim", (184.6, 1.0, 19.8), (0, 0, -9.9), m["dark"], 0.3, 1)
    p.append(geo.move(rim, on_front(0, 74.0, -0.25), (-math.degrees(math.atan2(6.0, RUN)), 0, 0)))
    z0, w, h = 13.5, 149.0, 43.0
    for ob in hull:
        geo.cut(ob, [geo.box("t", (w + 1.4, 40, h + 1.4), (0, F, z0 - 0.7), None, 0)], m["void"])
    y0, x = F - 3.0, -w / 2
    face = geo.box("face", (w, 16, h), (0, y0 + 8, z0), m["case"], 0.9, 2)
    slot = z0 + 26.6

    def carve(a, b, pts, mat="case"):
        geo.cut(face, [geo.prism("c", pts, "x", x + a, x + b, None)], m[mat])

    def sunk(d, za, zb):
        return [(y0 - 1, za), (y0 - 1, zb), (y0 + d, zb), (y0 + d, za)]

    mouth = [(y0 - 1, slot + 4.6), (y0 + 2.4, slot + 4.6), (y0 + 2.4, slot - 0.6), (y0 - 0.02, slot - 4.6), (y0 - 1, slot - 4.6)]
    carve(6, 25, mouth, "ramp")
    carve(109.9, 143, mouth, "ramp")
    carve(25.3, 68.2, sunk(1.3, z0 + 4.6, slot + 0.5))
    carve(25.4, 68.1, sunk(3.4, slot + 1.6, slot + 6.6))
    carve(25.5, 43.0, sunk(7.0, slot + 1.5, z0 + 39.7))
    carve(68.5, 109.6, [(y0 - 1, slot + 1), (y0 + 13, slot + 1), (y0 + 13, slot - 2), (y0 - 0.02, z0 + 4.6), (y0 - 1, z0 + 4.6)], "ramp")
    carve(68.6, 109.5, sunk(14, slot + 0.5, z0 + 40), "dark")
    carve(6.5, 142.5, [(y0 - 2, slot - 1.3), (y0 - 2, slot + 1.3), (y0 + 14.5, slot + 1.3), (y0 + 14.5, slot - 1.3)], "void")
    geo.shade(face, math.radians(28))
    p.append(face)
    p.append(geo.box("busy", (6.0, 1.2, 1.9), (x + 28.8, y0 + 1.7, z0 + 5.4), m["red"], 0.2, 1))
    hub = (x + 36.2, z0 + 35.6)  # latch with its lever down, as photographed
    p.append(geo.cylinder("hub", 5.9, y0 - 14, y0 + 7, "y", m["case"], hub, 28, 0.8))
    pad = [(y0 - 13, hub[1]), (y0 - 4, hub[1]), (y0 - 3.2, z0 + 6.8), (y0 - 8.5, z0 + 6.8), (y0 - 13, hub[1] - 9)]
    p.append(geo.prism("lever", pad, "x", hub[0] - 4.6, hub[0] + 2.0, m["case"], 0.6, 2))
    c, yl = (-90.0, 29.5), F + 0.7
    p.append(geo.cylinder("ledr", 3.9, yl, yl + 5, "y", m["black"], c, 20))
    p.append(geo.cylinder("led", 2.5, yl - 0.9, yl + 5, "y", m["green"], c, 14, 0.6))
    return p


def back(z):
    """Depth of the rear wall at height z."""
    return B - max(0, z - DP) * 5.0 / RUN if z > DP else B - (DP - z) * 4 / 26


# where the lead leaves the rear, seen from the drive's origin
OUTLET = (-61.5, B, 30.5)


def rear(m, arts, hull):
    p, left = [], (-1, 0, 0)
    q = 200 / 920  # millimetres to a pixel of the square rear view; its middle is x = 462, the seam at y = 302

    def at(px, py):
        return (462 - px) * q, DP + (302 - py) * q

    for s, box in (("plate1551", (290, 77, 516, 254)), ("warning1551", (670, 80, 917, 175)), ("funk1551", (678, 194, 914, 287))):
        (x0, z1), (x1, z0) = at(*box[:2]), at(*box[2:])
        z = (z0 + z1) / 2
        if x1 < -90:  # near the edge the case is narrower up here than at the seam
            x0, x1 = x0 * 0.92, x1 * 0.92
        p.append(rounded(flat(m), arts, s, x0 - x1, z1 - z0, 0.8, ((x0 + x1) / 2, back(z) + 0.35, z), left, (0, -5.0 / RUN, 1)))
    ix, iz = at(402, 327)
    sx, sz = at(219, 304)
    pad = geo.loft("inlet", [geo.xz(geo.rrect(55.6 - i, 29.4 - i, 4, 4, ix, iz), B + e) for e, i in ((-5, 0), (2.2, 0), (3.0, 1.6))], m["case"])
    p.append(pad)
    for ob in (*hull, pad):
        if ob is not pad:
            geo.cut(ob, [geo.box("t", (15.6, 16, 31), (sx, B, sz - 15.5), None, 0)], m["void"])
        geo.cut(ob, [geo.prism("t", geo.rrect(28.0, 19.0, 3, 3, ix, iz), "y", B - 14, B + 6, None)], m["black"])
    p.append(geo.box("swplate", (15.0, 5, 30.4), (sx, B - 3.4, sz - 15.2), m["black"], 0.3, 1))
    p.append(geo.prism("rock", [(B - 2, sz - 6.6), (B - 2, sz + 6.6), (B + 3.4, sz + 5.8), (B + 0.6, sz - 6.2)], "x", sx - 4.6, sx + 4.6, m["black"], 0.4, 2))
    for s, z in (("I-on", sz + 11), ("O-off", sz - 11)):
        p.append(mark(flat(m), arts, s, 3.2, (sx, B - 0.85, z), left))
    p.append(geo.loft("iecrim", [geo.xz(geo.rrect(w, h, 2.6, 3, ix, iz), B + e) for w, h, e in ((27.6, 18.6, -2), (27.6, 18.6, 1.4), (25.4, 16.4, 1.4), (25.2, 16.2, -3))], m["black"], False, False))
    p.append(geo.box("iecback", (25, 1.4, 16), (ix, B - 13.2, iz - 8), m["socket"], 0))
    for dx, z in ((-7, -2.0), (7, -2.0), (0, 2.0)):
        p.append(geo.box("pin", (2, 10, 4), (ix + dx, B - 8, iz + z - 2), m["steel"], 0.3, 1))
    fx, fz = at(612, 307)
    p.append(geo.cylinder("fuse", 9.8, B - 4, B + 1.6, "y", m["black"], (fx, fz), 26, 0.5))
    p.append(geo.cylinder("fuse2", 8.8, B + 1, B + 11, "y", m["black"], (fx, fz), 26, 1.2))
    p.append(rounded(flat(m), arts, "fusecap", 16.4, 16.4, 8.15, (fx, B + 11.06, fz), left, (0, 0, 1)))
    x, y, z = OUTLET
    p.append(geo.prism("relief", geo.rrect(15, 12, 2, 3, x, z), "y", y - 4, y + 4, m["black"], 0.6, 2))
    p.append(geo.cylinder("relief2", 5.0, y + 3, y + 13, "y", m["black"], (x, z), 16, 1.0))
    return p


# the plug's own frame: x across, y = 0 where nose and body meet and + away from the computer, z = 0 at its underside
PW, PL, PH, NW, NL, NH = 66.0, 90.0, 28.0, 59.0, 34.0, 19.0
CARD = 10.0  # height of the card edge's middle


def plug(m, arts):
    k, p = m["paddle"], []

    def top(y):  # flat over the emblem, then falling towards the nose
        return PH if y > 46 else PH - (46 - y) * 5.0 / 46

    def sec(i, y, z1):
        return [Vector((x, y, z)) for x, z in geo.rrect(PW - 2 * i, z1 - 2 * i, 2.4, 3, 0, z1 / 2)]

    body = geo.loft("body", [sec(0.8, 0, top(0)), sec(0, 0.8, top(0)), sec(0, 46, PH), sec(0, PL - 0.8, PH), sec(0.8, PL, PH)], k)
    geo.cut(body, [geo.prism("t", geo.rrect(61.0, 23.2, 1.2, 2, 0, PH / 2), "y", PL - 16, PL + 5, None)], m["dark"])
    geo.shade(body, math.radians(24))
    p.append(body)
    p.append(geo.box("seam", (PW + 0.1, PL - 2, 0.35), (0, PL / 2, 8.5), m["seam"], 0))
    p.append(geo.box("pad", (46, 40, 8.9), (0, PL - 22, -8.7), k, 0.4, 1))
    p.append(wide(flat(m), arts, "embplug", 23.0, (-13.9, PL - 15.8, PH + 0.05), (1, 0, 0), (0, 1, 0)))
    # nose: an open shroud round the card edge, three windows with the shield's springs
    z0 = (top(0) - NH) / 2
    nose = geo.prism("nose", geo.rrect(NW, NH, 1.4, 3, 0, z0 + NH / 2), "y", -NL, 1, k)
    geo.cut(nose, [geo.prism("t", geo.rrect(NW - 5, NH - 5, 0.8, 2, 0, z0 + NH / 2), "y", -NL - 5, -NL + 27, None)], m["black"])
    for i in (-1, 0, 1):
        geo.cut(nose, [geo.box("t", (10.4, 8.2, 6), (i * 13.6, -13.0, z0 + NH - 1.3), None, 0)], m["black"])
        p.append(wide(flat(m), arts, "springs", 10.3, (i * 13.6, -13.0, z0 + NH - 0.6), (-1, 0, 0), (0, -1, 0)))
    p.append(nose)
    p.append(geo.box("card", (49, 26, 1.6), (0, -NL + 16, CARD - 0.8), m["pcb"], 0))
    # socket at the rear, under the upper wall
    p.append(geo.box("sock", (56, 6, 10.4), (0, PL - 14, CARD - 5.2), m["black"], 0.3, 1))
    p.append(wide(flat(m), arts, "edge50", 48.4, (0, PL - 10.95, CARD), (-1, 0, 0)))
    # lobe along one side that takes the lead
    side = [(-PW / 2 + 1, 12), (-PW / 2 - 9.6, 48), (-PW / 2 - 9.6, PL - 2), (-PW / 2 + 1, PL - 2)]
    p.append(geo.prism("lobe", side, "z", 3.5, 18.5, k, 1.2, 2))
    p.append(geo.cylinder("neck", 4.3, PL - 3, PL + 4, "y", m["cable"], (-PW / 2 - 4.6, 11), 14, 0.6))
    return p


LEAD = (-PW / 2 - 4.6, PL, 11.0)


def lead(m, at, dr, rest):
    """The fixed lead, from the plug at `at` to the drive at `dr` by way of `rest`."""
    a = Vector(at) + Vector(LEAD)
    b = Vector(dr) + Vector(OUTLET)
    pts = [a + Vector((0, 1, 0)), a + Vector((0, 14, -1)), *rest, b + Vector((0, 42, -14)), b + Vector((0, 26, -2)), b + Vector((0, 10, 0))]
    return [geo.tube("lead1551", pts, 3.5, m["cable"], 8, 6)]


def controls(parts, at):
    """The two lamps and the lever of a placed drive whose group is called "drive"."""
    x, y, z = at
    return {
        "lamp_drive_power": {"of": "drive", "parts": named(parts, "led"), "at": (x - 90, y + F, z + 29.5), "on": "#3dff6e"},
        "lamp_fd0": {"of": "drive", "parts": named(parts, "busy"), "at": (x - 45.7, y + F, z + 19.8), "on": "#ff2f1c"},
        "lever_fd0": {"of": "drive", "parts": named(parts, "hub", "lever"), "at": (x - 38.3, y + F - 3, z + 49.1), "name": "Disk drive lever",
                      "open": {"axis": (0, -1, 0), "deg": 90, "time": 0.25}},
    }  # fmt: skip


def far(m):
    lp = [(3, 186), (38, 200), (88, 191), (97, 176)]
    return [geo.loft("f", [geo.xy(geo.rrect(w, w + 174, 7, 1), z) for z, w in lp], m["case"]), geo.box("f", (149, 8, 43), (0, -186, 13.5), m["case"], 0)]
