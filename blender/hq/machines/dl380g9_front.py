"""Front of the DL380 Gen9 8SFF as one real unit has it (video N3AKT2ugl4A, case/taka-suoraan-c): universal media
bay with DVD drive, two USB 2.0 and VGA; a perforated blank in bay 2; six 146 GB carriers and two blanks in bay 3; the
control panel; both ears. x and z were read from that photo squared up over a millimetre grid (SCALED)."""

import geo
import ports
from machines.dl380g9_kit import F, X, block, disc, ink, paint, pic, pill, rect, sheet, turned

try:
    import bmesh
except ImportError:  # the repo's Python gate parses this without Blender
    bmesh = None

D1, D2 = -76.6, 59.0  # the two dividers
DRIVE1, PITCH = 69.8, 16.42
FACE = F + 0.8  # black faces lie a little behind the lips


def slots(xs, zs, w, h, r=0.75):
    return [rect(x, x + w, z, z + h, r) for x in xs for z in zs]


def quads(m, arts, name, h, x, z, y=FACE - 0.12):
    return ink(m, arts, name, h, (x, y, z), X)


def turned_to_front(obs):
    """Connectors are built to look at +Y; swing them round the vertical axis through the origin."""
    return [geo.move(o, rot=(0, 0, 180)) for o in obs]


def front(m, arts, by):
    p, k, fill = by["case"], m["black"], by["fill"]
    for x in (D1, D2):
        p.append(block("divider", x - 0.55, x + 0.55, F + 0.1, F + 105, 2.6, 84.5, m["steel"]))
    media(m, arts, by["media"])
    blank(m, arts, by["blank"])
    fill.append(block("fill_front", -214, D2 - 1, F + 34, F + 35, 3, 84, m["dark"]))
    for a, b, z in ((-215.3, -78, 44), (-75, 58, 84)):
        by["media"].append(block("mback", a, b, F + 11, F + 12, 3.2, z, m["dark"]))
    by["media"].append(block("mback", -215.3, -78, F + 11, F + 12, 44, 65, m["dark"]))
    # steep looks: the media bay's outer wall, and the slits between the ears and the front mouldings
    side = [(-215.2, FACE + 1.6, 3), (-215.2, F + 12, 3), (-215.2, F + 12, 84), (-215.2, FACE + 1.6, 84)]
    by["media"].append(geo.face("mside", side, (1, 0, 0), m["dark"]))
    for s in (-1, 1):
        slit = [(s * u, F + 0.95, z) for u, z in ((215.0, 2.7), (219.0, 2.7), (219.0, 84.4), (215.0, 84.4))]
        fill.append(geo.face("slit", slit, (0, -1, 0), m["dark"]))
    drives(m, arts, by)
    control(m, arts, by)
    for s in (-1, 1):
        by["ears"] += ear(m, arts, s)
    p.append(block("jamb", 192.0, 193.0, F + 0.6, F + 100, 3, 84.4, m["galv"]))
    p.append(block("jamb", 195.0, 196.0, F + 2.4, F + 100, 3, 84.4, m["galv"]))
    p.append(block("sill", 60, 192.6, F + 0.8, F + 100, 2.8, 5.0, m["steel"], 0.4))
    fill.append(block("fill_cage", 60, 215, F + 24, F + 25, 3, 84, k))


def usb_a(m, arts, x, z, y, blue=False):
    """USB A socket towards +Y at the origin's x, z: steel shell, floor, tongue with four contacts."""
    o, i = rect(x - 6.9, x + 6.9, z - 2.9, z + 2.9, 0.4), rect(x - 6.25, x + 6.25, z - 2.3, z + 2.3, 0.3)
    p = [ports.turned("ushell", [(o, y - 0.5), (o, y + 0.7), (i, y + 0.7), (i, y - 9)], m["steel"])]
    p.append(paint(ports.plate("ufloor", i, 0, 0, y - 8.9, m["dark"]), m, arts, "shadow"))
    p.append(
        paint(
            block("tongue", x - 5.6, x + 5.6, y - 9, y - 0.6, z + 0.1, z + 1.75, None, 0.2),
            m,
            arts,
            "usb3" if blue else "tongue",
        )
    )
    for q in (-3.6, -1.2, 1.2, 3.6):
        p.append(
            paint(block("pin", x + q - 0.5, x + q + 0.5, y - 8, y - 1.2, z - 0.15, z + 0.1, None), m, arts, "gold")
        )
    return p


