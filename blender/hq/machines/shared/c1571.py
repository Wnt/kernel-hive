"""Commodore 1571 disk drive. Origin: middle of the case on the desk, front at -y.

SECONDARY  216 W x 76 H x 346 D mm (c64-wiki). SCALED from the straight front view Commons
"Commodore 1570 1571 DSCF0163.JPG" (Museo8bits, CC BY-SA 3.0) and top, rear and underside views.
GUIDE      1570/1571 user's guide: red lamp = power, green lamp = drive in use (flashing = error); the lever turns a quarter
           counter-clockwise to open, until it lies along the slot.
Material keys: case, void, groove, seam, steel, socket, black, foot, ledred, ledoff, plate, decal.
"""

import math

import commodore as cbm
import geo
from commodore_live import named
from parts import mark, wide

try:
    from mathutils import Vector
except ImportError:
    Vector = None

W2, D2, H = 108.0, 173.0, 76.0
F, B = -D2, D2
FACE = 23.0  # depth of the front moulding
SEAM = 43.5  # height of the joint between lid and tray
LOW = 20.0  # underside of the wide part; the narrower tray hangs below it
SLOT = 53.4
SERIAL = ((71.0, 21.4), (46.0, 21.4))


def _sect(w, z0, z1, y, r0, r1):
    return geo.xz(geo.rrect(w, z1 - z0, [r0, r1, r1, r0], 4, 0, (z0 + z1) / 2), y)


def drive(m, arts):
    p = [*_body(m, arts), *_front(m, arts), *_rear(m, arts)]
    for x, y in ((-67, -141), (67, -141), (-67, 82), (67, 82)):
        p.append(geo.cylinder("foot", 9.0, 0, 4.4, "z", m["foot"], (x, y), 18))
    return p


def _body(m, arts):
    k = m["case"]
    y0, y1 = F + FACE + 0.35, B
    rows = [_sect(2 * W2 - 0.4, LOW, H, y0, 5, 1.6), _sect(2 * W2 - 0.4, LOW, H, y1 - 1.6, 5, 1.6)]
    rows += [_sect(2 * W2 - 0.4 - 2 * i, LOW + i, H - i, y1 - a, 5, 1.6) for i, a in reversed(geo.edge_arc(1.6, 3))]
    body = geo.loft("body", rows, k)
    tools = [geo.box("g", (2 * W2 + 10, 2.4, 8), (0, 65.5 + i * 6.1, H - 1.5), None, 0) for i in range(12)]
    geo.cut(body, tools, m["groove"])
    for s in (-1, 1):
        geo.cut(body, [geo.box("g", (3.4, 2.4, 9), (s * (W2 + 0.2), 65.5 + i * 6.1, H - 4.2), None, 0) for i in range(12)], m["groove"])
    slots = []
    for i in range(11):
        for j in range(7):
            slots.append(geo.box("s", (27.6, 1.8, 8), ((j - 3) * 29.7, 65.5 + i * 6.1, H - 5), None, 0))
    geo.cut(body, slots, m["void"])
    # joint between lid and tray along both flanks and the rear
    for s in (-1, 1):
        geo.cut(body, [geo.box("j", (2.4, 2 * D2, 0.8), (s * W2, FACE + 1, SEAM - 0.4), None, 0)], m["seam"])
    geo.cut(body, [geo.box("j", (2 * W2 + 4, 2.4, 0.8), (0, B, SEAM - 0.4), None, 0)], m["seam"])
    geo.shade(body, math.radians(28))
    # narrower tray below, sides leaning in
    tray = geo.loft("tray", [geo.xy(geo.rrect(w, B - 0.3 - a, 2, 3, 0, (B - 0.3 + a) / 2), z) for w, a, z in ((177, F + 16, LOW + 0.5), (163, F + 24, 6.0), (162.2, F + 24.4, 4.4))], k)
    geo.cut(tray, _slots(), m["void"])
    lab = cbm.plate(m, arts, "label1571", 52, 52, (0.5, -9, 4.35), (1, 0, 0), (0, -1, 0))
    for x, z in SERIAL:  # sockets sit back in bevelled holes
        rim = [[(x + q * math.cos(math.tau * i / 28), z + q * math.sin(math.tau * i / 28)) for i in range(28)] for q in (8.45, 9.4)]
        for ob in (body, tray):
            geo.cut(ob, [geo.loft("h", [geo.xz(rim[0], B - 9), geo.xz(rim[0], B - 1.8), geo.xz(rim[1], B + 0.02), geo.xz(rim[1], B + 5)], None)], k)
    return [body, tray, lab]


