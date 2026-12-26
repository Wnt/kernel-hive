"""Outside of the CONTROL DATA 501: cabinet, doors, top, name plate, buttons, rear and stacker. Machine frame, millimetres."""

import math

import geo
from machines import cdc501_layout as lay
from machines.ibm5160_boards import Kit
from parts import wide


def span(name, x0, x1, y0, y1, z0, z1, mat, r=1.0, seg=2):
    return geo.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, r, seg)


def frame(m, arts):
    """Front uprights, sill, plinth, casters and the uprights inside."""
    out = []
    r = 14
    nose = [(r - r * math.cos(a), lay.H - r + r * math.sin(a)) for a in (math.radians(90 * i / 6) for i in range(7))]
    prof = [(0, lay.Z0), *nose, (lay.SEAM - 0.8, lay.H), (lay.SEAM - 0.8, lay.Z0)]
    for x0 in (0, lay.W - lay.PW):
        out.append(geo.prism("upright", prof, "x", x0, x0 + lay.PW, m["light"], 1.2, 2))
    a, b = lay.PW + 0.4, lay.W - lay.PW - 0.4
    out.append(
        geo.prism("sill", [(0, lay.Z0), (0, lay.SILL), (66, 111.6), (66, lay.Z0)], "x", a, b, m["light"], 1.5, 2)
    )
    px, py, pz = lay.PLINTH
    out.append(span("plinth", px, lay.W - px, py, 640, pz, 87, m["dark"], 1))
    k = Kit(arts)
    for x in (110, lay.W - 110):
        for y in (140, 560):
            k.at(x, y, 52).box(60, 60, 9, "zincdark", floor=True)
            for s in (-1, 1):
                k.at(x + s * 16, y + 8, 22).box(3, 34, 32, "zincdark", floor=True)
            k.at(x, y + 14, 26).tube([(22, -12), (26, -10), (26, 10), (22, 12)], "rubber", "x", 18)
    for x in (34, lay.W - 34):
        for y in (426, 640):
            k.at(x, y, 87).box(14, 20, 1180, "zincdark")
        k.at(x, 533, 1240).box(14, 194, 24, "zincdark", floor=True)
        k.at(x, 370, 87).box(14, 540, 16, "zincdark", floor=True)
    k.at(lay.W / 2, 640, 1220).box(lay.W - 90, 14, 24, "zincdark", floor=True)
    out.append(k.make("bits_frame", m["sheet"]))
    return out


def shell(m, x0, x1, y1, name):
    """Header and top in one: folded sheet 3 thick, open below; its rear lip is shorter than the header."""
    ob = span(name, x0, x1, 0, y1, lay.HEAD, lay.H, m["light"], 3, 3)
    geo.cut(ob, [span("c", x0 + 3, x1 - 3, 3, y1 - 3, lay.HEAD - 20, lay.H - 3, None, 0)])
    geo.cut(ob, [span("c", x0 - 5, x1 + 5, 62, y1 + 20, lay.HEAD - 20, lay.LIP, None, 0)])
    return ob


def lid(m):
    """Middle piece with the dark window in the top."""
    ob = shell(m, lay.S1 + 1, lay.S2 - 1, lay.COVER, "lid")
    x0, x1, y0, y1 = lay.WINDOW
    geo.cut(ob, [span("c", x0, x1, y0, y1, lay.H - 20, lay.H + 10, None, 0)])
    pane = geo.decal(
        "d_glass_top",
        x1 - x0,
        y1 - y0,
        ((x0 + x1) / 2, (y0 + y1) / 2, lay.H - 1),
        (1, 0, 0),
        (0, 1, 0),
        m["glass"],
        (0, 0, 1, 1),
    )
    return [ob, pane]