def media(m, arts, p):
    k = m["black"]
    x0, x1 = -215.4, D1 - 0.9
    holes = [rect(-213.0, -80.6, 65.8, 77.8)]
    holes += [disc(x, z, 2.0, 12) for x in (-209.6, -168.4, -124.2, -83.4) for z in (59.8, 50.5)]
    holes += [rect(x - 7.1, x + 7.1, 52.3, 58.6, 0.4) for x in (-186.8, -100.6)]
    holes += [geo.rrect(20.4, 11.0, 3.0, 2, -146.6, 55.2), disc(-160.0, 55.0, 1.5, 10), disc(-133.9, 55.0, 1.5, 10)]
    holes.append(rect(-191.8, -101.9, 9.4, 43.4, 0.6))
    side = [8.8 + 3.61 * i for i in range(9)]
    holes += slots((-212.6, -205.9, -199.1), side, 5.2, 2.65) + slots((-98.9, -92.2, -85.5), side, 5.2, 2.65)
    p.append(sheet("mbay", rect(x0, x1, 3.0, 84.3, 0.8), holes, FACE, FACE + 1.6, k, short=1.25))
    p.append(sheet("modul", rect(-191.2, -102.5, 9.9, 42.9, 0.6), slots([-186.7 + 6.83 * i for i in range(12)], [12.5 + 3.63 * i for i in range(8)], 5.4, 2.65),
                   FACE + 0.1, FACE + 1.8, k, short=1.25))  # fmt: skip
    # DVD drive's own bezel, a hair behind the plate
    y = FACE + 0.5
    p.append(
        sheet(
            "dvd",
            rect(-212.7, -80.9, 66.1, 77.5),
            [rect(-132.2, -122.3, 68.9, 73.6, 0.5), rect(-142.8, -138.8, 69.6, 72.3), disc(-111.6, 70.2, 0.7, 8)],
            y,
            y + 9,
            k,
        )
    )
    p.append(block("eject", -131.8, -122.7, y - 0.5, y + 4, 69.3, 73.2, k, 0.4))
    p.append(paint(block("lamp", -142.8, -138.8, y + 0.2, y + 3, 69.6, 72.3, None), m, arts, "off"))
    p.append(block("pinhole", -112.5, -110.7, y + 4, y + 5, 69.3, 71.1, m["dark"]))
    p.append(ink(m, arts, "optical", 8.2, (-187.0, y - 0.1, 71.9), X))
    p.append(ink(m, arts, "mdisc", 7.6, (-86.8, y - 0.1, 71.9), X))
    for x in (-186.8, -100.6):
        p += turned_to_front(usb_a(m, arts, -x, 55.4, -FACE - 0.2))
        p.append(quads(m, arts, "usb", 3.0, x + 0.6, 50.0))
    p += turned_to_front(ports.dsub(m, arts, 9, 146.6, 55.3, -FACE - 4.6, "vga", posts=False))
    p.append(block("vback", -158, -135, FACE + 5, FACE + 6, 49, 61, m["dark"]))
    for x in (-160.0, -133.9):
        ring = [
            (disc(0, 0, r, 10), y)
            for r, y in ((1.5, -FACE - 1.2), (1.5, -FACE - 0.1), (0.8, -FACE - 0.1), (0.8, -FACE - 2.5))
        ]
        p += turned_to_front([ports.turned("nut", ring, m["steel"], -x, 55.0)])
    p.append(quads(m, arts, "screen", 3.4, -146.4, 47.9))