def _slots():
    """Vent slots under the drive: three columns on one 7.1 mm grid, shorter round the feet."""
    out = []
    for i in range(41):
        y = -136 + 7.1 * i
        cols = []
        if i < 14 or i > 22:
            cols.append((-21, 22))
        if i < 18 or i > 20:
            cols.append((28, 70) if not (26 < i < 33 or i == 0) else (28, 54))
        if i < 14:
            cols.append((-49, -26))
        elif i < 17 or i > 20:
            cols.append((-70, -26) if not 26 < i < 33 else (-54, -26))
        for a, b in cols:
            out.append(geo.box("v", (b - a, 2.4, 6), ((a + b) / 2, y, 1), None, 0))
    return out


def _front(m, arts):
    k, p = m["case"], []
    rows = [_sect(2 * W2 - 2 * i, LOW + i, H - i, F + a, 5, 1.8) for i, a in geo.edge_arc(1.5, 3)]
    rows += [_sect(2 * W2, LOW, H, F + FACE, 5, 1.8)]
    face = geo.loft("face", rows, k)
    geo.cut(face, [geo.box("n", (29.9, 30, 40), (27.25, F, SLOT), None, 0)], k)  # finger notch above the slot: 15 mm deep
    ramp = [(F - 2, SLOT + 0.1), (F + 14.8, SLOT + 0.1), (F + 14.8, SLOT - 3.5), (F + 6.0, 30.0), (F + 2.2, 28.6), (F + 2.2, LOW - 1), (F - 2, LOW - 1)]
    geo.cut(face, [geo.prism("n", ramp, "x", 12.35, 42.15, None)], k)
    geo.cut(face, [geo.box("j", (2 * W2 + 4, 1.6, 3.1), (0, F, SLOT - 1.7), None, 0)], k)
    geo.cut(face, [geo.box("slot", (137.8, 42, 3.1), (15.7, F, SLOT - 1.7), None, 0)], m["void"])
    geo.shade(face, math.radians(28))
    p.append(face)
    for x, c, s in ((-89.3, "ledred", "dPOWER"), (-68.4, "ledoff", "dDRIVE")):
        p.append(geo.box("lamp" + s, (15.6, 1.2, 2.6), (x, F + 0.95, SLOT - 1.45), m[c], 0.2, 1))
        p.append(wide(m, arts, s, 14.8 if s == "dPOWER" else 13.9, (x, F - 0.06, SLOT - 6.2)))
    # lever shown closed: a flat bar with a thicker pad at its lower end
    x = -20.1
    p.append(geo.prism("lever", geo.rrect(9.2, 36.5, 4.4, 5, x, 52.7), "y", F - 6.2, F - 1.4, k, 1.0, 2))
    p.append(geo.cylinder("shaft", 3.2, F - 2, F + 2, "y", k, (x, 62.0), 14))
    p.append(geo.prism("pad", geo.rrect(9.6, 17.4, 4.6, 5, x, 43.0), "y", F - 10.6, F - 6.1, k, 1.4, 3))
    # emblem in a sunk square, name plate
    ex, ez = 93.4, 64.7
    geo.cut(face, [geo.prism("e", geo.rrect(12.3, 12.3, 0.8, 2, ex, ez), "y", F - 1, F + 1.2, None)], k)
    p.append(mark(m, arts, "emblem", 12.0, (ex, F + 1.12, ez)))
    p.append(cbm.rounded(m, arts, "plate1571", 45.4, 9.4, 1.0, (76.1, F - 0.12, 33.8), (1, 0, 0), (0, 0, 1)))
    return p


