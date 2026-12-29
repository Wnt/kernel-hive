"""Front of the rx2660: the grey bezel with its louvres, the slim DVD drive, display and USB socket, the diagnostic panel, lamps and
buttons, the disk bay with two disks and six blanks, and both rack ears. x and z were read from a photo squared up over a millimetre
grid (SCALED); depths are ESTIMATE unless rx2660.sources.md says otherwise."""

import math

import geo
import ports

from machines import rx2660_live as live
from machines.rx2660_art import PX, PZ
from machines.rx2660_kit import (
    BAY0,
    BAYP,
    BEZEL,
    DISKS,
    EAR,
    F,
    SEAM,
    X,
    block,
    disc,
    flip,
    ink,
    paint,
    pic,
    rect,
    screw,
    sheet,
    turned,
)

THICK = 11.0  # depth of the bezel's edge
GRILLE = (-201.0, -8.6, 26.4, 80.4)
DVD = (-195.0, -62.4, 3.2, 18.2)
VGA = (-41.8, 13.4)
USB = (-13.2, 0.2, 4.2, 18.8)
DRIVES = (65.2, 209.0, 3.8, 81.6)
POWER = (49.8, 16.4)
LAMPS = ((19.6, "beat", 1.7), (26.0, "inside", 2.7), (32.4, "outside", 2.4), (38.8, "net", 2.2))


def say(m, arts, name, h, x, z, y=F):
    return ink(m, arts, name, h, (x, y - 0.1, z), X)


def front(m, arts, by):
    p, k, e = by["bezel"], m["black"], m["bezel"]
    vga = geo.rrect(35.6, 13.4, 6.6, 6, *VGA)
    lamp_holes = [disc(x, 11.6, 1.35, 12) for x, *_ in LAMPS]
    holes = [rect(*GRILLE, 1.4, 3), rect(*DVD, 0.5), vga, rect(-209.8, -199.6, 9.4, 13.6, 0.4), rect(*USB, 0.5), rect(PX[0] - 0.7, PX[1] + 0.7, PZ[0] - 0.7, PZ[1] + 0.7, 1.0),
             disc(11.8, 13.4, 3.1, 20), disc(*POWER, 7.2, 32), rect(*DRIVES, 0.8), *lamp_holes]  # fmt: skip
    p.append(sheet("bezel", rect(-BEZEL, BEZEL, 0.6, 84.4), holes, F, F + THICK, e))
    # rounded upper edge and the strip that runs back to the sheet metal
    top = [
        (F, 84.4),
        (F + 0.3, 85.2),
        (F + 0.9, 85.8),
        (F + 1.7, 86.1),
        (F + 11.5, 86.1),
        (F + 11.5, 84.9),
        (F + THICK, 84.4),
    ]
    p.append(geo.prism("beztop", top, "x", -BEZEL, BEZEL, e))
    louvres(m, p)
    small(m, arts, p)
    p += live.lamps(m, arts, LAMPS, POWER)
    for x, n, h in LAMPS:
        p.append(say(m, arts, n, h, x, 16.4))
    p.append(say(m, arts, "uid", 1.75, 11.8, 18.6))
    p.append(pic(m, arts, "panel", *PX, *PZ, F + 0.5))
    p.append(block("panelb", PX[0] - 0.8, PX[1] + 0.8, F + 0.9, F + 2, PZ[0] - 0.8, PZ[1] + 0.8, m["dark"]))
    for i in range(8):
        p.append(say(m, arts, f"bay{i + 1}", 2.9, BAY0 + BAYP * i + 1.6, 83.2))
    moving, still = live.drawer(m, arts, DVD, F + 0.9)
    by["dvd"] += moving + still
    cage(m, by["cage"])
    for i in range(8):
        x = BAY0 + BAYP * i
        by["drives"] += carrier(m, arts, x, i) if i < DISKS else blank(m, x)
    for s in (-1, 1):
        by["ears"] += ear(m, arts, s)
    by["fill"].append(block("fill_front", -214, 62, F + 60, F + 61, 20.5, 84, k))


