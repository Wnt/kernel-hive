"""Card guide, support beam and cables inside the Dell Dimension XPS T500, in the tower's own frame.
Places are in xpst_layout.py; sources: xpst.sources.md, "Inside"."""

from machines import ibm5160_boards as kits
from machines import xpst_layout as lay
from machines.xpst_metal import MOLEX, spot, turned

SLOTS = (159.1, 138.9, 118.8, 98.5, 78.4, 57.7, 36.8)  # middle of each slot's cover, as at the rear


def plate(k, pts, x0, x1, col, back=None):
    """Flat piece between two depths x; pts = (y, z) round its outline."""
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, [*pts[1:], pts[0]], strict=True)) < 0:
        pts = pts[::-1]
    m = len(pts)
    a, b = k._add([(x0, y, z) for y, z in pts]), k._add([(x1, y, z) for y, z in pts])
    k.poly([a + i for i in range(m)][::-1], col)
    k.poly([b + i for i in range(m)], back or col)
    for i in range(m):
        j = (i + 1) % m
        k.poly([a + i, a + j, b + j, b + i], col)


def card_guide(k):
    """Cream moulding in the lower front: seat of the diskette drive above, pocket of the hard drive, fingers for the cards."""
    g, gd = "guide", "guidedark"
    # housing of the diskette drive and of the bracket below it
    plate(k, [(54.8, 200), (54.8, 270), (114, 270), (114, 233), (74, 233), (74, 200)], -77.8, -75.6, g)
    k.bx(-77.8, 34, 54.8, 114, 268, 270.4, g)
    k.bx(30, 32.4, 54.8, 128, 200, 268, g)
    k.bx(-75.6, 30, 55, 128, 233.4, 235.4, g)
    k.bx(-44, 30, 57, 128, 203.6, 205.4, g)
    k.bx(-75.6, 32, 54.8, 56.6, 200, 234, gd)
    # snap tabs in the bright flange at the front
    for z in (182, 48):
        k.bx(-78.9, -76, 38, 58, z, z + 18, g)
        k.bx(-79.2, -78.9, 40, 49, z + 3, z + 15, g)
    # pocket of the hard drive
    k.bx(-77.6, 34, 54.8, 56.6, 32, 200, gd)
    k.bx(30, 32.4, 56.6, 92, 32, 200, g)
    k.bx(-77.6, 32.4, 54.8, 100, 30, 32.4, g)
    k.bx(-46, -4, 41.6, 54.8, 170, 216, gd)  # seat of the small board, reaching forward to the buttons
    # wall of fingers between disk and cards: a gap for every card, between the gaps a block with a pointed window
    y0, y1 = 94.0, 132.0
    k.bx(-77.6, 32.4, y0, y0 + 2.4, 32, 190, g)
    k.bx(-77.8, 24, y0, 126, 172, 190, g)
    edge = [z + 4.6 for z in SLOTS[1:]] + [SLOTS[-1] - 9.5]
    for hi, lo in zip(edge, edge[1:], strict=False):
        lo, hi = max(lo + 2.2, 31), hi - 2.2
        zm, w = (lo + hi) / 2, (hi - lo) / 2
        outer = [(y1, zm - w), (y1, zm + w), (y0 + 5, zm + w), (y0, zm + w + 2), (y0, zm - w - 2), (y0 + 5, zm - w)]
        q = w - 2.4
        inner = [
            (y1 - 2.4, zm - q),
            (y1 - 2.4, zm + q),
            (y0 + 14, zm + q),
            (y0 + 7.5, zm + q * 0.4),
            (y0 + 7.5, zm - q * 0.4),
            (y0 + 14, zm - q),
        ]
        for x, back in ((-78.6, False), (-76.2, True)):
            a, c = k._add([(x, *p) for p in outer]), k._add([(x, *p) for p in inner])
            for i in range(6):
                j = (i + 1) % 6
                f = [a + i, a + j, c + j, c + i]
                k.poly(f if back else f[::-1], g)
        for ring, turned_in in ((outer, False), (inner, True)):  # walls running in towards the board
            m = k._add([(x, *p) for p in ring for x in (-78.6, 18)])
            for i in range(6):
                j = (i + 1) % 6
                f = [m + 2 * i, m + 2 * j, m + 2 * j + 1, m + 2 * i + 1]
                k.poly(f[::-1] if turned_in else f, gd if turned_in else g)
        k.bx(-76, 18, y0 + 20, y0 + 21.6, zm - q, zm + q, g)  # cross web inside the window
    k.bx(-78, -75.6, y0 - 8, y0 + 2, 34, 176, g)
    # control panel: small board behind the buttons, its ribbon to the system board
    k.bx(-46, -4, 40, 41.6, 160, 226, "pcbg")
    for z in (204, 166):
        k.bx(-30, -20, 36.6, 40, z - 5, z + 5, "chip")
    x, y, z = spot(*lay.PANEL, 6)
    long_ribbon(k, [((-6, 43, 196), (0, 0, 1)), ((12, 45.4, 196), (0, 0, 1)), ((38, 60, 197), (0, 0, 1)), ((52, 120, 204), (0, 0, 1)), ((62, 190, z - 2), (0, 0, 1)), ((48, y - 5, z), (0, 0, 1)), ((x - 2, y, z), (0, 0, 1))],
           "ribbon_cp", 20)  # fmt: skip
    k.bx(x - 4, x + 4, y - 3, y + 3, z - 11, z + 11, "black")


