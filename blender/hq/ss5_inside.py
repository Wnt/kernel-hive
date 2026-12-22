"""SPARCstation 5 that opens: hollow case, drives, power supply, main board, two SBus cards.

Outside faces come from sun.py and sun_ports.py, so the closed and the open machine match; places
of everything on the boards from ss5_layout.py, prints from ss5_inside_art.py.

MEASURED  main board, cards and drives from rectified video frames (see ss5_layout.py); ports and
          case from the closed model.
SCALED    chassis, walls between the bays, lid lining: FLsMmtQOBzs 04m45s, m9TKNoeuJEI 06m20s,
          06m30s and 10m40s, wRVXdr3ESqc 04m20s.  Drive bracket: ebay 165139958288/01-08.
          Power supply: 167728737862/01-03 and FLsMmtQOBzs 04m40s.  Speaker: m9TKNoeuJEI 10m40s.
ESTIMATED heights of parts on the boards, sheet thickness, floppy drive body, drive backplane
          behind its connector, underside of everything.  Slot 1 is empty as in 407374524036/11.
"""

import math

import bits
import geo
import openable as op
import pipeline as pl
import ports as pt
import ss5_layout as lay
import sun
import sun_ports as sp
from commodore import swatch

W, D = sun.W, sun.D
F, B = -D / 2, D / 2
ZB, ZC = lay.ZB, lay.ZC
STEPS = (
    "Loosen the captive screws",
    "Lift off the cover",
    "Take out the drives",
    "Unplug the cables",
    "Lift out the power supply",
    "Take off the rear panel",
    "Pull the SBus cards and the memory",
    "Lift out the main board",
    "Pull the socketed chips",
)


def materials(a):
    return {
        **sun.materials(a),
        "boards": pl.material("boards", "#ffffff", 0.44, tex=f"{a}/ss5_boards.png"),
        "bits": pl.material("bits", "#ffffff", 0.5, tex=f"{a}/ss5_inside.png"),
        "zinc": pl.material("zinc", "#c9cdd0", 0.31, 0.82, tex=f"{a}/ss5_zinc.png"),
        "psu": pl.material("psubox", "#858f89", 0.4, 0.45),
        "clear": pl.material("clear", "#ffffff", 0.12, tex=f"{a}/ss5_clear.png", blend=True),
    }


# --- small parts, built with bits.Kit in the frame set by k.at --------------


def legs(k, n, span, edge, zs, out, foot, wide=0.5, sides=(0, 1, 2, 3)):
    """Rows of leads. Side 0 is +x, then counter-clockwise; edge = half body along x and y."""
    for s in sides:
        c, q = ((1, 0), (0, 1), (-1, 0), (0, -1))[s], ((0, 1), (-1, 0), (0, -1), (1, 0))[s]
        e, ln = edge[s % 2], span[s % 2]
        h = ln / n * wide / 2
        for i in range(n):
            t = ((i + 0.5) / n - 0.5) * ln

            def at(o, v, z, t=t):
                return (c[0] * (e + o) + q[0] * (t + v), c[1] * (e + o) + q[1] * (t + v), z)

            b = k._add([at(-0.1, -h, zs), at(-0.1, h, zs), at(out, -h, zs * 0.86), at(out, h, zs * 0.86),
                        at(out + (0.25 if foot else 0), -h, 0.08), at(out + (0.25 if foot else 0), h, 0.08)])  # fmt: skip
            k.poly([b, b + 2, b + 3, b + 1], "tin")
            k.poly([b + 2, b + 4, b + 5, b + 3], "tin")
            if foot:
                f = k._add([at(out + 0.25 + foot, -h, 0.05), at(out + 0.25 + foot, h, 0.05)])
                k.poly([b + 4, f, f + 1, b + 5], "tin")


def chip(k, ref, q):
    (_, _, w, h), kind, n, tall, _, _ = q
    if kind == "qfp":
        legs(k, n, (h * 0.93, w * 0.93), (w / 2, h / 2), tall * 0.5, 0.7, 0.9)
    elif kind == "plcc":
        a = n if w <= h * 1.02 else round(n * w / h)
        legs(k, a, (h * 0.86, w * 0.86), (w / 2, h / 2), tall * 0.62, 0.32, 0, 0.62)
    else:
        legs(k, n, (h * 0.9, w * 0.9), (w / 2, h / 2), tall * 0.5, 0.5, 0.7, 0.42, (0, 2) if kind == "soh" else (1, 3))
    k.box(w, h, tall * 0.5, "chip", z=0.25, taper=-0.12)
    k.box(w, h, tall * 0.5, "chip", z=0.25 + tall * 0.5, taper=0.18, top=ref)


def tant(k, w, h, tall=2.7):
    along = w > h
    a, b = max(w, h) * 0.8, min(w, h) * 0.9
    s = k.m
    if not along:
        k.m = s @ bits.Matrix.Rotation(math.pi / 2, 4, "Z")
    k.box(a, b, tall * 0.5, "tant", z=0.15)
    k.box(a, b, tall * 0.5, "tant", z=0.15 + tall * 0.5, taper=0.16)
    k.box(a * 0.13, b * 0.86, 0.04, "tantmark", x=-a * 0.36, z=0.13 + tall)
    k.box(a * 0.4, b * 0.12, 0.03, "tantmark", x=a * 0.1, y=b * 0.15, z=0.13 + tall)
    for q in (-1, 1):
        k.box(a * 0.13, b * 0.72, tall * 0.55, "tin", x=q * a * 0.54, z=0.05)
    k.m = s


def small(k, along, ln=3.0, wd=1.7, dark=False, tall=0.75):
    a, b = (ln, wd) if along else (wd, ln)
    k.box(a, b, tall, "tin", z=0.05)
    k.box(a * (0.58 if along else 1.02), b * (1.02 if along else 0.58), tall + 0.05, "smdr" if dark else "smdc", z=0.05)


def crystal(k, along, ln=11.0, tall=3.4):
    s = k.m
    if not along:
        k.m = s @ bits.Matrix.Rotation(math.pi / 2, 4, "Z")
    r = 2.0
    for f, z0, z1 in ((1.2, 0.2, 0.8), (1.0, 0.8, tall)):
        pts = []
        for i in range(20):
            t = 2 * math.pi * i / 20
            pts.append((math.copysign(ln / 2 - r, math.cos(t)) + r * f * math.cos(t), r * f * math.sin(t)))
        lo, md = k._add([(x, y, z0) for x, y in pts]), k._add([(x, y, z1 - 0.4) for x, y in pts])
        hi = k._add([(x * 0.95, y * 0.84, z1) for x, y in pts])
        for i in range(20):
            j = (i + 1) % 20
            k.poly([lo + i, lo + j, md + j, md + i], "crystal")
            k.poly([md + i, md + j, hi + j, hi + i], "crystal")
        k.poly([hi + i for i in range(20)], "crystal")
    k.m = s


def can(k):
    """Aluminium surface mount electrolytic on its black foot."""
    k.box(4.3, 4.3, 0.9, "black", z=0.1)
    k.tube([(1.75, 1.0), (2.0, 1.3), (2.0, 5.0), (1.75, 5.4)], "captop", "z", 12)
    k.box(1.1, 2.6, 0.05, "black", x=-1.1, z=5.4)


def power(k, w, h, side):
    """Three-legged regulator lying on its tab; legs to the l, r or u of the reading direction."""
    s = k.m
    k.m = s @ bits.Matrix.Rotation(math.radians({"l": 180, "r": 0, "u": 90}[side]), 4, "Z")
    ln, wd = (w, h) if side in "lr" else (h, w)
    k.box(ln * 0.16, wd * 0.96, 1.3, "tin", x=-ln * 0.44, z=0.1)
    k.box(ln * 0.6, wd * 0.96, 4.2, "transistor", x=-ln * 0.08, z=0.1, taper=0.3)
    for q in (-1, 0, 1):
        k.box(ln * 0.12, wd * 0.12, 0.8, "tin", x=ln * 0.27, y=q * wd * 0.3, z=1.6)
        k.box(ln * 0.14, wd * 0.12, 0.7, "tin", x=ln * 0.4, y=q * wd * 0.3, z=0.05)
    k.m = s