def louvres(m, p):
    """Eight fixed slats with rounded noses, a post in the middle of the opening and the dark behind."""
    e, (x0, x1, z0, z1) = m["bezel"], GRILLE
    for i in range(8):
        z = z0 + (i + 1) * (z1 - z0) / 9
        prof = [
            (F + 9.5, z + 1.9),
            (F + 2.2, z + 1.5),
            (F + 1.2, z + 1.05),
            (F + 0.7, z + 0.2),
            (F + 0.9, z - 0.6),
            (F + 1.7, z - 1.2),
            (F + 9.5, z - 0.6),
        ]
        o = geo.prism("slat", prof, "x", x0 + 2.4, x1 - 2.4, e)
        geo.shade(o, math.radians(50))
        p.append(o)
    for a, b in ((x0 - 0.1, x0 + 2.6), (x1 - 2.6, x1 + 0.1)):
        p.append(block("slatend", a, b, F + 2.6, F + 9.5, z0, z1, m["dark"]))
    p.append(block("slatpost", -105.6, -103.8, F + 7, F + 9.4, z0, z1, e))
    p.append(block("grilleb", x0 - 1, x1 + 1, F + 14, F + 15, z0 - 1, z1 + 1, m["dark"]))
    for a, b in ((z0 - 1.4, z0 - 0.2), (z1 + 0.2, z1 + 1.4)):
        p.append(block("grilleb", x0 - 1, x1 + 1, F + 9, F + 15, a, b, m["dark"]))


def small(m, arts, p):
    """Sockets, pull tab, sticker."""
    dark = m["dark"]
    x, z = VGA
    p.append(block("vgab", x - 19, x + 19, F + 6.2, F + 7.2, z - 7.4, z + 7.4, dark))
    p += flip(ports.dsub(m, arts, 9, -x, z, -F - 6.2, "vga"))
    p.append(say(m, arts, "screen", 2.6, x, 23.0))
    # one USB socket; the lower half of the opening is closed by a grey cover, as in the photo
    x0, x1, z0, z1 = USB
    p.append(block("usbcover", x0 + 0.35, x1 - 0.35, F + 0.15, F + 1.4, z0 + 0.35, 11.7, m["bezel"], 0.2))
    p.append(block("usbb", x0 - 0.3, x1 + 0.3, F + 9.6, F + 10.6, z0 - 0.3, z1 + 0.3, dark))
    c = (x0 + x1) / 2
    p.append(block("ushell", x0 + 0.2, x1 - 0.2, F + 0.8, F + 9.6, 12.0, 12.5, m["steel"]))
    p.append(block("ushell", x0 + 0.2, x1 - 0.2, F + 0.8, F + 9.6, 18.1, 18.6, m["steel"]))
    p.append(paint(block("tongue", c - 5.6, c + 5.6, F + 1.6, F + 9.6, 15.9, 17.4, None, 0.2), m, arts, "tongue"))
    for i in range(4):
        q = c - 3.6 + 2.4 * i
        p.append(paint(block("pin", q - 0.5, q + 0.5, F + 2.2, F + 9, 15.6, 15.95, None), m, arts, "gold"))
    p.append(say(m, arts, "usb", 2.5, 4.4, 17.0))
    # pull tab with the service information
    p.append(block("pulltab", -209.4, -200.0, F + 0.9, F + 8, 9.8, 13.2, m["black"], 0.5))
    p.append(say(m, arts, "eject", 1.7, -204.6, 15.6))
    p.append(pic(m, arts, "itanium", -219.6, -211.2, 2.0, 12.7, F - 0.12))


def cage(m, p):
    """What shows of the disk cage: steel lip above the bays, dark walls, floor."""
    x0, x1, z0, z1 = DRIVES
    for i in range(8):
        x = BAY0 + BAYP * i
        p.append(block("cagelip", x - 6.9, x + 6.9, F + 2.2, F + 14, 80.9, 81.7, m["steel"]))
    for i in range(9):
        x = BAY0 + BAYP * (i - 0.5)
        p.append(block("cagewall", x - 0.5, x + 0.5, F + 5.0, F + 118, z0, z1, m["dark"]))
    p.append(block("cagefloor", x0, x1, F + 3, F + 118, z0 - 1.0, z0, m["dark"]))
    p.append(block("cageroof", x0, x1, F + 3, F + 118, z1, z1 + 1.0, m["dark"]))
    p.append(block("fill_cage", x0, x1, F + 19, F + 20, z0 - 1, z1 + 1, m["dark"]))


