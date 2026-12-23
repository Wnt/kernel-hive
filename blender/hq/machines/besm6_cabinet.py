"""One cabinet of the BESM-6 in its own frame: welded frame, dark sheets, window with rows of cards behind sliding glass. The rear is an ESTIMATE."""

import geo
from machines import besm6_layout as lay
from machines.besm6_mesh import Sheet

HW, H, D, OPEN = lay.HW, lay.H, lay.D, lay.OPEN


def frame(m):
    """Front and rear frames in one piece each, the rails of the sides and the roof plate."""
    p = m["pale"]
    front = geo.box("frame", (lay.W, 42, H - lay.PLINTH), (0, 21, lay.PLINTH), p, 0)
    geo.cut(front, [geo.box("c", (2 * OPEN, 90, z1 - z0), (0, 21, z0), None, 0) for z0, z1 in ((lay.SILL_TOP, H - lay.TOP), (lay.LOW, lay.SILL))])
    rear = geo.box("frame", (lay.W, 34, H - lay.PLINTH), (0, D - 17, lay.PLINTH), p, 0)
    geo.cut(rear, [geo.box("c", (2 * OPEN, 90, H - lay.TOP - lay.LOW), (0, D - 17, lay.LOW), None, 0)])
    out = [geo.bevel(o, 3, 2) or o for o in (front, rear)]
    for s in (-1, 1):
        for z0, z1 in ((lay.PLINTH, 79), (1857, H)):
            out.append(geo.box("rail", (30, D - 74, z1 - z0), (s * (HW - 15), D / 2 + 4, z0), p, 1, 1))
        for y0, y1 in ((41, 55), (453, 441)):
            out.append(geo.box("stile", (30, abs(y1 - y0), 1780), (s * (HW - 15), (y0 + y1) / 2, 78), p, 0))
    out.append(geo.box("roof", (lay.W - 58, D - 74, 6), (0, D / 2 + 4, H - 8), p, 0))
    out.append(geo.box("plinth", (lay.W - 30, D - 24, lay.PLINTH + 2), (0, D / 2 + 2, 0), m["bm_black"], 0))
    return out


def sides(m):
    return [geo.box("side", (3, 388, 1782), (s * (HW - 5), 248, 77), m["grey"], 0) for s in (-1, 1)]


def fronts(m):
    """The two sheets under the desk, a dark gap between them; they end just below its underside."""
    return [geo.box("low", (OPEN - 8, 3, 528), (s * (OPEN + 6) / 2, 9, lay.LOW + 2), m["grey"], 0.8, 1) for s in (-1, 1)]


def doors(m):
    """Rear doors, ESTIMATE: sheets like those of the front, each with a turning catch."""
    out = []
    for s in (-1, 1):
        d = [geo.box("door", (OPEN - 4, 3, H - lay.TOP - lay.LOW - 4), (s * (OPEN + 1) / 2, D - 9, lay.LOW + 2), m["grey"], 0.8, 1)]
        d.append(geo.cylinder("catch", 9, D - 8, D - 3, "y", m["bm_steel"], (s * 40, 1010), 12))
        out.append(d)
    return out


def backing(m):
    f = m["bm_void"]
    out = [geo.box("fill_low", (2 * OPEN + 30, 4, lay.SILL - lay.LOW + 40), (0, 22, lay.LOW - 20), f, 0)]
    out += [geo.box("fill_side", (4, 380, 1770), (s * (HW - 12), 248, 82), f, 0) for s in (-1, 1)]
    out.append(geo.box("fill_rear", (2 * OPEN + 30, 4, H - 130), (0, D - 20, 74), f, 0))
    return out


def roof(m, flat):
    """Eight louvred openings (counted on a photo of another machine), drawn as dark slats on the plate."""
    s = Sheet(flat)
    z = H - 1.7
    for i in range(8):
        x = -490 + 140 * i
        for j in range(7):
            y = 110 + 40 * j
            s.quad([(x - 52, y, z), (x + 52, y, z), (x + 52, y + 13, z), (x - 52, y + 13, z)], "bm_void")
            s.quad([(x - 52, y + 13, z), (x + 52, y + 13, z), (x + 52, y + 24, z + 5), (x - 52, y + 24, z + 5)], "bm_pale")
    return [s.object("louvres", m["print"])]


