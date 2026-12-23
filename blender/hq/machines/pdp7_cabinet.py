"""PDP-7, the three bays: frame, end panels, doors, roof, casters, and the table in front of the middle bay."""

import geo
from machines import pdp7_layout as lay
from machines.pdp7_front import screw, slab, turned

X = lay.W / 2
SIDE = 11.0  # plates at the sides of the middle bay
HX = lay.BAY / 2


def pan(name, x0, x1, z0, z1, y, d, mat, lip=16.0):
    """Door leaf of folded sheet: face at y, folded back to y + d (d < 0: it faces the rear)."""
    s = 1 if d > 0 else -1

    def ring(i, q):
        return geo.xz(geo.rrect(x1 - x0 - 2 * i, z1 - z0 - 2 * i, 0.9, 1, (x0 + x1) / 2, (z0 + z1) / 2), q)

    e = 1.4
    loops = [
        ring(e, y),
        ring(e * 0.3, y + s * e * 0.3),
        ring(0, y + s * e),
        ring(0, y + d),
        ring(lip, y + d),
        ring(lip, y + d - s * 1.5),
        ring(1.5, y + d - s * 1.5),
        ring(1.5, y + s * 1.6),
    ]
    return geo.loft(name, loops, mat)


def leaves(m, x0, x1, z0, z1, y, d, n, left=100, right=100):
    """A pair of doors between x0 and x1, hinged at the outer sides: panels {name: ...} for the kit. left, right: how far each swings."""
    out = {}
    mid, g = (x0 + x1) / 2, 2.0
    s = 1 if d > 0 else -1
    for a, b, side, hinge in ((x0 + g, mid - g, "l", x0 + g), (mid + g, x1 - g, "r", x1 - g)):
        leaf = pan(f"door_{n}{side}", a, b, z0, z1, y, d, m["blue"])
        out[f"panel_{n}_{side}"] = {
            "of": "cabinet",
            "parts": [leaf],
            "pivot": (hinge, y, (z0 + z1) / 2),
            "axis": (0, 0, 1),
            "deg": -s * left if side == "l" else s * right,
            "order": 1,
        }
    return out


def doors(m):
    """Six leaves in front (the right bay's are parted by the DECtape unit) and six at the rear. Beside the middle bay
    the table stops a leaf at 50 degrees, and the bay itself at 82."""
    out = {}
    out |= leaves(m, -X + lay.END, -HX, lay.DOOR0, lay.DOOR1, 0, 20, "front_left", right=50)
    out |= leaves(m, HX, X - lay.END, lay.RTAPE1 + 6, lay.DOOR1, 0, 20, "front_upper", left=82)
    out |= leaves(m, HX, X - lay.END, lay.DOOR0, lay.RDOOR1, 0, 20, "front_lower", left=50)
    for i, n in enumerate(("rear_a", "rear_b", "rear_c")):
        x = -X + lay.END + i * lay.BAY
        out |= leaves(m, x, x + lay.BAY, lay.DOOR0, lay.H - 14, lay.D, -20, n)
    for s, n in ((-1, "left"), (1, "right")):
        ob = (
            slab("end", s * X, s * (X - 25), 9, lay.D - 9, lay.SKIRT + 6, lay.H - 9, m["blue"], 1.2, 2)
            if s > 0
            else slab("end", -X, -X + 25, 9, lay.D - 9, lay.SKIRT + 6, lay.H - 9, m["blue"], 1.2, 2)
        )
        out[f"panel_end_{n}"] = {
            "of": "cabinet",
            "parts": [ob],
            "pivot": (s * X, lay.D / 2, 900),
            "move": (s * 160, 0, 0),
            "order": 2,
        }
    return out


def side_plate(m, s):
    """Metal plate at one side of the middle bay, with the cut-out for paper tape in its bright front edge."""
    x0, x1 = (HX - SIDE, HX) if s > 0 else (-HX, -HX + SIDE)
    lo, hi = lay.NOTCH
    y, b = lay.MID, 30.0
    p = [
        (y, lay.MID0),
        (y, lo - 5),
        (y + 5, lo),
        (y + 57, lo),
        (y + 62, lo + 5),
        (y + 62, hi - 5),
        (y + 57, hi),
        (y + 5, hi),
        (y, hi + 5),
        (y, lay.H - 8),
        (b, lay.H - 8),
        (b, lay.MID0),
    ]
    ob = geo.prism("side_plate", p, "x", x0 + 1.0, x1 - 1.0, m["p7_alu"])
    out = [ob]
    for z0, z1 in ((lay.MID0, lo - 4), (hi + 4, lay.H - 8)):  # bright extrusion along the front edge
        out.append(slab("edge", x0, x1, y - 1, y + 14, z0, z1, m["p7_edge"], 2.0, 2))
    return out