def shoe(m, x, y, z0, z1, u0, u1, deep=9.0):
    """Finger tab of a carrier: block with a rounded nose."""
    prof = [
        (y + deep, z0),
        (y + 0.8, z0),
        (y + 0.15, z0 + 0.5),
        (y, z0 + 1.2),
        (y + 0.2, z1 - 0.8),
        (y + 0.9, z1),
        (y + deep, z1),
    ]
    return geo.prism("tab", prof, "x", x + u0, x + u1, m["black"])


def blade(m, name, x, y, z0, z1, u0, u1, bulge=1.8):
    """Slightly bowed lever."""
    n = 8
    pts = [(y + bulge * 4 * (t - 0.5) ** 2, z0 + (z1 - z0) * t) for t in (i / n for i in range(n + 1))]
    o = geo.prism(name, [*pts, (y + 6.0, z1), (y + 6.0, z0)], "x", x + u0, x + u1, m["black"])
    geo.shade(o, math.radians(35))
    return o


def blank(m, x):
    """Blank of an empty bay, after the close photo of bays 5 to 8: open frame above with a tab, bowed bar, tab, foot, six air holes."""
    k, y = m["black"], F + 1.8
    lo, hi, w = 4.6, 80.3, 6.9
    frame = [
        (x - w, 62.0),
        (x - w, hi - 1.0),
        (x - w + 1.0, hi),
        (x + w - 1.0, hi),
        (x + w, hi - 1.0),
        (x + w, 62.0),
        (x + w - 1.5, 62.0),
        (x + w - 1.5, hi - 3.0),
        (x - w + 1.5, hi - 3.0),
        (x - w + 1.5, 62.0),
    ]
    p = [sheet("bframe", frame, [], y, y + 16, k)]
    p.append(block("bback", x - w, x + w, y + 16, y + 17, lo, hi - 1, m["dark"]))
    p.append(shoe(m, x, y - 0.4, 65.6, 70.2, -w, 2.2, 16))
    p.append(block("bshelf", x + 2.0, x + w - 1.2, y + 6, y + 16, 66.4, 67.6, k))
    p.append(blade(m, "bbar", x, y - 0.2, 21.8, 63.6, -5.6, 3.4))
    p.append(block("bside", x + 4.4, x + w, y + 4.5, y + 16, 17.6, 62.0, k))
    p.append(shoe(m, x, y - 0.6, 14.8, 19.0, -5.6, 2.6, 16))
    holes = [
        disc(x + a, z, 0.85, 8)
        for a, z in ((3.9, 16.4), (5.7, 15.2), (3.9, 13.6), (5.7, 12.4), (3.9, 10.8), (5.7, 9.8))
    ]
    p.append(sheet("bvent", rect(x + 2.4, x + w, 8.6, 18.2), holes, y + 3.0, y + 4.2, k))
    for a, b in ((-w, -4.6), (4.6, w)):
        p.append(block("bfoot", x + a, x + b, y - 0.2, y + 8, lo, 12.0, k, 0.5))
    p.append(block("bfoot", x - 4.6, x + 4.6, y + 0.4, y + 8, lo, 9.0, k, 0.4))
    return p


def carrier(m, arts, x, i):
    """72 GB SAS disk in its carrier (AD141A): label plate above, bowed lever, maroon catch, two lamp windows at the foot."""
    k, y, w = m["black"], F + 1.8, 7.1
    holes = [rect(x - 5.4, x + 5.4, 12.0, 66.0, 0.6), *[disc(x + s * 2.4, 7.2, 1.0, 10) for s in (-1, 1)]]
    p = [sheet("cframe", rect(x - w, x + w, 4.4, 80.4, 0.8), holes, y, y + 11, k)]
    p.append(block("cback", x - w, x + w, y + 11, y + 12, 4.4, 80.4, m["dark"]))
    p.append(block("cplate", x - 6.9, x + 6.9, y - 2.0, y + 1, 66.2, 80.2, k, 0.5))
    p.append(pic(m, arts, "disklabel", x - 6.6, x + 6.6, 66.5, 79.9, y - 2.1))
    p.append(blade(m, "clever", x, y - 1.4, 25.4, 65.6, -4.9, 4.9, 1.2))
    p.append(paint(shoe(m, x, y - 1.4, 13.6, 24.6, -4.7, 4.7, 9), m, arts, "maroon"))
    p += live.disk_lamps(m, arts, i, x, y)
    return p


