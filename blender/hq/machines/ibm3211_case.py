"""Outside of the IBM 3211 and 3811: every panel an object of its own, sorted by the part it belongs to. Machine frame, millimetres."""

import math

import geo
from machines import ibm3211_layout as lay
from machines.ibm5160_boards import Kit
from parts import wide

TILT = 90 - math.degrees(lay.LEAN)


def lean(z):
    """y of the hood's front at height z."""
    return lay.HY0 + (z - lay.Z1) * math.tan(lay.LEAN)


def slab(m, x0, x1, r=2.0):
    return geo.box("slab", (x1 - x0, lay.D, lay.Z1 - lay.SLAB), ((x0 + x1) / 2, lay.D / 2, lay.SLAB), m["black"], r)


def top(m):
    a = slab(m, 0, lay.SPLIT - 1.5)
    x0, x1, y0, y1 = lay.WELL
    geo.cut(a, [geo.box("c", (x1 - x0, y1 - y0, 60), ((x0 + x1) / 2, (y0 + y1) / 2, lay.SLAB - 12), None, 0)])
    return [a, slab(m, lay.SPLIT + 1.5, lay.W)]


def front(m, name, rect, r=1.6):
    """Front panel: a pan of sheet steel, 20 deep, open at the back."""
    x0, x1, z0, z1 = rect
    ob = geo.box(name, (x1 - x0, 20, z1 - z0), ((x0 + x1) / 2, 10, z0), m["front"], r, 2)
    geo.cut(ob, [geo.box("c", (x1 - x0 - 4, 30, z1 - z0 - 4), ((x0 + x1) / 2, 17, z0 + 2), None, 0)])
    return ob


def names(m, arts, which):
    out = []
    k = Kit(arts)
    x, z = lay.PLATES[which]
    k.at(x, 0, z, rx=90).box(122, 24, 0.6, "panel", z=-0.1)
    out.append(k.make("plate", m["sheet"]))
    for n, cx, cz, w in lay.NAMES[2 * which : 2 * which + 2]:
        out.append(wide(m, arts, n, w, (cx, -0.7, cz)))
    return out


def door(m, arts):
    x0, x1, z0, z1 = lay.DOOR
    a, b, c, d = lay.DOOR_IN
    ob = geo.box("door", (x1 - x0, 20, z1 - z0), ((x0 + x1) / 2, 10, z0), m["white"], 1.5, 2)
    geo.cut(ob, [geo.box("c", (b - a, 60, d - c), ((a + b) / 2, 10, c), None, 1.5, 2)])
    k = Kit(arts)
    k.at(x0 + 12, 20, 420, rx=-90).box(14, 40, 5, "zinc")  # magnetic catch
    return [ob, k.make("bits_doorcatch", m["sheet"])]


def side(m, right=False):
    x = lay.W - 2 if right else 2
    s = -1 if right else 1
    y0 = 21 if right else 3  # the wide door of the 3811 covers the edge of its side
    out = [
        geo.box("side", (4, lay.D - 3 - y0, lay.TOP - lay.Z0), (x, (lay.D - 3 + y0) / 2, lay.Z0), m["white"], 1.2, 2)
    ]
    out += [geo.box("side_rib", (10, 40, 960), (x + s * 7.4, y, 140), m["white"], 0.6, 1) for y in (190, 550)]
    return out


def shell(m, name, x0, x1, open_low=True):
    """Hood section: folded sheet 2.5 thick, leaning front, open below."""

    def outline(i, low):
        t = i / math.cos(lay.LEAN)
        return [
            (lean(low) + t, low),
            (lay.HREAR - i, low),
            (lay.HREAR - i, lay.HTOP - i),
            (lean(lay.HTOP - i) + t, lay.HTOP - i),
        ]

    ob = geo.prism(name, outline(0, lay.Z1 + 1.5), "x", x0, x1, m["white"], 4.0, 3)
    geo.cut(ob, [geo.prism("c", outline(2.5, lay.Z1 - 20), "x", x0 + 2.5, x1 - 2.5, None)])
    return ob