def blank(m, arts, p):
    xs, zs = [-63.6 + 6.52 * i for i in range(17)], [16.4 + 3.535 * i for i in range(16)]
    p.append(
        sheet(
            "blank2",
            rect(D1 + 0.9, D2 - 0.9, 3.0, 84.3, 0.8),
            slots(xs, zs, 5.5, 2.65),
            FACE,
            FACE + 1.6,
            m["black"],
            short=1.25,
        )
    )


def drives(m, arts, by):
    p, k = by["cage"], m["black"]
    teeth, z = [(60, 84.4), (60, 80.6)], 79.8  # numbered strip with a tooth over every gap
    for i in range(8):
        c = DRIVE1 + PITCH * i
        teeth += (
            [(c - 5.4, 80.6), (c - 4.6, 81.6), (c + 4.6, 81.6), (c + 5.4, 80.6)]
            if i % 2 == 0
            else [(c - 5.4, 80.6), (c - 4.6, 81.6), (c + 4.6, 81.6), (c + 5.4, 80.6)]
        )
        p.append(quads(m, arts, f"bay{i + 1}", 2.3, c + 0.6, 83.0, F + 1.1))
    teeth += [(191.8, 80.6), (191.8, 84.4)]
    p.append(sheet("strip", teeth, [], F + 1.3, F + 8, k))
    p.append(block("stripb", 60, 191.8, F + 4, F + 12, z, 84.4, m["dark"]))
    for i in range(8):
        c = DRIVE1 + PITCH * i
        by["drives"] += carrier(m, arts, c) if i < 6 else filler(m, c)
        p.append(quads(m, arts, "spring", 68, c - PITCH / 2 + 0.1, 42.0, F + 2.6))


def carrier(m, arts, x):
    """Hot-plug SFF carrier: label plate, slim lever between two openings, status ring, eject button."""
    k, y = m["black"], F + 1.2
    p = [
        sheet(
            "cframe",
            rect(x - 7.3, x + 7.3, 21.9, 79.3, 0.8),
            [[(x - 6.7, 38.4), (x + 6.7, 38.4), (x + 6.7, 77.6), (x - 6.7, 77.6)]],
            y + 2.4,
            y + 14,
            k,
        )
    ]
    p.append(paint(block("cshade", x - 6.8, x + 6.8, y + 13, y + 14, 38, 78, None), m, arts, "shadow"))
    p.append(pic(m, arts, "weave", x - 6.6, x + 6.6, 45, 62, y + 12.8))
    lever = [(6.9, 23.2), (6.9, 38.0), (3.8, 41.3), (3.8, 66.9), (5.9, 69.4), (5.9, 77.0)]
    lv = geo.prism(
        "clever", [(x - a, z) for a, z in lever[::-1]][::-1][::-1] + [(x + a, z) for a, z in lever], "y", y, y + 6, k
    )
    geo.bevel(lv, 0.45, 1, 30)
    p.append(lv)
    for s in (-1, 1):  # the light edges of both tapers above the ring
        q = [(3.9, 41.6), (7.0, 38.4), (6.6, 38.0), (3.5, 41.2)]
        p.append(
            paint(geo.face("glint", [(x + s * a, y - 0.12, z) for a, z in q], (0, -1, 0), m["print"]), m, arts, "grey")
        )
    p.append(block("ctop", x - 7.3, x + 7.3, y + 0.7, y + 9, 77.3, 79.3, k, 0.4))
    p.append(ports8(m, arts, x, y))
    p.append(roundel(m, arts, x, 33.0, 4.95, y - 0.1))
    rim = [(5.1, y - 0.02), (4.95, y - 0.4), (4.7, y - 0.08)]
    p.append(turned("cring", rim, k, x, 33.0, 18, False, False))
    # release button in its own frame
    p.append(
        sheet("cfoot", rect(x - 7.1, x + 7.1, 6.4, 20.9, 0.7), [rect(x - 5.0, x + 5.0, 10.6, 19.0, 0.5)], y, y + 10, k)
    )
    b = block("cbutton", x - 4.7, x + 4.7, y - 0.5, y + 5, 10.9, 18.7, None, 0.5, 1)
    p.append(paint(b, m, arts, "maroon"))
    p.append(block("cgap", x - 7, x + 7, y + 5, y + 6, 6, 24, m["dark"]))
    return p