def ear(m, arts, s):
    """Rack ear: rounded head, the plate with badge or name, and the quick-release lever in its frame."""
    e = m["bezel"]
    y0, y1 = F - 1.6, F + 33.0
    a, b = BEZEL + 0.7, EAR
    p = []

    def shell(name, u0, u1, z0, z1, ya, r=1.2, soft=0.5):
        rows = [(soft, z0), (0, z0 + soft), (0, z1 - soft), (soft, z1)]
        lps = []
        for i, z in rows:
            pts = geo.rrect(u1 - u0 - 2 * i, y1 - ya - i, max(r - i, 0.2), 3, (u0 + u1) / 2, (ya + i + y1) / 2)
            lps.append(geo.xy([(s * u, v) for u, v in pts], z))
        return geo.loft(name, lps, e)

    head = [(y1, 79.2), (y0, 79.2), (y0, 82.6), (y0 + 0.7, 84.8), (y0 + 2.2, 86.4), (y0 + 4.6, 87.2), (y1, 87.2)]
    h = geo.prism("earhead", head, "x", s * a, s * b, e)
    geo.shade(h, math.radians(40))
    p.append(h)
    p.append(shell("earplate", a, b, 68.4, 78.8, y0 + 0.3))
    p.append(block("eargap", s * (a + 0.8), s * (b - 0.8), y0 + 1.4, y1 - 1, 0.6, 80, m["dark"]))
    # frame of the lever with the finger pocket above it
    u0, u1 = a + 0.9, b - 2.2
    frame = rect(s * a, s * b, 0.4, 68.0, 0.6)
    well = [(s * u, z) for u, z in ((u0, 9.4), (u1, 9.4), (u1, 63.6), (u1 - 0.6, 65.2), (u1 - 2.2, 66.2), (u0, 66.2))]
    p.append(sheet("earframe", frame, [well], y0 + 0.4, y0 + 13, e))
    p.append(block("earside", s * (b - 0.9), s * b, y0 + 8, y1, 0.4, 68.0, e))
    p.append(block("earside", s * a, s * (a + 0.9), y0 + 8, y1, 0.4, 68.0, e))
    p.append(block("earpocket", s * u0, s * u1, y0 + 12, y0 + 13, 9.4, 66.4, m["dark"]))
    lps = []
    for i, z in (
        (1.6, 9.9),
        (0.2, 11.0),
        (-0.5, 24.0),
        (-0.9, 38.0),
        (-0.7, 50.0),
        (0.0, 55.6),
        (0.9, 57.0),
        (2.6, 57.5),
    ):
        pts = geo.rrect(u1 - u0 - 0.7, 11.0 - i, 1.0, 3, (u0 + u1) / 2, y0 + (11.0 + i) / 2 + 0.3)
        lps.append(geo.xy([(s * u, v) for u, v in pts], z))
    lever = geo.loft("earlever", lps, e)
    geo.shade(lever, math.radians(40))
    p.append(lever)
    c = s * (a + b) / 2
    if s < 0:
        p.append(pic(m, arts, "badge", c - 7.3, c + 7.3, 69.0, 78.4, y0 + 0.14))
    else:
        p.append(ink(m, arts, "name", 7.9, (c, y0 + 0.16, 73.6), X))
    # steel flange behind the plastic, with the rail's thumb screw hidden behind the lever
    p.append(block("earflange", s * 214, s * (b - 1.0), y1, y1 + 1.4, 1.0, 85.0, m["galv"]))
    return p


__all__ = ["SEAM", "front", "screw", "turned"]