def _rear(m, arts):
    """Rear face at +y; seen from behind +x is on the left."""
    p = []
    ix, iz, w, h = 75.8, 48.0, 33.5, 22.6
    bez = geo.rrect(w, h, [2.5, 6, 6, 2.5], 4, ix, iz)
    p.append(geo.loft("inlet", [geo.xz(bez, B - 1), geo.xz(bez, B + 1.0), geo.xz(geo.rrect(w - 1.6, h - 1.6, [2, 5.4, 5.4, 2], 4, ix, iz), B + 1.7), geo.xz(geo.rrect(26.4, 17.0, [1.5, 4.6, 4.6, 1.5], 4, ix, iz), B + 1.7), geo.xz(geo.rrect(25.6, 16.2, [1.5, 4.6, 4.6, 1.5], 4, ix, iz), B + 0.06)], m["black"], False, False))
    p.append(geo.box("inletin", (26, 0.3, 16.4), (ix, B - 0.1, iz - 8.2), m["void"], 0))
    for dx, dz in ((-7, -2.0), (7, -2.0), (0, 2.0)):
        p.append(geo.box("pin", (2, 1.2, 4), (ix + dx, B + 0.5, iz + dz - 2), m["steel"], 0.2, 1))
    sx = 36.8
    p.append(geo.box("sw", (15.6, 1.2, 27.4), (sx, B - 0.4, 34.6), m["black"], 0.3, 1))
    rock = [(B - 1, 39.6), (B + 0.9, 39.6), (B + 0.5, 47), (B + 1.4, 52), (B + 4.0, 56.6), (B + 3.4, 57.6), (B - 1, 57.6)]
    p.append(geo.prism("rock", rock, "x", sx - 6.2, sx + 6.2, m["socket"], 0.3, 1))
    p.append(mark(m, arts, "w1-on", 2.6, (sx, B + 0.86, 60.0), (-1, 0, 0)))
    p.append(mark(m, arts, "w0-off", 2.6, (sx, B + 0.86, 37.2), (-1, 0, 0)))
    for x, z in SERIAL:
        p += cbm.din(m, (x, B - 2.4, z), "y", 6, 8.4, 22)
    p.append(geo.box("dip", (7.6, 0.6, 5.4), (25.8, B - 0.2, 12.6), m["void"], 0))
    for dx in (-1.6, 1.6):
        p.append(geo.box("dipk", (1.8, 0.8, 2.0), (25.8 + dx, B - 0.1, 13.2), m["ledoff"], 0))
    return p


def controls(parts, at):
    """The two lamps and the lever of a placed drive whose group is called "drive"."""
    x, y, z = at
    return {
        "lamp_drive_power": {"of": "drive", "parts": named(parts, "lampdPOWER"), "at": (x - 89.3, y + F + 0.4, z + SLOT), "on": "#ff2b1c"},
        "lamp_fd0": {"of": "drive", "parts": named(parts, "lampdDRIVE"), "at": (x - 68.4, y + F + 0.4, z + SLOT), "on": "#46f070"},
        "lever_fd0": {"of": "drive", "parts": named(parts, "lever", "shaft", "pad"), "at": (x - 20.1, y + F - 3.8, z + 62.0),
                      "name": "Disk drive lever", "open": {"axis": (0, -1, 0), "deg": 90, "time": 0.25}},
    }  # fmt: skip


def far(m):
    k = m["case"]
    # the finger notch is modelled here too, or the bake sees into the slot
    out = [geo.loft("f", [_far(2 * W2, F + 15), _far(2 * W2, B)], k), geo.loft("f", [geo.xy(geo.rrect(w, 2 * D2 - 18, 1, 1, 0, 9), z) for w, z in ((177, LOW), (161, 1))], k)]
    for a, b, y, z0, z1 in ((-W2, 12.3, F, LOW, H), (42.2, W2, F, LOW, H), (12.3, 42.2, F + 5, LOW, SLOT - 2)):
        out.append(geo.box("f", (b - a, F + 15.5 - y, z1 - z0), ((a + b) / 2, (y + F + 15.5) / 2, z0), k, 0))
    return out


def _far(w, y):
    return geo.xz([(w / 2, LOW), (w / 2, H), (-w / 2, H), (-w / 2, LOW)], y)


__all__ = ["B", "SERIAL", "controls", "drive", "far", "Vector"]