def ends(m, arts):
    """The two outer pieces of header and top with the strip that joins them at the rear, plate and buttons. Returns (objects, {lamp: objects})."""
    out = [shell(m, lay.PW + 0.6, lay.S1 - 1, lay.D, "end"), shell(m, lay.S2 + 1, lay.W - lay.PW - 0.6, lay.D, "end")]
    out.append(span("rail", lay.S1 + 1, lay.S2 - 1, lay.COVER + 1.5, lay.D, lay.LIP, lay.H, m["light"], 1.2))
    k = Kit(arts)
    x0, x1, z0, z1 = lay.PLATE
    k.at((x0 + x1) / 2, 0, (z0 + z1) / 2, rx=90).box(x1 - x0, z1 - z0, 8, "plate", z=-0.4, top="plate", taper=0.4)
    live = {}
    for i, (_, lamp) in enumerate(lay.KEYS):
        x, z = lay.COLS[i % 4], lay.ROWS[i // 4]
        k.at(x, 0, z, rx=90).box(*lay.FRAME, 5, "bezel", z=-0.3, taper=1.6)
        q = Kit(arts) if lamp else k
        q.at(x, 0, z, rx=90).box(*lay.CAP, 4, "cap", z=4.5, taper=0.7)
        if lamp:
            live[lamp] = [q.make(lamp, m["sheet"])]
            out += live[lamp]
        out.append(wide(m, arts, f"key{i}", lay.CAP[0], (x, -8.7, z)))
    out.append(k.make("bits_header", m["sheet"]))
    return out, live


def side(m, right):
    x0 = lay.W - lay.PW if right else 0
    ob = span("side", x0, x0 + lay.PW, lay.SEAM + 0.8, lay.D, lay.Z0, lay.H, m["light"], 1.6)
    inner = -4 if right else 4
    geo.cut(
        ob, [span("c", x0 + inner, x0 + lay.PW + inner, lay.SEAM + 22, lay.D - 22, lay.Z0 + 22, lay.H - 22, None, 0)]
    )
    return [ob]


def door(m, arts, rect):
    """One leaf: dark sheet with fourteen deep openings, a light line round each, dark glass at the back."""
    x0, x1, a, b = rect
    left = x0 < lay.W / 2 - 100
    leaf = span("leaf", x0, x1, lay.DY, lay.DBACK, lay.DZ0, lay.DZ1, m["dark"], 1.2)
    e = lay.EDGE
    geo.cut(
        leaf,
        [
            span("c", a + e - 1, b - e + 1, 0, 90, z0 + e - 1, z1 - e + 1, None, 0)
            for z0, z1 in map(lay.pane, range(lay.PANES))
        ],
    )
    out = [leaf]
    k = Kit(arts)
    for i in range(lay.PANES):
        z0, z1 = lay.pane(i)
        for z in (z0 + e / 2, z1 - e / 2):
            k.at((a + b) / 2, lay.DY + 1, z, rx=90).box(b - a, e, 2.6, "line", taper=0.3)
        for x in (a + e / 2, b - e / 2):
            k.at(x, lay.DY + 1, (z0 + z1) / 2, rx=90).box(e, z1 - z0 - 2 * e, 2.6, "line", taper=0.3)
        w, h = b - a - 2 * e + 2, z1 - z0 - 2 * e + 2
        out.append(
            geo.decal(
                "d_glass", w, h, ((a + b) / 2, lay.GLASS, (z0 + z1) / 2), (1, 0, 0), (0, 0, 1), m["glass"], (0, 0, 1, 1)
            )
        )
    p0, p1, front = lay.POST
    q0, q1 = (p0, x1) if left else (x0, p1)
    out.append(span("post", q0, q1, front, lay.DY + 1, lay.DZ0 + 1, lay.DZ1 - 1, m["dark"], 1.2))
    hx = lay.HINGE[0] if left else lay.W - lay.HINGE[0]
    for z in (180, 1150):
        k.at(hx, lay.DBACK, z).box(20, 5, 40, "zincdark", floor=True)
    if not left:  # covers the joint between the leaves from behind
        k.at(x0, lay.DBACK, lay.DZ0 + 4).box(7, 1.6, lay.DZ1 - lay.DZ0 - 8, "seam", floor=True)
    k.at(q1 - 16 if left else q0 + 20, lay.DBACK, 640).box(16, 5, 44, "zinc", floor=True)
    out.append(k.make("bits_door", m["sheet"]))
    return out


def rear(m, arts):
    """Rear sheet with the paper slot, the four small buttons, and the stacker that stands out behind it."""
    y1 = lay.D - 2
    sheet = span("rear", lay.PW + 1.5, lay.W - lay.PW - 1.5, y1 - 12, y1, 88, lay.LIP - 2, m["dark"], 1.2)
    x0, x1, z0, z1 = lay.SLOT
    geo.cut(sheet, [span("c", x0, x1, y1 - 40, y1 + 20, z0, z1 + 20, None, 0)])
    sx0, sx1, sz0, sz1 = lay.STACKER
    box = span("stacker", sx0, sx1, y1 - 1, lay.DEEP, sz0, sz1, m["dark"], 3, 3)
    a, b, c, d = lay.LID
    out = [sheet, box]
    k = Kit(arts)
    z = sz1
    for x in (a, b):
        k.at(x, (c + d) / 2, z - 0.3).box(2.4, d - c, 0.6, "seam")
    k.at((a + b) / 2, d, z - 0.3).box(b - a, 2.4, 0.6, "seam")
    k.at((a + b) / 2, 688, z - 0.3).box(b - a - 30, 9, 2.6, "zincdark", taper=1)
    for i, (_, x, zz) in enumerate(lay.AUX):
        k.at(x, y1, zz, rz=180, rx=90).tube(
            [(9, -0.4), (9, 1.6), (6.8, 2), (6.8, 6), (6, 6.8, "cap")], "bezel", "z", 18
        )
        out.append(wide(m, arts, f"aux{i}", 22, (x, y1 + 0.4, zz - 13.5), (-1, 0, 0), (0, 0, 1)))
    out.append(k.make("bits_rear", m["sheet"]))
    return out