def louvred(m, x0, x1, y0, y1):
    """Roof plate of a bay, with the slots through which the fans blow out."""
    z = lay.H - 8
    out = [slab("roof", x0, x1, y0, y1, z, lay.H, m["p7_edge"], 1.5, 2)]
    for c in (-1, 1):
        for k in range(9):
            x, y = (x0 + x1) / 2 + c * 105, y1 - 330 + k * 26
            prof = [(y - 9, lay.H - 0.4), (y + 5, lay.H + 5), (y + 9, lay.H + 5), (y + 9, lay.H - 0.4)]
            out.append(geo.prism("louvre", prof, "x", x - 82, x + 82, m["p7_edge"], 0))
            out.append(slab("slot", x - 80, x + 80, y + 9, y + 9.4, lay.H, lay.H + 4, m["p7_void"]))
    return out


def caster(m, x, y, turn):
    """Twin-plate caster: wheel, fork, swivel plate."""
    out = [
        geo.cylinder("wheel", 27, -11, 11, "x", m["p7_rubber"], (22, 27.2), 20, 2.5),
        geo.cylinder("axle", 6, -17, 17, "x", m["p7_steel"], (22, 27.2), 8),
    ]
    for s in (-1, 1):
        out.append(
            geo.prism(
                "fork",
                [(-14, 57), (-14, 50), (14, 20), (30, 20), (30, 34), (16, 57)],
                "x",
                s * 14 - 1.3,
                s * 14 + 1.3,
                m["p7_steel"],
            )
        )
    out.append(slab("fork", -15.3, 15.3, -14, 16, 55, 58, m["p7_steel"]))
    out.append(slab("caster_plate", -32, 32, -32, 32, 58, 62, m["p7_steel"], 0.8, 1))
    return [geo.move(ob, (x, y, 0), (0, 0, turn)) for ob in out]


def frame(m):
    """Everything that stays: posts, rails, plinth, floors, roofs, casters."""
    out = []
    for s in (-1, 1):
        out += side_plate(m, s)
        for y0, y1 in ((-1, 9), (lay.D - 9, lay.D)):  # bright edges of the end panels, front and rear
            a, b = sorted((s * X, s * (X - lay.END)))
            out.append(slab("end_edge", a, b, y0, y1, lay.SKIRT, lay.H - 8, m["p7_edge"], 2.0, 2))
        a, b = sorted((s * X, s * (X - lay.END)))
        for z in (lay.SKIRT, lay.H - 9):
            out.append(slab("end_rail", a, b, 9, lay.D - 9, z, z + (6 if z < 100 else 1), m["p7_edge"]))
    for i in range(3):
        x0 = -X + lay.END + i * lay.BAY
        x1 = x0 + lay.BAY
        mid = i == 1
        out += louvred(
            m, x0 - (lay.END if i == 0 else 0), x1 + (lay.END if i == 2 else 0), lay.MID if mid else 0, lay.D
        )
        for px in (x0, x1 - 26):  # uprights with their inner flange
            for py in (24, lay.D - 62):
                out.append(slab("post", px, px + 26, py, py + 38, lay.SKIRT + 14, lay.H - 8, m["p7_steel"]))
        for py in (24, lay.D - 62):
            out.append(slab("head_rail", x0 + 26, x1 - 26, py, py + 38, lay.H - 46, lay.H - 8, m["p7_steel"]))
        out.append(slab("floor", x0, x1, 4, lay.D - 4, lay.SKIRT + 6, lay.SKIRT + 14, m["p7_dark"]))
        out.append(
            slab("plinth", x0 + 4, x1 - 4, (lay.MID if mid else 0) + 34, lay.D - 34, 34, lay.SKIRT + 6, m["p7_void"])
        )
        if not mid:
            out.append(slab("sill", x0, x1, 0, 24, lay.SKIRT, lay.DOOR0 - 4, m["p7_edge"], 1.2, 2))
        out.append(slab("sill_rear", x0, x1, lay.D - 24, lay.D, lay.SKIRT, lay.DOOR0 - 4, m["p7_edge"], 1.2, 2))
        for cx, cy, t in ((x0 + 92, 125, 24), (x1 - 92, 125, -38), (x0 + 92, 563, 160), (x1 - 92, 563, 205)):
            out += caster(m, cx, cy, t)
        # catches where the leaves meet, front and rear
        for y in (lay.D - 26,) if mid else (22, lay.D - 26):
            for z in (lay.SKIRT + 14, lay.H - 60):
                out.append(
                    slab("catch", (x0 + x1) / 2 - 24, (x0 + x1) / 2 + 24, y, y + 4, z, z + 16, m["p7_steel"], 0.6, 1)
                )
    # right bay: rails above and below the DECtape unit, and behind the panels on top
    x0, x1 = HX, X - lay.END
    out.append(slab("rail", x0, x1, -4, 24, lay.RDOOR1 + 4, lay.RTAPE0 - 4, m["p7_edge"], 1.2, 2))
    out.append(slab("rail", x0, x1, 2, 24, lay.RTAPE1 + 0.5, lay.RTAPE1 + 4, m["p7_edge"]))
    for a, b in ((-X + lay.END, -HX), (HX, X - lay.END)):
        out.append(slab("rail", a, b, 1, 24, lay.DOOR1 + 4, lay.HEAD - 2, m["p7_edge"], 1.2, 2))
    return out