def cover(m, arts):
    """The motorized cover: hood right of the slit, with the window in front and its continuation in the top."""
    ob = shell(m, "lid", lay.HSEAM + 1.5, lay.HX1)
    x0, x1, z0, z1 = lay.WINDOW
    xm = (x0 + x1) / 2
    geo.cut(ob, [geo.box("c", (x1 - x0, 60, z1 - z0), (xm, 138, z0), None, 0)])
    _, _, y0, y1 = lay.SKYLIGHT
    geo.cut(ob, [geo.box("c", (x1 - x0, y1 - y0, 20), (xm, (y0 + y1) / 2, lay.HTOP - 10), None, 0)])
    k = Kit(arts)

    def on(x, z, w, h, t, col, top=None):
        k.at(x, lean(z), z, rx=TILT).box(w, h, t, col, z=-0.2, top=top)

    zm, zh = (z0 + z1) / 2, (z1 - z0) / math.cos(lay.LEAN)
    for x in (x0 - 5, x1 + 5):
        on(x, zm, 10, zh + 20, 1.4, "trim")
    on(xm, z0 - 4, x1 - x0, 7, 1.4, "trim")
    on(xm, z1 + 4.5, x1 - x0, 8, 1.4, "trim")
    for x in (x0 - 4, x1 + 4):
        k.at(x, (y0 + y1) / 2, lay.HTOP - 0.2).box(8, y1 - y0 + 14, 1.4, "trim")
    k.at(xm, y1 + 4, lay.HTOP - 0.2).box(x1 - x0, 8, 1.4, "trim")
    cx, cz, w, h = lay.COUNTER
    on(cx, cz, w, h, 1.0, "panel", "counter")
    a, b = lay.HSEAM + 8, lay.HX1 - 8  # dark lining against the noise
    for p, q, y in ((a, x0 - 9, 176), (x0 - 9, x1 + 9, y1 + 6), (x1 + 9, b, 176)):
        k.at((p + q) / 2, (y + 728) / 2, lay.HTOP - 7).box(q - p, 728 - y, 4, "bay")
    k.at((a + b) / 2, 728, lay.Z1 + 12).box(b - a, 4, 156, "bay", floor=True)
    for x in (300, 1290):  # arms that lift it, on the inside
        k.at(x, 715, 1215).box(16, 8, 120, "zincdark", floor=True)
    return [ob, k.make("lid_trim", m["sheet"])]


def key(arts, x, z, col, lift=1.2):
    k = Kit(arts)
    k.at(x, lean(z), z, rx=TILT).box(*lay.KEY, 1.6, col, z=lift, taper=0.5)
    return k