def beam(k):
    """Bar across the open side: hinged tabs at the rear, a lock tab at the front."""
    y0, y1, z0, z1 = lay.BEAM
    k.bx(-79.2, -78.4, y0, y1, z0, z1, "zinc", xn="beam", xp="zinc")
    k.bx(-79.2, -72, 62, 402, z0, z0 + 0.8, "zinc")
    k.bx(-79.2, -72, 62, 402, z1 - 0.8, z1, "zinc")
    k.bx(-78.4, -70, y1 - 0.8, y1, z0 + 3, z1 - 3, "zinc")
    k.bx(-78.4, -73, y0, y0 + 0.8, z0 + 4, z1 - 4, "zinc")
    turned(k, -79.2, 57, (z0 + z1) / 2, [(2.2, 0), (2.2, 0.15)], "steel")


# --- cables -----------------------------------------------------------------------------------


def long_ribbon(k, path, rect, w, faces=6):
    """Ribbon whose print runs along it once, so that its word can be read; path = (point, direction of its width)."""
    pts = kits.smooth([p for p, _ in path], faces)
    side = [v.normalized() * (w / 2) for v in kits.smooth([s for _, s in path], faces)]
    u0, v0, u1, v1 = k.rects[rect][0]
    far = [0.0]
    for a, b in zip(pts, pts[1:], strict=False):
        far.append(far[-1] + (b - a).length)
    us = [u0 + (u1 - u0) * f / far[-1] for f in far]
    for lift in (0.0, 0.8):
        rows = []
        for i, (p, s) in enumerate(zip(pts, side, strict=True)):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            out = d.cross(s).normalized() * lift
            rows.append(k._add([p - s + out, p + s + out]))
        for i, (a, b) in enumerate(zip(rows, rows[1:], strict=False)):
            q = [a, a + 1, b + 1, b]
            uv = [(us[i], v0), (us[i], v1), (us[i + 1], v1), (us[i + 1], v0)]
            k.poly(q[::-1] if lift else q, uv[::-1] if lift else uv)