def blank(m):
    """Blank white panel over the right-hand bay."""
    w, h = lay.IND
    x = lay.BAY
    out = [slab("blank", x - w / 2, x + w / 2, -5, 7, lay.HEAD, lay.HEAD + h - 1, m["p7_alu"], 1.0, 2)]
    out += [screw(m, x + s * (w / 2 - 14), lay.HEAD + 20, -5) for s in (-1, 1)]
    return out


def lower(m):
    """Below the console: the blue panel under the table and the bright kick plate."""
    x, y = lay.IN / 2 - 1, lay.FACE
    blue = pan("lower", -x, x, lay.KICK + 2, lay.TABLE + 1, y, 18, m["blue"])
    kick = [pan("kick", -x, x, lay.MID0 + 4, lay.KICK - 2, y, 18, m["p7_kick"])]
    kick += [screw(m, s * (x - 14), z, y, 3.4) for s in (-1, 1) for z in (lay.MID0 + 20, lay.KICK - 18)]
    return blue, kick


def plan(inset=0.0):
    """Outline of the table; the bend of the front edge is rounded over about 190 mm."""
    (bx, by), (cx, cy), (tx, ty), (fx, fy) = lay.WING
    k = 96.0
    d = ((tx - fx), (ty - fy))
    n = (d[0] ** 2 + d[1] ** 2) ** 0.5
    a, c = (fx - k, fy), (fx + d[0] / n * k, fy + d[1] / n * k)
    bend = [
        (
            (1 - t) ** 2 * a[0] + 2 * t * (1 - t) * fx + t * t * c[0],
            (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * fy + t * t * c[1],
        )
        for t in (i / 8 for i in range(9))
    ]
    half = [(bx, by), (cx, cy), (tx, ty), *bend[::-1]]
    pts = half + [(-x, y) for x, y in half[::-1]]
    if not inset:
        return pts
    out = []
    for i, p in enumerate(pts):  # offset inwards, corner by corner
        q, r = pts[i - 1], pts[(i + 1) % len(pts)]
        e = [((b[0] - a[0]), (b[1] - a[1])) for a, b in ((q, p), (p, r))]
        nn = [(-v / (u * u + v * v) ** 0.5, u / (u * u + v * v) ** 0.5) for u, v in e]
        s = 1 + nn[0][0] * nn[1][0] + nn[0][1] * nn[1][1]
        out.append((p[0] - inset * (nn[0][0] + nn[1][0]) / s, p[1] - inset * (nn[0][1] + nn[1][1]) / s))
    return out


def table(m):
    t = lay.TABLE
    out = [
        geo.prism("table_edge", plan(0.3), "z", t - lay.THICK, t - 1.9, m["p7_white"], 1.0, 1),
        geo.prism("table_line", plan(0.1), "z", t - 1.9, t - 1.1, m["p7_core"]),
    ]
    out.append(geo.prism("table_top", plan(), "z", t - 1.1, t, m["p7_white"]))
    # black frame below, carried by two arms from the middle bay
    out.append(geo.prism("table_frame", plan(42), "z", t - lay.THICK - 22, t - lay.THICK, m["p7_black"]))
    for s in (-1, 1):
        x = s * 200
        out.append(
            geo.prism(
                "bracket",
                [(lay.FACE + 1, t - 72), (lay.FACE - 220, t - 72), (lay.FACE - 220, t - 80), (lay.FACE + 1, t - 118)],
                "x",
                x - 14,
                x + 14,
                m["p7_black"],
                1,
                1,
            )
        )
        for q in (0.3, 0.55, 0.93):  # screws in the front edge of the wing
            out.append(turned("table_screw", [(3.6, 0), (3.6, -0.6), (2.2, -1.2)], m["p7_steel"], 0, 0, 8))
            geo.move(out[-1], (s * (306 + 357 * q), -663 - 206 * q, t - 26), (0, 0, s * 30))
    return out