def header(k, cols, rows, pin=5.6):
    k.box(cols * 2.54, rows * 2.54, 2.4, "black", z=0.05)
    for i in range(cols):
        for j in range(rows):
            k.box(0.66, 0.66, pin, "gold", x=(i - (cols - 1) / 2) * 2.54, y=(j - (rows - 1) / 2) * 2.54, z=2.4)


def shroud(k, w, d, h, col, wall=1.0, z=0.0, floor=1.6):
    """Open box header."""
    for q in (-1, 1):
        k.box(w, wall, h, col, y=q * (d - wall) / 2, z=z)
        k.box(wall, d - 2 * wall, h, col, x=q * (w - wall) / 2, z=z)
    k.box(w - 2 * wall, d - 2 * wall, floor, col, z=z)


def turned_top(k, r, z, rect, n=48):
    u0, v0, u1, v1 = k.rects[rect][0]
    c = pt.circle(1, n)
    i = k._add([(r * x, r * y, z) for x, y in c])
    k.poly(
        list(range(i, i + n)),
        [((u0 + u1) / 2 + x * (u1 - u0) * 0.495, (v0 + v1) / 2 + y * (v1 - v0) * 0.495) for x, y in c],
    )


def smooth(pts, per=6):
    """Catmull-Rom through the points."""
    v = [geo.Vector(p) for p in pts]
    v = [2 * v[0] - v[1], *v, 2 * v[-1] - v[-2]]
    out = []
    for a, b, c, d in zip(v, v[1:], v[2:], v[3:], strict=False):
        for i in range(per):
            t = i / per
            out.append(
                0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3)
            )
    return [*out, v[-2]]


def cable(k, pts, r, col, n=8, per=6):
    k.wire(smooth(pts, per), r, col, n)


# --- boards -----------------------------------------------------------------


def plate(m, br, name, rect, x0, x1, y0, y1, ztop, flip=False, thick=1.6):
    """Circuit board: picture on top. `flip`: drawn as read from the rear, so its right is -x."""
    ob = geo.prism("bits_" + name, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], "z", ztop - thick, ztop, m["boards"])
    lay_ = pl.layer(ob.data, "art").data
    u0, v0, u1, v1 = br[rect]
    for f in ob.data.polygons:
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            if f.normal.z > 0.5:
                s, t = (c.x - x0) / (x1 - x0), (c.y - y0) / (y1 - y0)
                if flip:
                    s, t = 1 - s, 1 - t
                lay_[li].uv = (u0 + (u1 - u0) * s, v0 + (v1 - v0) * t)
            else:
                lay_[li].uv = br["under" if f.normal.z < -0.5 else "edge"]
    return ob


def sbus_socket(k, x, y):
    """96-way socket with the two pale nylon posts that hold the card."""
    k.at(x, y, ZB, 180)
    k.box(77, 9.6, 4.2, "socket", z=0.1)
    k.box(66.5, 7.4, 6.6, "socket", z=4.3, top="sbus")
    for s in (-1, 1):
        k.box(4.6, 6.4, 4.4, "socket", x=s * 35.6, z=4.3)
        k.at(x + s * 39.6, y + 0.4, ZB)
        k.box(4.2, 13.6, 3.2, "natural", y=-1.5)
        k.box(3.4, 4.6, 15.4, "natural", y=3.0, z=3.2, taper=0.3)
        k.box(3.4, 6.4, 3.0, "natural", y=-4.4, z=3.2, taper=0.3)
        k.box(4.0, 5.4, 2.4, "natural", y=2.0, z=18.6, taper=0.6)


def dimm_socket(k, y):
    x = -104.4
    k.at(x, y, ZB, 180)
    k.box(141, 6.4, 8.4, "beige", z=0.1, top="slot")
    for s in (-1, 1):
        k.at(x + s * 72.4, y, ZB)
        k.box(8.4, 6.6, 9.4, "latch", z=0.1, taper=0.3)
        k.box(3.6, 5.2, 8.0, "latch", x=s * 0.6, z=9.4, taper=0.5)
        k.box(6.6, 4.6, 2.6, "latch", x=s * 2.2, z=16.4, taper=0.6)