def ports8(m, arts, x, y):
    """The label with its two cut corners."""
    ob = geo.face("clabel", [(x + a, y - 0.1, z) for a, z in ((-3.4, 67.0), (3.4, 67.0), (5.7, 69.4), (5.7, 76.7), (-5.7, 76.7), (-5.7, 69.4))],
                  (0, -1, 0), m["print"])  # fmt: skip
    uv(ob, arts["carrier"][0], x - 5.7, x + 5.7, 67.6, 76.6)
    return ob


def uv(ob, rect_, x0, x1, z0, z1, flip=False):
    import pipeline as pl

    u0, v0, u1, v1 = rect_
    lay = pl.layer(ob.data, "art").data
    for lp in ob.data.loops:
        c = ob.data.vertices[lp.vertex_index].co
        a, b = min(max((c.x - x0) / (x1 - x0), 0), 1), min(max((c.z - z0) / (z1 - z0), 0), 1)
        a = 1 - a if flip else a
        lay[lp.index].uv = (u0 + (u1 - u0) * a, v0 + (v1 - v0) * b)


def roundel(m, arts, x, z, r, y, name="ring", front=-1):
    ob = geo.face("d_" + name, [(a, y, b) for a, b in disc(x, z, r, 24)], (0, front, 0), m["print"])
    uv(ob, arts[name][0], x - r, x + r, z - r, z + r, front > 0)
    return ob


def filler(m, x):
    """Drive blank: hooded finger well above, flat face, vented well with a lip below."""
    k, y = m["black"], F + 1.4
    p = [block("bface", x - 7.1, x + 7.1, y, y + 9, 22.4, 57.0, k, 0.4)]
    p.append(block("bstep", x - 7.0, x + 7.0, y + 1.6, y + 9, 56.8, 61.2, k))
    p.append(block("bbar", x - 7.2, x + 7.2, y - 0.2, y + 9, 60.8, 63.4, k, 0.5))
    p.append(block("bhood", x - 6.2, x + 6.2, y, y + 9, 78.0, 79.4, k, 0.4))
    for s in (-1, 1):
        p.append(block("bwall", x + s * 6.3, x + s * 7.2, y, y + 9, 63, 79, k, 0.2))
        p.append(block("bwall", x + s * 6.3, x + s * 7.2, y + 0.4, y + 9, 6.6, 22.4, k, 0.2))
    p.append(block("bwell", x - 6.4, x + 6.4, y + 6, y + 7, 63, 78.4, k))
    p.append(block("bnose", x - 3.4, x + 3.4, y + 3.4, y + 7, 63, 78.2, k, 0.6))
    vents = [
        rect(x + a - 0.7, x + a + 0.7, z, z + h, 0.3)
        for a, z, h in (
            (-3.6, 16.2, 3.2),
            (-1.4, 17.6, 2.4),
            (1.4, 17.6, 2.4),
            (3.6, 16.2, 3.2),
            (-3.6, 11.8, 2.4),
            (0, 13.6, 2.8),
            (3.6, 11.8, 2.4),
        )
    ]
    p.append(sheet("bvent", rect(x - 6.4, x + 6.4, 6.6, 22.5), vents, y + 4.6, y + 6, k))
    p.append(block("bvb", x - 6.4, x + 6.4, y + 8, y + 9, 6.6, 22, m["dark"]))
    p.append(block("blip", x - 7.0, x + 7.0, y - 0.3, y + 5, 6.2, 7.5, k, 0.4))
    return p