def console(m, arts):
    """Fixed left end of the hood with the operator's panel. Returns (objects, {control: objects})."""
    ob = shell(m, "console", lay.HX0, lay.HSEAM - 1.5)
    x0, x1, z0, z1 = lay.PANEL
    zm = (z0 + z1) / 2
    k = Kit(arts)
    k.at((x0 + x1) / 2, lean(zm), zm, rx=TILT).box(x1 - x0, (z1 - z0) / math.cos(lay.LEAN), 1.4, "panel", z=-0.2)
    live, out = {}, [ob]
    for i, (text, name, _) in enumerate(lay.KEYS):
        x, z = lay.COLS[i % 5], lay.ROWS[i // 5]
        k.at(x, lean(z), z, rx=TILT).box(lay.KEY[0] + 1.6, lay.KEY[1] + 1.6, 0.3, "seam", z=1.15)
        lamp = (name or "").startswith("lamp_")
        q = key(arts, x, z, "lamp" if lamp else "keydark" if not text else "key").make(name or "key", m["sheet"])
        out.append(q)
        if name:
            live[name] = [q]
        if text:
            s, c = math.sin(lay.LEAN), math.cos(lay.LEAN)
            h = lay.KEY[1] / 1.0
            rect, _ = arts[f"key{i}"]
            print_ = geo.decal(
                "d_key", lay.KEY[0], h, (x, lean(z) - 2.95 * c, z + 2.95 * s), (1, 0, 0), (0, s, c), m["decal"], rect
            )
            out.append(print_)
            if name == "button_cover":
                live[name].append(print_)
    out.append(k.make("bits_console", m["sheet"]))
    return out, live


def louvres(ob, x0, x1, z0, n, m):
    geo.cut(
        ob,
        [geo.box("s", (x1 - x0, 30, 5), ((x0 + x1) / 2, lay.D - 8, z0 + 13 * i), None, 0) for i in range(n)],
        m["dark"],
    )


def rear(m, arts):
    """Rear panels. No picture shows the rear: the opening of the power stacker and all sizes are ESTIMATE; the panel follows figure 13."""
    y = lay.D - 12
    a = geo.box("rear", (lay.SPLIT - 8, 18, lay.TOP - lay.Z0), ((lay.SPLIT + 4) / 2, y, lay.Z0), m["front"], 1.6, 2)
    x0, x1, z0, z1 = lay.OUTLET
    geo.cut(a, [geo.box("c", (x1 - x0, 60, z1 - z0), ((x0 + x1) / 2, y, z0), None, 1.5, 2)])
    b = geo.box("rear", (lay.W2 - 8, 18, lay.TOP - lay.Z0), (lay.SPLIT + 2 + lay.W2 / 2, y, lay.Z0), m["front"], 1.6, 2)
    louvres(a, 1080, 1380, 180, 12, m)
    louvres(b, 1540, 2060, 820, 14, m)
    louvres(b, 1540, 2060, 180, 8, m)
    k = Kit(arts)
    x, z, w, h = lay.REARPANEL
    yy = lay.D - 3
    k.at(x, yy, z, rz=180, rx=90).box(w, h, 2.4, "panel", z=-0.4, top="rearpanel")
    kx, kz = x - (268 / 537 - 0.5) * w, z + h / 2 - 250 / 807 * h
    k.at(kx, yy + 2, kz, rz=180, rx=90).tube(
        [(20.5, -0.4), (20.5, 3), (19, 4), (10.5, 4.4), (10.5, 15), (9, 16.5)], "rubber", "z", 28
    )
    k.box(3, 11, 1.2, "white", y=14.5, z=3.6)
    for lx in (x0 - 5, x1 + 5):
        k.at(lx, yy, (z0 + z1) / 2, rz=180, rx=90).box(10, z1 - z0 + 20, 3, "trim", z=-0.4)
    for lz in (z0 - 5, z1 + 5):
        k.at((x0 + x1) / 2, yy, lz, rz=180, rx=90).box(x1 - x0, 10, 3, "trim", z=-0.4)
    return [a, b, k.make("bits_rear", m["sheet"])]


def base(m, arts):
    """Plinth, frame and the lined bay behind the forms window."""
    ix, iy = lay.PLINTH
    out = [geo.box("plinth", (lay.W - 2 * ix, lay.D - 2 * iy, lay.Z0 - 1), (lay.W / 2, lay.D / 2, 0), m["black"], 2, 2)]
    k = Kit(arts)
    for x in (32, lay.SPLIT - 22, lay.SPLIT + 24, lay.W - 34):
        for y in (40, 700):
            k.at(x, y, lay.Z0 - 1).box(24, 24, lay.SLAB - lay.Z0 - 1, "zincdark")
        for z in (lay.Z0, 1128):
            k.at(x, 370, z).box(20, 636, 22, "zincdark", floor=True)
    for x0, x1 in ((44, lay.SPLIT - 34), (lay.SPLIT + 36, lay.W - 46)):
        k.at((x0 + x1) / 2, 706, 1128).box(x1 - x0, 10, 22, "zincdark", floor=True)
        k.at((x0 + x1) / 2, 30, 1144).box(x1 - x0, 8, 8, "zincdark", floor=True)
    k.at(840, 26, 716).box(1204, 5, 26, "seam", floor=True)  # rail behind the joint of the front panels
    for x in (231, 1446):  # dark strips behind the upright joints, front and rear, and behind the louvres
        k.at(x, 24, lay.Z0).box(12, 3, lay.TOP - lay.Z0, "seam", floor=True)
    for x, w, z, h in (
        (lay.SPLIT + 3, 14, lay.Z0, lay.TOP - lay.Z0),
        (1230, 320, 170, 170),
        (1800, 540, 170, 120),
        (1800, 540, 810, 190),
    ):
        k.at(x, 717, z).box(w, 2, h, "seam", floor=True)
    x0, x1, y0, y1, z0, z1 = lay.BAY
    for x in (x0 + 1, x1 - 1):
        k.at(x, (y0 + y1) / 2, z0).box(2, y1 - y0, z1 - z0, "bay")
    k.at((x0 + x1) / 2, y1 - 1, z0).box(x1 - x0, 2, z1 - z0, "bay")
    k.at((x0 + x1) / 2, (y0 + y1) / 2, z0 - 2).box(x1 - x0, y1 - y0, 2, "bay")
    for a, b in ((y0, lay.PLANE - 12), (lay.PLANE + 12, y1)):  # its ceiling, with the slot the forms climb through
        k.at((x0 + x1) / 2, (a + b) / 2, z1 - 2).box(x1 - x0, b - a, 2, "bay", floor=True)
    out.append(k.make("bits_base", m["sheet"]))
    return out