def mainboard(m, uv, rects, br):
    ob = plate(m, br, "main", "main", lay.BX0, lay.BX1, lay.BY0, lay.BY1, ZB, True)
    k = bits.Kit(uv, rects)
    for ref, q in lay.CHIPS.items():
        k.at(q[0][0], q[0][1], ZB, 180)
        chip(k, ref, q)
    for x, y, w, h in lay.TANT:
        k.at(x, y, ZB, 180)
        tant(k, w, h)
    for i, (x, y) in enumerate(lay.CANS):
        k.at(x, y, ZB, 180 + (0, 90, 180)[i % 3])
        can(k)
    for x, y, along in lay.CRYSTALS:
        k.at(x, y, ZB)
        crystal(k, along)
    for x, y, w, h in lay.CLOCKS:
        k.at(x, y, ZB).box(w, h, 2.2, "crystal", z=0.2, taper=0.3)
    for (x, y, w, h), side in lay.POWER:
        k.at(x, y, ZB, 180)
        power(k, w, h, side)
    for i, (px, py, along) in enumerate(lay.SMD):
        if (px, py) in lay.SOLDER_JUMPERS:
            continue
        k.at(*lay.P(px, py), ZB)
        small(k, along, dark=i % 3 == 0)
    for x, y, cols, rows in lay.HEADERS:
        k.at(x, y, ZB)
        header(k, cols, rows)
    amp = (-170.4, 130.3)
    k.at(*amp, ZB, 180)
    legs(k, 7, (6, 17.4), (9.6, 3.2), 2.4, 0.9, 0, 0.4, (1, 3))
    k.box(19.2, 6.4, 3.4, "chip", z=0.6, taper=0.3, top="amp")
    for i in range(3):
        sbus_socket(k, lay.SLOT_X[i], lay.SLOT_Y)
    x, y, w, h = lay.AFX  # second connector of slot 3
    k.at(x, y, ZB, 180).box(w, h, 9.0, "socket", z=0.1, top="afx")
    for y in lay.DIMM_Y:
        dimm_socket(k, y)
    # sockets that stay when their chips come out
    x, y, w, h = lay.BOOT
    k.at(x, y, ZB, 180)
    shroud(k, w, h, 5.0, "socketbrown", 1.7)
    x, y, w, h = lay.NVRAM
    for s in (-1, 1):
        k.at(x, y + s * 7.62, ZB).box(36.4, 3.0, 4.0, "socket", z=0.1)
        for i in range(14):
            k.box(1.2, 1.2, 0.05, "pin", x=(i - 6.5) * 2.54, z=4.1)
    x, y, w = lay.CPU
    k.at(x, y, ZB)
    for s in (-1, 1):
        k.box(w - 1, 9.6, 2.2, "socket", y=s * 16.0, z=0.1)
        k.box(9.6, w - 20.2, 2.2, "socket", x=s * 16.0, z=0.1)
    # power header, drive header, two four-pin headers
    x, y, w, h = lay.POWER_PLUG
    k.at(x, y, ZB)
    shroud(k, w, h, 7.0, "latch", 0.8)
    for i in range(16):
        k.box(0.9, 0.9, 5, "pin", x=(i % 8 - 3.5) * 4.2, y=(i // 8 - 0.5) * 4.2, z=1.6)
    x, y, w, h = lay.FRONT_PLUG
    k.at(x, y, ZB)
    shroud(k, w, h, 8.6, "socket", 1.1)
    for i in range(32):
        k.box(0.64, 0.64, 5, "gold", x=(i % 16 - 7.5) * 2.4, y=(i // 16 - 0.5) * 2.54, z=1.6)
    for x, y in lay.WHITE4:
        k.at(x, y, ZB, 90)
        shroud(k, 13.4, 5.0, 5.6, "latch", 0.7)
        for i in range(4):
            k.box(0.64, 0.64, 4, "pin", x=(i - 1.5) * 2.54, z=1.6)
    sockets_behind(k)
    return [ob, k.make("bits_main", m["bits"])]


def sockets_behind(k):
    """Bodies of the port connectors along the rear edge (08m25s, 07m25s)."""
    y1 = B - 3.4
    for x in (-40.9, -96.7):  # serial ports: black bodies with bent leads
        k.at(x, y1 - 7.4, ZB)
        k.box(40, 11.6, 11.4, "socket", z=0.4, taper=0.4)
        for i in range(13):
            k.wire([((i - 6) * 2.77, -5.4, 8), ((i - 6) * 2.77, -7.6, 7.2), ((i - 6) * 2.77, -8.0, 0)], 0.36)
        for s in (-1, 1):
            k.box(6.2, 7, 9, "tin", x=s * 23.6, y=2, z=0.2, taper=0.6)
    for x in (-146.9, -157.0, -167.1, -177.4):  # audio jacks in folded cans
        k.at(x, y1 - 8.5, ZB)
        k.box(8.8, 15, 12.6, "tin", z=0.2, taper=0.3)
        k.box(6.4, 0.3, 7.4, "zincdark", y=-7.6, z=1.2)
    k.at(-132.6, y1 - 7, ZB).box(14, 12, 12.8, "tin", z=0.2, taper=0.4)
    k.at(-5.2, y1 - 8.5, ZB).box(16.6, 16, 13.4, "socket", z=0.2, taper=0.3)
    k.at(19.7, y1 - 8, ZB).box(29, 15, 19.4, "tin", z=0.2, taper=0.5)  # shield over parallel and AUI
    for i in range(7):
        k.box(1.7, 2.6, 0.05, "black", x=-9 + i * 3, y=2.0 - i % 2 * 5, z=19.6)
    k.at(63.6, y1 - 7, ZB).box(40, 11, 11.6, "socket", z=0.2, taper=0.3)
    for i in range(25):
        k.wire([((i - 12) * 1.4, -5.2, 7.6), ((i - 12) * 1.4, -7.4, 6.4), ((i - 12) * 1.4, -7.8, 0)], 0.26)
    for s in (-1, 1):
        k.box(4.6, 9, 8, "beige", x=s * 22.4, y=1, z=0.2)


def card_plug(k, x0):
    k.at(x0 + lay.CW / 2, lay.SLOT_Y, ZB + 11.0).box(66, 7.2, ZC - 1.6 - ZB - 11.0, "socket", floor=True)


def card(m, uv, rects, br, table, rect, slot, extra):
    x0 = lay.SLOT_X[slot] - lay.CW / 2
    y1 = lay.CARD_Y
    ob = plate(m, br, rect, rect, x0, x0 + lay.CW, y1 - lay.CD, y1 - 0.3, ZC)
    k = bits.Kit(uv, rects)

    def at(u, v, z=ZC, rz=0):
        return k.at(x0 + u, y1 - v, z, rz)

    for ref, q in table["chips"].items():
        at(*q[0][:2])
        chip(k, ref, q)
    for u, v, w, h in table["tant"]:
        at(u, v)
        tant(k, w, h, 2.4)
    for i, (u, v, along) in enumerate(table["smd"]):
        at(u, v)
        small(k, along, 3.2, 1.9, i % 5 == 4, 0.9)
    card_plug(k, x0)
    extra(k, at)
    return [ob, k.make("bits_" + rect, m["bits"])]


def turbogx(k, at):
    t = lay.GX
    # DB13W3 in its black block, with the tinned coaxial tails
    at(39.6, 6.9).box(53, 11.6, 13.4, "socket", z=0.1, taper=0.3)
    for s in (-1, 1):
        at(39.6 + s * 24, 9.4).tube([(1.5, 13.4), (1.5, 14.0), (0.9, 14.2)], "crystal", "z", 10)
    for u in (24.6, 31.4, 53.4):
        at(u, 9.6)
        k.wire([(0, 2.4, 6), (0, -3.4, 5.6), (0, -4.0, 0)], 1.3, "tin", 8)
    for i in range(6):
        at(37 + i * 2.3, 9.6)
        k.wire([(0, 2.6, 6), (0, -3.0, 5.4), (0, -3.4, 0)], 0.3)
    u, v, w, h = t["sink"]  # eight tall fins over the pixel processor
    at(u, v)
    k.box(w, h, 3.0, "ceramic", z=0.6)
    k.box(w - 1, h - 1, 1.6, "black", z=3.6)
    for i in range(8):
        k.box(3.0, h - 0.6, 9.6, "black", x=(i - 3.5) * 5.3, z=5.2, taper=0.5)
    for u, v, w, h in t["cans"]:
        at(u, v).box(w + 1.0, h + 1.0, 0.7, "crystal", z=0.3)
        k.box(w, h, 4.8, "crystal", z=1.0, taper=0.9)
    for u, v in t["coils"]:
        at(u, v).box(3.6, 3.4, 2.4, "smdr", z=0.1, taper=0.2)
        k.box(4.0, 1.4, 1.0, "tin", z=0.05)
    for u, v in t["jumpers"]:
        at(u, v).box(1.6, 3.6, 0.5, "smdr", z=0.05)
    at(42, 136.6).box(83.4, 6.0, 5.4, "black", z=0.1, taper=0.3)  # pull bar across the card's end
    k.box(83.4, 2.2, 2.4, "black", y=1.6, z=5.4)
    for s in (-1, 1):
        k.box(5, 11, 7.4, "black", x=s * 39.2, y=-1.6, z=0.1, taper=0.4)


def scsi(k, at):
    at(42, 8.6).box(80, 13.6, 10.6, "socket", z=0.1, taper=0.3)  # body of the wide socket
    for i in range(17):
        at(12 + i * 3.4, 15.0)
        k.wire([(0, 2, 8.4), (0, -1.2, 7.8), (0, -2.0, 0)], 0.42, "pin", 5)
    for s in (-1, 1):
        at(42 + s * 36, 13.6).box(9, 9, 1.2, "zinc", z=0.1)
        k.tube([(2.4, 1.2), (2.4, 2.4), (1.2, 2.5, "brass")], "brass", "z", 14)
    for u, v in lay.DMA["nets"]:  # resistor networks in gold-coloured housings
        at(u, v)
        legs(k, 8, (10.2, 6), (3.4, 6), 1.2, 0.5, 0.7, 0.42, (0, 2))
        k.box(6.8, 11.6, 2.4, "tan", z=0.25, taper=0.2)


def memory(m, uv, rects, br, y):
    """One module standing in its socket; the same picture serves both faces."""
    x0, x1, z0, z1 = -104.4 - 66.7, -104.4 + 66.7, ZB + 2.6, ZB + 33.6
    ob = geo.prism("bits_dimm", [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], "y", y - 0.65, y + 0.65, m["boards"])
    la = pl.layer(ob.data, "art").data
    u0, v0, u1, v1 = br["dimm"]
    for f in ob.data.polygons:
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            s = (c.x - x0) / (x1 - x0)
            la[li].uv = (
                (u0 + (u1 - u0) * (1 - s if f.normal.y > 0 else s), v0 + (v1 - v0) * (c.z - z0) / (z1 - z0))
                if abs(f.normal.y) > 0.5
                else br["edge"]
            )
    k = bits.Kit(uv, rects)
    for face in (1, -1):
        for u in (20, 38, 76, 96, 115):
            for v in (11.4, 20.4):
                x = x1 - u if face > 0 else x0 + u
                k.at(x, y + face * 0.65, z1 - v, 180 if face > 0 else 0, 0, 90)
                legs(k, 13, (6, 16), (8.6, 3.8), 1.2, 0.35, 0, 0.45, (1, 3))
                k.box(17.2, 7.6, 2.9 if v > 15 else 2.4, "chip", z=0.2, taper=0.2, top="dram")
        k.at(x1 - 57 if face > 0 else x0 + 57, y + face * 0.65, z1 - 14.6, 180 if face > 0 else 0, 0, 90)
        legs(k, 12, (12, 6), (3.6, 7), 1.0, 0.8, 0.6, 0.5, (0, 2))
        k.box(7.4, 13.4, 2.0, "chip", z=0.2, taper=0.2)
    return [ob, k.make("bits_dimm2", m["bits"])]


def cpu(m, uv, rects):
    x, y, w = lay.CPU
    k = bits.Kit(uv, rects)
    k.at(x, y, ZB + 2.6, 180)
    k.box(w, w, 2.8, "ceramic", taper=0.25, floor=True)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.at(x + sx * 15.4, y + sy * 18.6, ZB + 5.4)
            small(k, 1, 3.6, 1.7)
    k.at(x, y, ZB + 5.4, 180)
    k.box(1.6, 1.6, 0.05, "gold", x=-w / 2 + 2.4, y=-w / 2 + 2.4)
    r = 18.7
    prof = [
        (12, 0),
        (12, 1.0),
        (r, 1.0),
        (r, 2.6),
        (12.6, 2.6),
        (12.6, 3.8),
        (r, 3.8),
        (r, 5.4),
        (12.6, 5.4),
        (12.6, 6.6),
        (r, 6.6),
        (r, 8.5),
        (r - 0.4, 8.9),
    ]
    k.tube([(a, b) for a, b in prof], "cone", "z", 48)
    turned_top(k, r - 0.4, 8.92, "cpu")
    for i in range(18):  # outer rows of pins, seen once the chip is out
        for s in (-1, 1):
            for a in (17.6, 20.1):
                k.at(x, y, ZB + 2.6)
                k.box(0.46, 0.46, -3.4, "gold", x=(i - 8.5) * 2.3, y=s * a)
                k.box(0.46, 0.46, -3.4, "gold", y=(i - 8.5) * 2.0, x=s * a)
    return [k.make("bits_cpu", m["bits"])]


def nvram(m, uv, rects):
    x, y, w, h = lay.NVRAM
    k = bits.Kit(uv, rects)
    k.at(x, y, ZB + 4.4, 180)
    for i in range(14):
        for s in (-1, 1):
            k.box(0.5, 0.9, 5.2, "pin", x=(i - 6.5) * 2.54, y=s * 7.7, z=-3.4)
    k.box(w * 0.92, h * 0.96, 3.0, "black", z=0.2, floor=True)
    k.box(w * 0.98, h, 6.6, "black", z=3.2, taper=0.5)
    k.label("nvram", 27.4, 9.2, 0.6, 0.4, 9.86)
    return [k.make("bits_nvram", m["bits"])]


def boot(m, uv, rects):
    x, y, w, h = lay.BOOT
    k = bits.Kit(uv, rects)
    k.at(x, y, ZB + 1.8, 180)
    chip(k, "chip", ((0, 0, 11.6, 14.2), "plcc", 8, 3.4, None, 0))
    k.label("boot", 10.2, 9.4, 0, 0, 3.7)
    return [k.make("bits_boot", m["bits"])]


# --- drives -----------------------------------------------------------------


def hard_disk(m, uv, rects):
    x0, x1, y0, y1, z0, z1 = lay.HDD
    k = bits.Kit(uv, rects)
    cx, cy, w, d = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    k.at(cx, cy, z0)
    k.box(w - 4, d - 5, 7.6, "darkgreen", floor=True)
    k.box(w, d, 23, "hdd", z=6.4, floor=True)
    k.box(w, d, z1 - z0 - 29.4, "hdd", z=29.4, taper=0.8)
    zt = z1 - z0 + 0.03
    k.box(w * 0.53, d - 3, 0.35, "hdd", x=-w * 0.18, z=zt - 0.05, taper=0.3)  # raised lid of the platters
    zt += 0.35
    k.at(x0 + 57.2, y1 - 51.6, z0 + zt, 90).label("hdd_type", 75, 54.8)
    for u, v in ((5.8, 52.4), (141.6, 49.4)):
        k.at(x0 + u, y1 - v, z0 + zt, 90).label("hdd_seal", 67, 4.9)
    for u, v in ((96.6, 16.6), (131, 49.2)):
        k.at(x0 + u, y1 - v, z0 + zt, 90).label("hdd_dot", 10.8, 10.8)
    for u in (4.4, 141.6):
        for v in (6, 95.6):
            k.at(x0 + u, y1 - v, z0 + zt - 0.2).screw(1.9, 0, 0.8)
    for s in (-1, 1):
        for u in (30, 74, 118):
            k.at(x0 + u, cy + s * d / 2, z0 + 11).tube([(2.0, -0.05), (2.0, 0.05)], "plate", "y", 10)
    k.at(x0 - 1.4, cy, z0 + 3.4).box(5, 58, 7.4, "socket", floor=True)  # single connector at the end
    k.box(0.1, 50, 2.0, "gold", x=-2.52, z=2.8)
    return [k.make("bits_hdd", m["bits"])]


def bracket(m, uv, rects):
    """Clear polycarbonate cradle, its handle folded down along the sides (165139958288/02, /04)."""
    x0, x1, y0, y1, z0, _ = lay.HDD
    c = m["clear"]
    ya, yb, xa, xb, zf = y0 - 1.6, y1 + 1.6, x0 + 4, x1 + 5, z0 - 2.4
    cy = (ya + yb) / 2
    p = [geo.box("pane", (xb - xa, 17, 1.8), ((xa + xb) / 2, y, zf), c, 0.4, 1) for y in (ya + 8.5, yb - 8.5)]
    p += [geo.box("pane", (w, yb - ya - 34, 1.8), (x, cy, zf), c, 0.4, 1) for x, w in ((xa + 13, 26), (xb - 13, 26))]
    tongue = [
        (xb - 1, cy - 13),
        (xb + 4, cy - 7),
        (xb + 11, cy - 5),
        (xb + 11, cy + 5),
        (xb + 4, cy + 7),
        (xb - 1, cy + 13),
    ]
    p.append(geo.prism("pane", tongue, "z", zf, zf + 1.8, c, 0.4, 1))
    px = xa + 0.46 * (xb - xa)  # pivot of the handle
    for y, s in ((ya, -1), (yb, 1)):

        def slab(q, lo, hi, y=y, s=s):
            a, b = sorted((y + s * lo, y + s * hi))
            p.append(geo.prism("pane", q, "y", a, b, c, 0.35, 1))

        slab([(xa, zf), (xb, zf), (xb, zf + 30), (xa, zf + 30)], -0.9, 0.9)
        slab(geo.rrect(28, 11, 3, 3, xa + 18, zf + 20), 0.9, 2.3)
        for x in (xa + 17, xb - 17):  # round guides, each with its two arcs
            p.append(geo.cylinder("pane", 5.0, y, y + s * 4.0, "y", c, (x, zf + 14), 16, 0.5))
        p.append(geo.cylinder("pane", 7.0, y, y + s * 4.6, "y", c, (px, zf + 9), 20, 0.6))
        slab(
            [
                (px, zf + 6),
                (xb + 5, zf + 6),
                (xb + 5, zf + 20),
                (px + 9, zf + 20),
                (px + 6, zf + 27),
                (px - 4, zf + 27),
                (px - 6, zf + 12),
            ],
            1.2,
            2.6,
        )
        slab([(px + 8, zf + 18.6), (xb + 5, zf + 18.6), (xb + 5, zf + 20), (px + 8, zf + 20)], 1.2, 5.0)
        slab([(px + 4, zf + 6), (xb + 5, zf + 6), (xb + 5, zf + 7.4), (px + 4, zf + 7.4)], 1.2, 5.0)
        for i in range(4):  # crossed ribs
            u, v = px + 13 + i * 15, px + 25 + i * 15
            for z2, z3 in ((8, 18), (18, 8)):
                slab([(u, zf + z2), (u + 1.6, zf + z2), (v + 1.6, zf + z3), (v, zf + z3)], 2.6, 3.6)
    w = yb - ya + 10
    p.append(geo.box("pane", (1.6, w, 14), (xb + 5.6, cy, zf + 6), c, 0.4, 1))
    for z in (6, 18.6):
        p.append(geo.box("pane", (5, w, 1.4), (xb + 8.4, cy, zf + z), c, 0.4, 1))
    p.append(geo.box("pane", (1.6, 7, 22), (xb + 11, cy, zf - 0.2), c, 0.4, 1))
    k = bits.Kit(uv, rects)
    k.at(xb + 6.5, cy - 30, zf + 13).quad([(0, -22, -6), (0, 22, -6), (0, 22, 5.6), (0, -22, 5.6)], "br_label")
    return [*p, k.make("bits_bracket", m["bits"])]


def cd_drive(m, uv, rects, bezel):
    x0, x1, y0, y1, z0, z1 = lay.CDROM
    k = bits.Kit(uv, rects)
    k.at((x0 + x1) / 2, (y0 + y1) / 2, z0)
    k.box(x1 - x0, y1 - y0, z1 - z0 - 1, "cdgrey", floor=True)
    k.box(x1 - x0, y1 - y0, 1, "cdgrey", z=z1 - z0 - 1, taper=0.7)

    def at(u, v, z=0.04, rz=0):  # millimetres from the rear left corner of the top
        return k.at(x0 + u, y1 - v, z1 + z, rz)

    at(44.6, 45.6, rz=-90).label("cd_type", 54, 85.6)
    at(73.8, 101.4, rz=-90).label("cd_laser", 54.6, 26.6)
    at(30.4, 101.4, rz=-90).label("cd_serial", 55.6, 58.6)
    at(129.4, 33.4).label("cd_bars", 79.4, 27)
    at(96.4, 74.4).label("cd_ce", 10.8, 15.6)
    for v in (57.4, 89.8):  # two pressed ribs
        at(136.6, v)
        k.box(31.6, 7.8, 1.3, "cdgrey", taper=0.7)
    for u, v in ((38.4, 11.4), (37.8, 134.8)):
        at(u, v).tube([(2.6, 0), (2.3, 0.4), (1.2, 0.4, "black")], "cdgrey", "z", 12)
    for i in range(9):
        at(186.4, 4 + i * 14.6).box(1.3, 2.4, 0.05, "zincdark")
    at(192.6, 73.6).box(9.6, 31, 0.06, "sticker")
    k.at(x0, (y0 + y1) / 2, z0)  # connectors at the inner end
    k.box(5, 70, 9, "socket", x=-2.0, y=30, z=6, floor=True)
    k.box(7, 23, 9.4, "latch", x=-2.6, y=-50, z=6, floor=True)
    k.box(4, 14, 8, "socket", x=-1.6, y=-22, z=6, floor=True)
    for s in (y0, y1):
        for u in (60, 140):
            k.at(x0 + u, s, z0 + 10).tube([(2.2, -0.06), (2.2, 0.06)], "black", "y", 10)
    for x in lay.ROLLERS:  # blue rubber rollers that hang in the wall's notches
        k.at(x, y1, 51).tube(
            [(2.6, 0), (2.6, 2.0), (4.6, 2.2), (4.6, 6.4), (3.6, 6.8), (1.2, 6.8, "tin")], "rubberblue", "y", 16
        )
    return [*bezel, k.make("bits_cd", m["bits"])]


def floppy(m, uv, rects, bezel):
    x0, x1, y0, y1, z0, z1 = lay.FLOPPY
    k = bits.Kit(uv, rects)
    k.at((x0 + x1) / 2, (y0 + y1) / 2, z0)
    k.box(x1 - x0, y1 - y0, 3, "zincdark", floor=True)
    k.box(x1 - x0 - 2, y1 - y0 - 2, z1 - z0 - 3.4, "zinc", z=3)
    top = z1 - z0 - 0.36
    k.at((x0 + x1) / 2 - 43, (y0 + y1) / 2 - 27, z0 + top).label("fd_label", 26, 27)
    k.at((x0 + x1) / 2 + 33, (y0 + y1) / 2 + 4, z0 + top, 90).label("cd_bars", 80, 25)
    for u in (-64, 64):
        for v in (-43, 43):
            k.at((x0 + x1) / 2 + u, (y0 + y1) / 2 + v, z0 + top).tube(
                [(4.2, 0), (3.6, 0.5), (1.6, 0.5, "black")], "zinc", "z", 14
            )
    # grey ribbon folded towards the drive cable (FLsMmtQOBzs 04m50s)
    for q in ([(x0 - 1, y0 + 48), (x0 - 1, y0 + 82), (x0 - 10, y0 + 82), (x0 - 44, y0 + 48)],
              [(x0 - 44, y0 + 48.2), (x0 - 10, y0 + 82), (x0 - 10, y1 + 14), (x0 - 44, y1 + 14)]):  # fmt: skip
        lift = 14.6 if q[2][1] < y1 else 15.4
        n = k.at(0, 0, z0)._add([(x, y, lift) for x, y in q])
        k.poly([n, n + 1, n + 2, n + 3], "ribbon")
        k.poly([n + 3, n + 2, n + 1, n], "ribbon")
    for i in range(6):
        k.at(x0 - 44 + 3 + i * 5.6, (y0 + 72 + y1 + 14) / 2, z0 + 15.45).box(
            0.5, y1 + 14 - y0 - 80 - 2, 0.03, "wred" if i == 0 else "zincdark"
        )
    k.at(x0, (y0 + y1) / 2, z0)
    k.box(5, 46, 7, "socket", x=-1.8, y=14, z=5, floor=True)
    k.box(5, 12, 7, "latch", x=-1.8, y=-28, z=5, floor=True)
    for s in (y0 - 9, y1 + 9):  # side rails that widen it to the bay
        k.at(x1 - 62, s, z0 + 1).box(112, 16, 1.4, "zinc", floor=True)
    return [*bezel, k.make("bits_floppy", m["bits"])]


# --- power supply -----------------------------------------------------------


def psu(m, uv, rects, rear):
    x0, x1, y0, y1, z0, z1 = lay.PSU
    body = geo.box("box", (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), m["psu"], 0.9, 2)
    geo.cut(body, [geo.box("c", (45, 48, 47), (157, B - 6, 11), None, 0)], m["black"])
    k = bits.Kit(uv, rects)

    def at(u, v, z=0.05, rz=0):
        return k.at(x0 + u, y1 - v, z1 + z, rz)

    at(32.4, 56.8, rz=-90).label("psu_rating", 83.4, 37.2)
    at(26.2, 150, rz=-90).label("psu_caution", 100, 23.4)
    at(48.4, 173, 0.09, -90).label("psu_bars", 49.8, 20.8)
    for v in (45.5, 115):  # pressed rings around the fixings of the fans inside
        at(63.4, v).tube([(11.2, 0), (10.4, 0.5), (9.4, 1.5), (8.8, 1.6), (8.0, 0.9), (0.5, 0.9)], "psu", "z", 32)
    for u, v in ((26.6, 7.8), (43, 208.6)):
        at(u, v).tube([(3.6, 0), (3.6, 0.3)], "zincdark", "z", 16)
        k.screw(2.6, 0.3, 1.0)
    # punched air holes in the side towards the main board (167728737862/02)
    for y in (24, 104):
        k.at(x0 - 0.05, y, 33)
        k.quad([(0, 22.4, -19.2), (0, -22.4, -19.2), (0, -22.4, 19.2), (0, 22.4, 19.2)], "fan")
    k.at(x1 - 24, y0, 16).box(12, 3, 7, "latch", floor=True)
    k.at(x0 + 2, y0 + 7, 40).tube([(6.4, -5.0), (6.4, -1.4), (7.4, -1.4), (7.4, -0.6)], "black", "x", 16)
    return [body, *rear, k.make("bits_psu", m["bits"])]


# --- case -------------------------------------------------------------------


def wall(m, y, pieces):
    """Sheet across the case; each piece is an outline in x and z."""
    out = []
    for q in pieces:
        out.append(geo.prism("wall", q, "y", y - 0.5, y + 0.5, m["zinc"], 0.3, 1))
    return out


def tab(x0, x1, z1, hooks=()):
    """Upright plate with open hooks cut in from its right edge or top."""
    q = [(x0, 5), (x1, 5)]
    for z in hooks:
        q += [
            (x1, z),
            (x1 - 13, z),
            (x1 - 15.6, z + 2.4),
            (x1 - 15.6, z + 6),
            (x1 - 13, z + 8.4),
            (x1 - 6, z + 8.4),
            (x1 - 4.4, z + 6.4),
            (x1, z + 6.4),
        ]
    return [*q, (x1, z1 - 3), (x1 - 3, z1), (x0 + 3, z1), (x0, z1 - 3)]


def notched(x0, x1, z0, z1, at):
    """Sheet with J-shaped notches open to its top edge."""
    q = [(x0, z0), (x1, z0), (x1, z1)]
    for x in sorted(at, reverse=True):
        q += [
            (x + 5, z1),
            (x + 5, z1 - 5),
            (x + 11, z1 - 6.4),
            (x + 11, z1 - 12),
            (x + 7, z1 - 14.6),
            (x - 2, z1 - 14.6),
            (x - 5, z1 - 11.6),
            (x - 5, z1),
        ]
    return [*q, (x0, z1)]


def plated(obs, m, size=150.0):
    """Lay the galvanised tile over sheet metal in true size."""
    for ob in obs:
        if not ob.data.materials or m["zinc"].name not in [x.name for x in ob.data.materials if x]:
            continue
        la = pl.layer(ob.data, "art").data
        for f in ob.data.polygons:
            n = [abs(v) for v in f.normal]
            i, j = ((1, 2), (0, 2), (0, 1))[n.index(max(n))]
            for li in f.loop_indices:
                c = ob.matrix_world @ ob.data.vertices[ob.data.loops[li].vertex_index].co
                la[li].uv = (c[i] / size, c[j] / size)
    return obs


def chassis(m, arts, uv, rects, br, case):
    z = m["zinc"]
    x1 = lay.SIDE + 0.4
    floor = geo.box("floor", (2 * x1, 391, 1.1), (0, 5.6, 4.05), z, 0)
    geo.cut(floor, [geo.prism("c", geo.rrect(74, 44, 6, 4, -89, -112), "z", 0, 9, None)])
    geo.cut(floor, [geo.prism("c", geo.rrect(26, 8, 3.8, 5, -46, 8), "z", 0, 9, None)])
    p = [floor, geo.box("floor", (78, 48, 0.6), (-89, -112, 3.1), z, 0)]
    ring = [
        geo.xy(geo.rrect(28 + a, 10 + a, 4.8 + a / 2, 5, -46, 8), h)
        for a, h in ((2, 5.0), (0, 6.8), (-2, 6.8), (-2.4, 4.4))
    ]
    p.append(geo.loft("lip", ring, z, False, False))
    # side walls: the outer print belongs to the closed model, this is the inner face and its rolled edge
    for s, y0, y1 in ((1, F + 168, B - 6), (-1, F + 20, B - 6)):
        n = round((y1 - y0) / 118)
        w = (y1 - y0) / n
        for i in range(n):
            c = (s * (lay.SIDE - 1.0), y0 + (i + 0.5) * w, 31)
            p.append(geo.decal("screen_plate", w, 56, c, (0, -s, 0), (0, 0, 1), m["print"], arts["perf"][0]))
        p.append(geo.box("edge", (7.6, y1 - y0, 1.0), (s * (lay.SIDE + 2.2), (y0 + y1) / 2, 59.6), z, 0.3, 1))
        p.append(geo.box("edge", (1.6, y1 - y0, 3.6), (s * (lay.SIDE - 0.6), (y0 + y1) / 2, 56.6), z, 0.3, 1))
    # front sheet with its band of round holes and rolled top
    fy = lay.FRONT_Y
    p.append(geo.box("front", (2 * x1 - 1, 1, 56), (0, fy, 5), z, 0))
    p.append(geo.box("front", (2 * x1 - 1, 3.4, 1.1), (0, fy + 1.2, 60.4), z, 0.4, 1))
    p.append(geo.box("front", (196, 1.1, 3.4), (-100, fy + 2.6, 57.4), z, 0.3, 1))
    u0, v0, u1, v1 = arts["perf"][0]
    band = (u0, v0, u1, v0 + (v1 - v0) * 0.43)
    for x in (-13, 80):
        for q, e in ((fy - 0.56, 1), (fy + 0.56, -1)):
            p.append(geo.decal("band", 93, 23, (x, q, 38), (e, 0, 0), (0, 0, 1), m["print"], band))
    p += wall(m, fy + 1.9, [notched(26, 196, 5, 30, (62, 142))])  # inner sheet for the drives' front rollers
    # wall between the drives and the main board, and its twin behind the front sheet
    y = lay.WALL_Y
    p += wall(m, y, [
        [(-198, 5), (-150, 5), (-150, 26), (-142, 34), (-142, 44), (-150, 52), (-150, 60), (-198, 60)],
        tab(-138, -118, 60), tab(-96, -44, 50, (26,)),
    ])  # fmt: skip
    p += [
        geo.box("wall", (82, 13, 1.0), (-157, y - 6, 60), z, 0.4, 1),
        geo.box("wall", (34, 1.0, 6), (-181, y - 12, 55), z, 0.3, 1),
    ]
    # the drives' side is one sheet in two steps, with notches for their rubber rollers (04m20s, 04m50s)
    p += wall(m, y - 1.6, [notched(2, 198, 5, 36, (38, 126))]) + wall(
        m, y + 1.0, [notched(2, 172, 36, 61, lay.ROLLERS), notched(172, 198, 36, 46, ())]
    )
    for x0, x2 in ((2, 33), (50, 121), (138, 198)):
        p.append(geo.box("wall", (x2 - x0, 3.4, 1.0), ((x0 + x2) / 2, y - 0.4, 35.4), z, 0.3, 1))
    # bay of the power supply: raised sheet with slanted air slots, upright along the main board
    p.append(geo.box("bay", (104.6, 212, 0.9), (145.6, 88, 5.0), z, 0.3, 1))
    p.append(geo.box("bay", (0.9, 212, 15), (91.9, 88, 5.0), z, 0.2, 1))
    for i in range(13):
        q = [(-6, -1.7), (6, 1.3), (6, 4.3), (-6, 1.3)]
        p.append(
            geo.prism(
                "slot", pt.rounded([(184 + a, -4 + i * 15.4 + b) for a, b in q], 1.2, 2), "z", 5.88, 5.96, m["black"], 0
            )
        )
    fy2 = fy + 12
    p += wall(m, fy2, [tab(-198, -150, 52), tab(-134, -88, 46, (24,)), tab(-70, -26, 36)])
    p.append(geo.box("wall", (84, 12, 1.0), (-156, fy2 - 5, 52), z, 0.4, 1))
    # wire guides on the floor of the drive bay
    for q in (-150, -72):
        p.append(geo.box("guide", (30, 6.4, 1.4), (-12, q, 19), z, 0.6, 1))
        p.append(geo.box("guide", (1.4, 6.4, 14), (-26.4, q, 5), z, 0.3, 1))
    for q in (-120, 60, 160):  # screws that hold the plastic sides
        p.append(geo.cylinder("stud", 3.0, -lay.SIDE + 0.6, -lay.SIDE + 3.2, "x", z, (q, 34), 14, 0.8))
    k = bits.Kit(uv, rects)
    for x, s in ((90.6, 1), (-189.8, -1)):  # plastic rails along both edges of the main board
        for y0, y1, h in ((-22, 40, 14), (42, 104, 18), (106, 196, 15)):
            k.at(x, (y0 + y1) / 2, 5).box(2.2, y1 - y0, h, "latch", taper=0.2)
        for yy in (-10, 24, 88):
            k.at(x + s * 2.0, yy, 16).box(5, 5, 6, "latch", taper=0.5, floor=True)
    # speaker behind the left corner block
    k.at(-170, fy - 0.6, 32)
    k.tube(
        [
            (29, 0),
            (29, -2.4),
            (27.4, -2.8),
            (26.8, -2.4, "cone"),
            (25, -3.2, "cone"),
            (20, -1.4, "cone"),
            (9, -0.4, "cone"),
            (7.6, -1.8, "cone"),
            (0.5, -3.0, "cone"),
        ],
        "rim",
        "y",
        36,
    )
    k.box(9, 1.2, 9, "rim", x=20, y=-1.2, z=17)
    k.at(-149, fy - 2.6, 53.5, 0, 0, 90).screw(3.0, 0, 1.6)
    # drive backplane against the left wall
    bx = -193.6
    k.at(bx + 3.2, -112.4, 17).box(7, 62, 8.6, "socket", floor=True)
    k.box(0.1, 52, 2.4, "gold", x=3.56, z=3.2)
    k.at(bx + 2.6, -112.4, 40).box(5, 70, 8, "socket", floor=True)
    k.at(bx + 3, -64, 24).box(6, 12, 22, "latch", floor=True)
    k.at(bx + 3, -162, 20).box(6, 10, 14, "tin", floor=True)
    pcb = geo.prism("bits_plane", [(-170, 8), (-54, 8), (-54, 54), (-170, 54)], "x", bx - 1.6, bx, m["boards"])
    la = pl.layer(pcb.data, "art").data
    u0, v0, u1, v1 = br["backplane"]  # stored on its side: along the board is up in the picture
    for f in pcb.data.polygons:
        for li in f.loop_indices:
            c = pcb.data.vertices[pcb.data.loops[li].vertex_index].co
            s, t = (c.y + 170) / 116, (c.z - 8) / 46
            la[li].uv = (u0 + (u1 - u0) * (1 - t), v0 + (v1 - v0) * s) if f.normal.x > 0.5 else br["under"]
    # speaker lead clipped along the left wall
    path = [
        (-150, fy + 3, 40),
        (-176, fy + 6, 26),
        (-195, -168, 14),
        (-196, -60, 12),
        (-196, 0, 24),
        (-195.6, 50, 26),
        (-195, 78, 26),
    ]
    for i, c in enumerate(("wred", "wblack", "white")):
        k.at(0, 0, i * 1.3)
        cable(k, path, 0.65, c, 5, 5)
    k.at(-195.8, 20, 25.6).tube([(2.6, -12), (2.6, 12)], "orange", "y", 10)
    return [*plated(p, m), *sun.front_strip(m, F), *case, pcb, k.make("bits_chassis", m["bits"])]


def rear_panel(m, parts):
    s, y = m["steel"], B - 3.4
    p = [*parts, geo.box("flange", (292, 11, 1.1), (-56, B - 8.6, 61.6), s, 0.4, 1)]
    for i in range(6):
        p.append(geo.box("clip", (11, 3.4, 1.3), (-186 + i * 52, B - 11.6, 62.4), s, 0.5, 1))
    for x in lay.SLOT_X:  # spring straps that hold the cards' brackets
        for q in (-36.6, 36.6):
            p.append(geo.box("strap", (9, 16, 0.9), (x + q, y - 9, 53.6), s, 0.3, 1))
            p.append(geo.box("strap", (9, 0.9, 9), (x + q, y - 16.6, 45), s, 0.3, 1))
            p.append(geo.box("strap", (9, 0.9, 8), (x + q, y - 1.6, 53.6), s, 0.3, 1))
    return p


def blank(m, parts):
    y = B - 3.4
    x = lay.SLOT_X[0]
    return [*parts, geo.box("filler", (80, 4, 5), (x, y - 3.4, 47.6), m["steel"], 1.2, 2)]


def cover(m, uv, rects, br, parts):
    """The lid with its plated lining, rivets, spring fingers and foam block."""
    x, y, z = 207.0, 203.0, 75.5
    ob = geo.prism("bits_liner", [(-x, -y), (x, -y), (x, y - 3), (-x, y - 3)], "z", z, z + 0.2, m["boards"])
    la = pl.layer(ob.data, "art").data
    u0, v0, u1, v1 = br["liner"]
    for f in ob.data.polygons:
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            la[li].uv = (u0 + (u1 - u0) * (x - c.x) / (2 * x), v0 + (v1 - v0) * (c.y + y) / (2 * y - 3))
    k = bits.Kit(uv, rects)
    k.at(56, 62, z, 0, 180).box(46, 36, 11, "foam", taper=0.5)
    for i in range(12):  # chrome fingers that ground the lid along the drive side
        k.at(200.4, -176 + i * 12.4, z, 0, 180).box(9, 10.4, 2.6, "tin", taper=1.2)
    for i in range(10):
        k.at(-167 + i * 36.6, 25, z, 0, 180).box(13, 12, 1.0, "zinc", taper=0.6)
    return [*parts, ob, k.make("bits_liner2", m["bits"])]


def drive_cable(m, uv, rects):
    """Shielded drive cable: main board, along the wall, one end at the disk backplane, one at the CD-ROM."""
    k = bits.Kit(uv, rects)
    x, y, w, h = lay.FRONT_PLUG
    k.at(x, y, ZB + 2.4).box(w - 3, h - 2.6, 11, "socket", floor=True)
    for i in range(15):
        c = ("wred", "white", "wyellow", "wblue", "wgreen", "wblack")[i % 6]
        k.at()
        cable(
            k,
            [
                (x + (i - 7) * 2.4, y - 0.6, ZB + 13),
                (x + (i - 7) * 2.2, y - 5, ZB + 19),
                (36 + (i - 7) * 0.5, -29.6 + i % 3, 27 + i % 4),
            ],
            0.55,
            c,
            5,
            4,
        )
    for end, lift in (([(-86, -29.6, 24), (-106, -31, 23), (-107, -44, 21), (-116, -52, 18), (-134, -52.3, 17), (-168, -52.3, 24), (-184, -57, 33)], 0),
                      ([(0, -29.8, 27), (-12, -32, 28), (-16.4, -42, 26), (-17.4, -70, 24), (-17.4, -130, 24), (-17, -154, 25), (-14, -163, 32), (-10, -156, 42), (-9, -140, 46)], 0),
                      ([(8, -30, 27), (-4, -32, 28), (-10, -42, 26), (-10.6, -70, 24), (-10.6, -130, 24), (-10.8, -146, 26), (-10, -152, 34), (-8, -144, 40), (-7, -132, 44)], 5)):  # fmt: skip
        k.at(0, 0, 0)
        cable(
            k,
            [(40, -29.4, 26 + lift), (20, -29.6, 25 + lift), *end],
            2.7 if len(end) == 7 and not lift else 3.1,
            "jacket",
            10,
            5,
        )
    k.at(-14, -56, 24.4).box(14.6, 9, 7.4, "orange", floor=True, z=-3.9)
    k.at(-186.6, -66, 26).box(9, 14, 20, "latch", floor=True)
    k.at(-3.4, -82.4, 32).box(5, 66, 8.6, "socket", floor=True)
    for i in range(24):  # the fan of wires behind the CD-ROM's plug
        c = ("wred", "white", "wyellow", "wblue", "wgreen", "wblack", "orange")[i % 7]
        k.at()
        cable(k, [(-8, -139 + i % 5, 45), (-11, -124 + i * 1.6, 46 + i % 3), (-5.4, -112 + i * 2.55, 37)], 0.5, c, 4, 4)
    k.at(-9.4, -82, 48, -90).label("tag", 40, 22)
    k.at(-52, -29.6, 24.6).tube([(4.0, -8), (4.0, 8)], "orange", "x", 12)
    return [k.make("bits_cable", m["bits"])]


def power_plug(m, uv, rects):
    x, y, w, h = lay.POWER_PLUG
    k = bits.Kit(uv, rects)
    k.at(x, y, ZB + 3).box(w - 2, h - 2, 15, "latch", floor=True)
    k.box(5, 1.6, 9, "latch", y=h / 2 - 0.6, z=1)
    for i in range(16):
        k.box(3.1, 3.1, 0.05, "socket", x=(i % 8 - 3.5) * 4.2, y=(i // 8 - 0.5) * 4.2, z=15)
    return [k.make("bits_plug", m["bits"])]


def small_plug(m, uv, rects, at, name):
    k = bits.Kit(uv, rects)
    k.at(*at, ZB + 2, 90).box(12, 3.4, 6.4, "white", floor=True)
    return [k.make(name, m["bits"])]


# --- the kit ----------------------------------------------------------------


def open_art(a):
    import ss5_inside_art

    return ss5_inside_art.artwork(a)


def open_kit(a, arts):
    m = materials(a)
    uv, rects, br = arts["in_uv"], arts["in"], arts["boards"]
    r = sp.rear(m, arts, B)
    cdb, fdb = sp.drives(m, arts, F)
    case = [*r["case"], *sun.corners(m, F, True), *sp.sides(m, arts, F, B), *sun.feet(m)]
    lid = sp.lid(m, F, B, arts, True)
    for g in (*r.values(), cdb, fdb, case, lid):
        swatch(g, arts["swatch"], m["print"])
    ch = chassis(m, arts, uv, rects, br, case)
    P, up, UP = op.Part, op.move, lambda s, z, span=(0, 1): op.move(s, (0, 0, z), span)
    gx = [*card(m, uv, rects, br, lay.GX, "gx", 2, turbogx), *r["gx"]]
    dma = [*card(m, uv, rects, br, lay.DMA, "dma", 1, scsi), *r["dma"]]
    parts = [
        P("base", "Chassis", ch, ao=(1536, 768), note="Folded zinc-plated steel. The ribbed plastic sides hide the air holes."),
        P("screws_rear", "Captive screws", r["screws"], [up(1, (0, 34, 0)), up(6, (0, 96, 0))], note="They stay in their collars when loosened."),
        P("panel_lid", "Cover", cover(m, uv, rects, br, lid), [op.hinge(2, (0, F, 14), (1, 0, 0), 14, (0, 0.35)), UP(2, 330, (0.2, 1))],
          ao=(1024, 1024), note="One steel sheet; the lining earths it against radio noise."),
        P("drive_bracket", "Drive bracket", bracket(m, uv, rects), [UP(3, 175, (0, 0.65)), up(3, (-90, 0, 0), (0.6, 1))], note="Clear plastic. The handle unplugs the drive without a tool."),
        P("hdd", "Hard disk", hard_disk(m, uv, rects), [UP(3, 62, (0.6, 1))], "drive_bracket", note="Seagate ST31200WC, 1 GB, one plug for power and data."),
        P("cdrom", "CD-ROM drive", cd_drive(m, uv, rects, cdb), [UP(3, 205, (0, 0.6)), up(3, (120, 0, 0), (0.5, 1))], ao=(1024, 512), note="Toshiba XM-4101B on SCSI."),
        P("floppy", "Floppy drive", floppy(m, uv, rects, fdb), [UP(3, 112, (0.3, 0.8)), up(3, (120, 0, 0), (0.7, 1))], note="3.5-inch, 1.44 MB."),
        P("cable_drives", "Drive cable", drive_cable(m, uv, rects), [UP(4, 96)], note="Carries SCSI from the main board to the disks and the CD-ROM."),
        P("cable_power", "Power plug", power_plug(m, uv, rects), [UP(4, 62)]),
        P("cable_speaker", "Speaker plug", small_plug(m, uv, rects, lay.WHITE4[0], "bits_plug2"), [UP(7, 30, (0.75, 1)), UP(8, 52)]),
        P("psu", "Power supply", psu(m, uv, rects, r["psu"]), [up(5, (0, -11, 0), (0, 0.3)), UP(5, 120, (0.3, 1))], ao=(1024, 512), note="150 W, PEX668-31. The outlet feeds the monitor."),
        P("panel_rear", "Rear panel", rear_panel(m, r["panel"]), [up(6, (0, 96, 0))], ao=(1024, 512), note="Off first, so that the ports can come out with the board."),
        P("panel_slot", "Empty slot cover", blank(m, r["blank"]), [], "panel_rear", note="SBus slot 1 is free."),
        P("mainboard", "Main board", [*mainboard(m, uv, rects, br), *r["board"]], [UP(8, 52)], ao=(1536, 768),
          note="Processor, memory, SCSI, Ethernet, sound and three SBus slots."),
        P("card_video", "TurboGX graphics card", gx, [UP(7, 118)], "mainboard", ao=(512, 512), note="8-bit colour frame buffer with its own drawing chip."),
        P("card_scsi", "Wide SCSI card", dma, [UP(7, 82)], "mainboard", ao=(512, 512), note="For external disks."),
        P("ram_1", "Memory module 1", memory(m, uv, rects, br, lay.DIMM_Y[6]), [UP(7, 74, (0, 0.9))], "mainboard", note="168-pin module."),
        P("ram_2", "Memory module 2", memory(m, uv, rects, br, lay.DIMM_Y[7]), [UP(7, 54, (0.15, 1))], "mainboard", note="Eight sockets take up to 256 MB."),
        P("ic_cpu", "microSPARC-II", cpu(m, uv, rects), [UP(9, 46)], "mainboard", note="32-bit SPARC processor at 110 MHz."),
        P("ic_nvram", "Clock and settings", nvram(m, uv, rects), [UP(9, 38, (0.1, 1))], "mainboard", note="Battery-backed memory with the clock and the host's address."),
        P("ic_boot", "Boot PROM", boot(m, uv, rects), [UP(9, 30, (0.2, 1))], "mainboard", note="OpenBoot firmware."),
    ]  # fmt: skip
    x, y, _, _ = lay.POWER_PLUG
    sx, sy = lay.WHITE4[0]
    hot = ["#be2420"] * 6 + ["#1b1b1d"] * 6 + ["#d2bc28", "#28784a", "#2c3e82", "#e6e4dc"]
    cables = [
        {"wires": hot, "r": 0.95, "a": op.end("psu", (lay.PSU[0] - 3, lay.PSU[2] + 7, 40), (-1, 0, 0.15), (0, 0.55, 0.3)),
         "b": op.end("cable_power", (x, y, ZB + 17.6), (0, 0, 1), (2.0, 0.2, 0))},
        {"wires": ["#be2420", "#1b1b1d", "#e0ded6"], "r": 0.6, "a": op.end("base", (-195, 78, 27), (0, 1, 0), (0, 0, 1.3)),
         "b": op.end("cable_speaker", (sx, sy, ZB + 8.2), (0, 0, 1), (0, 2.5, 0))},
    ]  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["system", "cables", "monitor", "keyboard", "mouse", "screen"], "cables": cables, "at": (-60, 130, 0)}