def control(m, arts, by):
    """Power and UID buttons, two lamps, serial-label pull tab, USB 3.0 on its end."""
    p, k = by["panel"], m["black"]
    px = 210.0
    holes = [rect(199.7, 204.2, 50.0 + 3.57 * i, 52.7 + 3.57 * i, 0.7) for i in range(8)]
    holes += [rect(px - 2.5, px + 2.5, z - 2.5, z + 2.5, 0.5) for z in (75.2, 51.2)]
    holes += [rect(px - 1.5, px + 1.5, z - 1.5, z + 1.5, 0.4) for z in (66.2, 60.0)]
    holes += [rect(200.6, 205.6, 8.6, 45.4, 0.3), rect(206.6, 212.6, 12.6, 26.6, 0.4)]
    p.append(sheet("cpanel", rect(197.0, 215.5, 3.0, 84.2, 0.6), holes, FACE, FACE + 2, k, short=1.05))
    for z, c in ((75.2, "led"), (51.2, "off")):
        p.append(
            paint(block("cbtn", px - 2.2, px + 2.2, FACE - 0.4, FACE + 4, z - 2.2, z + 2.2, None, 0.4), m, arts, c)
        )
    for z in (66.2, 60.0):
        p.append(
            paint(block("clamp", px - 1.5, px + 1.5, FACE + 0.4, FACE + 3, z - 1.5, z + 1.5, None), m, arts, "led")
        )
    p.append(block("ptab", 200.9, 205.3, FACE - 0.7, FACE + 6, 9.0, 45.0, k, 0.4))
    p.append(quads(m, arts, "tab", 25, 203.1, 26.6, FACE - 0.82))
    for n, h, z in (("power", 2.7, 79.9), ("health", 2.6, 69.6), ("lanw", 2.3, 63.2), ("uidw", 1.9, 55.2)):
        p.append(quads(m, arts, n, h, px, z))
    p.append(quads(m, arts, "ss", 2.4, 209.8, 28.4))
    u = turned_to_front(usb_a(m, arts, 0, 0, 0, True))
    p += [geo.move(geo.move(o, rot=(0, -90, 0)), (209.6, FACE + 0.2, 19.6)) for o in u]
    p.append(block("cback", 197.5, 206.4, FACE + 5, FACE + 6, 48, 82, m["dark"]))
    p.append(block("cbackr", 206.4, 215, FACE + 5, FACE + 6, 48, 82, m["dark"]))


def ear(m, arts, s):
    """Rack ear: upper cover, stepped inner column with its comb windows, and the pull-out lever with the lip."""
    e = m["satin"]
    y0 = F - 27.0
    p = []

    def lp(x0, x1, ya, yb, r, z):
        cx, cy, w, d = (x0 + x1) / 2, (ya + yb) / 2, x1 - x0, yb - ya
        return geo.xy([(s * u, v) for u, v in geo.rrect(w, d, (0.1, 0.1, r, r) if False else r, 3, cx, cy)], z)

    def solid(name, x0, x1, ya, yb, z0, z1, r, top=1.2, low=0.4):
        rows = [(low, z0), (0, z0 + low), (0, z1 - top), (top * 0.3, z1 - top * 0.3), (top, z1)]
        o = geo.loft(name, [lp(x0 + i, x1 - i, ya + i, yb, max(r - i, 0.2), z) for i, z in rows], e)
        return o

    p.append(solid("eartop", 221.9, 241.3, y0, F + 3.0, 38.2, 87.3, 1.6))
    wins = ((21.0, 39.0), (47.6, 66.0)) if s < 0 else ((13.0, 60.0),)
    p += column(e, s, y0, wins)
    for a, b in wins:
        n = round((b - a) / 4.6)
        for i in range(1, n):
            z = a + (b - a) * i / n
            p.append(block("comb", s * 216.4, s * 219.4, y0 + 9.4, y0 + 13.6, z - 0.35, z + 0.35, e))
    # lever: narrower than the cover, its lip curling forward
    p.append(solid("earlow", 222.6, 240.4, y0 + 1.6, F + 1.0, 0.4, 36.4, 1.6, 0.3, 1.2))
    prof = [
        (y0 + 2.4, 33.4),
        (y0 + 1.5, 34.6),
        (y0 - 0.4, 35.4),
        (y0 - 3.0, 35.6),
        (y0 - 3.8, 36.3),
        (y0 - 3.7, 37.1),
        (y0 - 3.0, 37.6),
        (y0 + 5, 37.6),
        (y0 + 5, 33.4),
    ]
    lip = geo.loft("earlip", [geo.yz(prof, s * u) for u in (222.3, 241.0)], e)
    geo.bevel(lip, 0.35, 1, 50)
    p.append(lip)
    p.append(block("eargap", s * 223, s * 240, y0 + 3, F, 37.0, 38.6, m["dark"]))
    if s > 0:
        p.append(ear_badge(m, arts, y0 + 1.6))
    else:
        p.append(pic(m, arts, "xeon", -239.6, -229.6, 17.6, 31.6, y0 + 1.45))
    return p