def window(m, arts, i):
    """All that lies behind the glass: carriers with their label strips, card ends, dark room, tracks of the glass, screws."""
    flat = arts["flat"]
    s, c = Sheet(flat), Sheet(flat)
    y, b = lay.STRIP_Y, OPEN + 14
    half = lay.SLOTS * lay.PITCH / 2
    z0, z1 = lay.SILL_TOP - 14, H - lay.TOP + 12
    back = lay.CARD_BACK + 6

    def flat_quad(x0, x1, za, zb, yy, paint):
        s.quad([(x0, yy, za), (x1, yy, za), (x1, yy, zb), (x0, yy, zb)], paint)

    flat_quad(-b, b, z0, z1, back, "bm_void")
    for k in (-1, 1):  # the walls: pale as far as the strips, dark behind them
        for ya, yb, col in ((41, y + 4, "bm_pale"), (y + 4, back, "bm_void")):
            q = [(k * b, ya, z0), (k * b, yb, z0), (k * b, yb, z1), (k * b, ya, z1)]
            s.quad(q if k < 0 else q[::-1], col)
        x0, x1 = sorted((k * half, k * b))
        flat_quad(x0, x1, z0, z1, y + 3, "bm_void")
    s.quad([(-b, 41, z0), (b, 41, z0), (b, back, z0), (-b, back, z0)], "bm_void")
    s.quad([(-b, back, z1), (b, back, z1), (b, 41, z1), (-b, 41, z1)], "bm_void")
    for n, (za, zb) in enumerate(lay.STRIPS):
        top = z1 if n == 0 else zb + 2
        low = za - 2
        flat_quad(-b, b, low, top, y, "bm_pale")
        flat_quad(-half, half, za, zb, y - 0.6, arts["strips"][i][n])
        s.quad([(-b, back, low), (b, back, low), (b, y, low), (-b, y, low)], "bm_card")
        s.quad([(-b, y, top), (b, y, top), (b, back, top), (-b, back, top)], "bm_card")
    for ya in (17, 31):  # the two tracks the panes slide in
        for za, zb in ((lay.SILL_TOP, lay.SILL_TOP + 7), (H - lay.TOP - 16, H - lay.TOP)):
            flat_quad(-OPEN, OPEN, za, zb, ya, "bm_seam" if ya > 20 else "bm_pale")
    pics = {k: list(v) for k, v in arts["cards"].items()}
    for r, foot in enumerate(lay.CARD_FOOT):
        for j, kind in enumerate(lay.runs(lay.CARDS[i][r])):
            if kind == ".":  # contacts of the empty place
                x = -half + (j + 0.5) * lay.PITCH
                for dx in (-3, 3):
                    flat_quad(x + dx - 0.8, x + dx + 0.8, foot + 10, foot + lay.CARD_H - 10, back - 1, "bm_brass")
                continue
            pic = pics[kind][(j * 7 + r * 5 + i * 11 + (j * j) % 13) % len(pics[kind])]
            x0 = -half + j * lay.PITCH + 1
            x1, za, zb, f, g = x0 + lay.CARD_W, foot, foot + lay.CARD_H, lay.CARD_Y, lay.CARD_BACK
            c.quad([(x0, f, za), (x1, f, za), (x1, f, zb), (x0, f, zb)], pic)
            c.quad([(x0, g, za), (x0, f, za), (x0, f, zb), (x0, g, zb)], "bm_card")
            c.quad([(x1, f, za), (x1, g, za), (x1, g, zb), (x1, f, zb)], "bm_card")
    out = [s.object("window", m["print"])]
    d = Sheet(flat)
    axis = ((1, 0, 0), (0, 0, 1), (0, -1, 0))
    for k in range(12):
        d.dome((-561 + 102 * k, 0, 935), axis, ((5.8, 0), (4.4, 2.4), (2.2, 3.4), (0, 3.6)), "bm_dull", 10)
    for z in (1766, 1404, 1043):
        for k in (-1, 1):
            d.dome((k * 612, 0, z), axis, ((4.2, 0.2), (0, 0.2)), "bm_void")
    out.append(d.object("dots", m["print"]))
    return out, [c.object("ends", m["print"])]


def panes(mat):
    """Two sliding panes that overlap in the middle."""
    z0, z1 = lay.SILL_TOP + 1, H - lay.TOP - 1
    return [geo.face("pane", [(a, y, z0), (b, y, z0), (b, y, z1), (a, y, z1)], (0, -1, 0), mat) for a, b, y in ((-OPEN, 6, 24), (-22, OPEN, 14))]