def drive_cables(k):
    """Three ribbons, each with its plugs, and the brown sound lead of the optical drive (U1)."""
    X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
    diag = (0.6, 0, 0.8)
    x, y, z = spot(*lay.IDE[1], 0)
    k.bx(x - 14, x - 5, y - 3.4, y + 3.4, z - 29, z + 29, "black")
    long_ribbon(k, [((x - 14, y, z), Z), ((34, y + 2, z - 2), Z), ((0, y + 8, z + 4), (0, 0.5, 0.86)), ((-26, y + 16, z + 34), Y), ((-34, 262, 280), Y), ((-26, 258, 330), (0.6, 0.8, 0)), ((-8, 262, 368), X), ((-2, 246, 385), X), ((-2, 239, 386.5), X)],
                "ribbon_cd", 50.8)  # fmt: skip
    k.bx(-30, 26, 230, 239, 382, 391, "black")
    x, y, z = spot(*lay.IDE[0], 0)
    k.bx(x - 14, x - 5, y - 3.4, y + 3.4, z - 29, z + 29, "black")
    long_ribbon(k, [((x - 14, y, z), Z), ((38, y - 8, z - 1), Z), ((16, y - 24, z - 6), Z), ((0, 180, z - 6), diag), ((-2, 152, 194), X), ((0, 104, 199), X), ((1.5, 78, 199), X), ((1.5, 67, 192), X)], "ribbon_hd", 50.8)  # fmt: skip
    k.bx(-26, 29, 62, 71, 184.4, 193, "black")
    x, y, z = spot(*lay.FLOPPY, 0)
    k.bx(x - 14, x - 5, y - 3.4, y + 3.4, z - 25, z + 25, "black")
    k.band([((x - 14, y, z), Z), ((38, y - 8, z), Z), ((10, 212, z - 6), diag), ((-18, 204, 250), X), ((-20, 186, 246), X), ((-20, 172, 245), X)], "ribbon_fd", 43)  # fmt: skip
    k.bx(-45, 5, 167, 173, 240, 250, "black")
    # sound of the optical drive to the board behind the cards
    x, y, z = spot(*lay.CDIN, 8)
    k.lead([(46, 238, 383), (45, 254, 376), (24, 274, 360), (-20, 283, 340), (-42, 282, 300), (-48, 286, 250), (-48, 304, 206), (-28, 356, 184), (6, 397, 172), (36, 400, z + 1), (x - 2, y, z)], 1.9, "wbrown", 7, 6)  # fmt: skip
    k.bx(x - 4, x + 5, y - 2.8, y + 2.8, z - 6, z + 6, "black")
    k.bx(40, 52, 230, 239, 379, 387, "black")


def power_plugs(k):
    ends = []
    for (p, d), ln, w in ((lay.POWER, 44, 9.6), (lay.POWER3, 26, 9)):
        x, y, z = spot(p, d, 0)
        k.bx(x - 22, x - 6, y - w / 2, y + w / 2, z - ln / 2, z + ln / 2, "nylon")
        k.bx(x - 18, x - 5, y - w / 2 - 2.4, y - w / 2, z - 4, z + 4, "nylon")
        ends.append((x - 22, y, z))
    return ends


def drive_plugs(k):
    cols = ("wyellow", "wblack", "wblack", "wred")
    (ax, ay, az), (bx, by, bz) = MOLEX
    k.bx(ax - 11, ax + 11, ay - 5, ay + 13, az - 5, az + 4, "nylon")
    k.bx(bx - 22, bx, 62, 71, 184.4, 199, "nylon")
    for i, c in enumerate(cols):  # the lead runs on from drive to drive
        d, e = (i - 1.5) * 3.6, (i - 1.5) * 4.0
        k.lead([(ax + d, ay + 13, az), (ax + d * 0.8 - 4, ay + 30 + e, az - 8), (-56 + d * 0.6, 262 + e, 320 - e), (-58 + d * 0.5, 252 + e, 250 - e), (-62 + d * 0.5, 200 + e, 212), (-61 + d, 130 + e, 202), (bx - 11 + d, 82, 203), (bx - 11 + d, 68, 203), (bx - 11 + d, 66.5, 199)], 1.05, c, 5, 6)  # fmt: skip