def column(e, s, y0, wins):
    """Inner column of an ear: a rounded front and, towards the middle of the machine, one flat plate with true
    windows. Cutting two windows out of a solid left a sloping sliver across both, so nothing is cut here."""
    line = ((216.0, F + 0.4), (216.0, y0 + 7.4), (216.5, y0 + 6.0), (217.8, y0 + 5.4), (221.0, y0 + 5.2), (222.4, y0 + 4.2),
            (222.4, F + 0.4))  # fmt: skip
    rows = [[(min(max(u, 216 + i), 222.4 - i), max(v, y0 + 5.2 + i)) if i else (u, v) for u, v in line]
            for i in (0.5, 0, 0, 0.5)]  # fmt: skip
    col = geo.loft(
        "earcol", [geo.xy([(s * u, v) for u, v in r], z) for r, z in zip(rows, (0.6, 1.1, 85.9, 86.4), strict=True)], e
    )
    bm = bmesh.new()  # the plate takes the place of the loft's inner side
    bm.from_mesh(col.data)
    bmesh.ops.delete(
        bm, geom=[f for f in bm.faces if all(abs(v.co.x - s * 216) < 1e-4 for v in f.verts)], context="FACES"
    )
    bm.to_mesh(col.data)
    bm.free()
    a, b = s * 216.0, s * 219.4
    y1, y2, c = y0 + 9.6, F - 6.0, 0.35  # c: chamfer round a window
    holes = [rect(y1 - c, y2 + c, z0 - c, z1 + c) for z0, z1 in wins]
    p = [col, sheet("earplate", rect(y0 + 7.4, F + 0.4, 1.1, 85.9), holes, a, b, e, "x", rim=False, walls=False)]
    for z0, z1 in wins:
        lps = [geo.yz(rect(y1 - q, y2 + q, z0 - q, z1 + q), x) for q, x in ((c, a), (0, a + s * c), (0, b))]
        w = geo.loft("earwin", lps, e, False, True)
        if w.data.polygons[-1].normal.x * s > 0:  # its floor looks to the middle of the machine
            w.data.flip_normals()
        p.append(w)
    return p


def ear_badge(m, arts, y):
    ob = geo.loft("badge", [geo.xz(geo.rrect(15.3, 25.6, 1.3, 4, 231.6, 17.05), y - 0.12)], m["print"], True, False)
    if ob.data.polygons[0].normal.y > 0:
        ob.data.flip_normals()
    uv(ob, arts["badge"][0], 231.6 - 7.65, 231.6 + 7.65, 4.25, 29.85)
    return ob


__all__ = ["front", "pill", "roundel", "uv"]
