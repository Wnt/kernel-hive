"""The works of the Nokia 9300: boards, flexible boards, shields, displays, battery and cards, in the frame of the closed phone.
Places: nokia9300_inlay.py; pictures: nokia9300_inart.py; sources: nokia9300.sources.md, "Inside".
Heights of the sockets, some chips, the infrared module and the microphone: part list of the manual (nokia9300.sources.md).
ESTIMATE: the other heights inside the case; they are stacked to fill the 21 mm of the closed phone."""

import math

import geo
import pipeline as pl
from bits import Kit
from machines import nokia9300_inart as pictures
from machines import nokia9300_inlay as inl
from machines import nokia9300_layout as lay
from machines.nokia9300_body import ring

FLOOR = 7.25  # underside of the shield, over the battery and the board
SHEET = 8.15  # top of the sheet with the key switches


class Bench(Kit):
    """A Kit whose boxes can be chained."""

    def box(self, *a, **q):
        super().box(*a, **q)
        return self


class Works:
    """The atlas and its materials: `m` flat plastic and boards, `metal` the same picture on bright metal."""

    def __init__(self, a, arts):
        path = f"{a}/nokia9300_inside.png"
        self.m = pl.material("inside", "#ffffff", 0.58, 0, tex=path)
        self.metal = pl.material("insidemetal", "#ffffff", 0.36, 0.72, tex=path)
        self.steel = pl.material("cardsteel", "#8f8e89", 0.42, 0.75)
        self.clear = pl.material("clear_pane", "#ffffff", 0.08, 0, tex=f"{a}/nokia9300_pane.png", blend=True)
        self.uv = {k: tuple(v) for k, v in arts["in_uv"].items()}
        self.rects = arts["in"]

    def kit(self):
        return Bench(self.uv, self.rects)

    def at(self, sheet, x, y):
        """Place of the atlas that shows the point x, y of the phone."""
        u0, v0, u1, v1 = self.rects[sheet][0]
        if sheet == "S":
            p, q = inl.shield_px(x, y)
            p, q = p / inl.BW, q / inl.BH
        elif sheet == "C":
            p, q = inl.card_px(x, y)
            p, q = p / inl.BW, q / inl.BH
        elif sheet == "can":
            p, q = inl.shield_px(x, y)
            p, q = (p - 350) / 960, (q - 610) / 456
        else:
            p, q = (x - pictures.PX0) / pictures.PW, (pictures.PY1 - y) / pictures.PH
        p, q = (min(max(c, 0.001), 0.999) for c in (p, q))
        return u0 + (u1 - u0) * p, v1 - (v1 - v0) * q

    def dress(self, ob, side, top=None, bottom=None, metal=False, low=0.7):
        """Colour of an object: the sheets `top` and `bottom` on what looks up and down, the patch `side` elsewhere."""
        me = ob.data
        me.materials.clear()
        me.materials.append(self.metal if metal else self.m)
        lay_ = pl.layer(me, "art").data
        for f in me.polygons:
            f.material_index = 0
            sheet = top if f.normal.z > low else bottom if f.normal.z < -low else None
            for li in f.loop_indices:
                c = me.vertices[me.loops[li].vertex_index].co
                lay_[li].uv = self.at(sheet, c.x, c.y) if sheet else self.uv[side]
        return ob

    def slab(self, name, pts, z0, z1, side, top=None, bottom=None, holes=(), metal=False, r=0.0):
        ob = geo.prism(name, lay.ccw(list(pts)), "z", z0, z1, None, r, 2)
        for h in holes:
            geo.cut(ob, [h])
        return self.dress(ob, side, top, bottom, metal)


def hole(x, y, r, z0=-5, z1=40, n=14):
    return geo.cylinder("c", r, z0, z1, "z", None, (x, y), n)


def clip(pts, lo=-1e9, hi=1e9, axis=0):
    """The part of a polygon with lo < x < hi (or y)."""
    for lim, s in ((lo, 1), (hi, -1)):
        out = []
        for i, b in enumerate(pts):
            a = pts[i - 1]
            ia, ib = (a[axis] - lim) * s >= 0, (b[axis] - lim) * s >= 0
            if ia != ib:
                t = (lim - a[axis]) / (b[axis] - a[axis])
                out.append(tuple(a[k] + (b[k] - a[k]) * t for k in (0, 1)))
            if ib:
                out.append(tuple(b[:2]))
        pts = out
    keep = [p for i, p in enumerate(pts) if math.dist(p, pts[i - 1]) > 1e-3]
    return keep


def outline(inset, lo=-1e9, hi=1e9):
    return clip([(p.x, p.y) for p in ring(inset, 0, 5, 6)], lo, hi)


def rect(x0, y0, x1, y1, r=0.0, seg=3):
    if not r:
        return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    return geo.rrect(x1 - x0, y1 - y0, r, seg, (x0 + x1) / 2, (y0 + y1) / 2)


# --- main board ----------------------------------------------------------------------------------------------------


def brick(w, k, sheet, box, h, side):
    """Part on the board: its top is the picture of that place. Boxes are in pixels of their own side."""
    to = inl.shield_mm if sheet == "S" else inl.card_mm
    (x0, y0), (x1, y1) = to(*box[:2]), to(*box[2:])
    x0, x1, y0, y1 = min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1)
    up = 1 if sheet == "S" else -1
    z0 = inl.ZT if up > 0 else inl.ZB
    q = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    k.at()
    n = k._add([(*p, z0) for p in q] + [(*p, z0 + up * h) for p in q])
    for i in range(4):
        j = (i + 1) % 4
        f = [n + i, n + j, n + 4 + j, n + 4 + i]
        k.poly(f if up > 0 else f[::-1], side)
    top, uv = [n + 4, n + 5, n + 6, n + 7], [w.at(sheet, *p) for p in q]
    k.poly(top if up > 0 else top[::-1], uv if up > 0 else uv[::-1])


def board(w):
    pts = [inl.shield_mm(*p) for p in inl.OUTLINE]
    ob = w.slab(
        "bits_board",
        pts,
        inl.ZB,
        inl.ZT,
        "pcbedge",
        "S",
        "C",
        [hole(*inl.shield_mm(x, y), r / inl.PX) for x, y, r in inl.HOLES],
    )
    k = w.kit()
    look = {
        "chip": "chipside",
        "gloss": "black",
        "grey": "grey",
        "metal": "steel",
        "goldlid": "goldlid",
        "white": "whitecer",
        "tantal": "tantal",
    }
    tiny = {"c": "solder", "r": "solder", "w": "whitecer"}
    for sheet, big, few in (("S", inl.S_CHIPS, inl.S_SMALL), ("C", inl.C_CHIPS, inl.C_SMALL)):
        for box, h, kind, *_ in big:
            brick(w, k, sheet, box, h, look[kind])
        for box, h, kind in few:
            brick(w, k, sheet, box, h, tiny[kind[0]])
    connectors(w, k)
    return [ob, k.make("bits_parts", w.m)]


def down(k, px, py, rz=0.0):
    """Stand on the card side at a place given in pixels: +z leads away from the board, x to the earpiece end."""
    x, y = inl.card_mm(px, py)
    return k.at(x, y, inl.ZB, rz, 0, 180)


def block(k, box, h, col, top=None):
    (x0, y0), (x1, y1) = inl.card_mm(*box[:2]), inl.card_mm(*box[2:])
    k.at((x0 + x1) / 2, (y0 + y1) / 2, inl.ZB, 0, 0, 180).box(abs(x1 - x0), abs(y1 - y0), h, col, top=top)


def connectors(w, k):
    brick(w, k, "C", inl.SIM_BLOCK, 0.95, "plastic")
    for q in inl.SIM_SPRINGS:
        down(k, *q).tube([(0.75, 0.95), (0.7, 1.85), (0.3, 2.2)], "gold", "z", 10)
    # battery contacts: three tapered springs that look out over the edge into the well
    x0, y0, x1, y1 = inl.BATTERY_BLOCK
    brick(w, k, "C", (x0, y0, x1, y1), 1.75, "plastic")
    k.at()
    for px in inl.BATTERY_SPRINGS:
        x, y = inl.card_mm(px, y0)
        n = k._add(
            [
                (x, y - 0.7, 5.1),
                (x, y + 0.7, 5.1),
                (x + 1.25, y + 0.3, 4.85),
                (x + 1.25, y - 0.3, 4.85),
                (x, y - 0.7, 4.3),
                (x, y + 0.7, 4.3),
                (x + 1.25, y + 0.3, 4.5),
                (x + 1.25, y - 0.3, 4.5),
            ]
        )
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 4, 7, 3), (1, 2, 6, 5), (3, 7, 6, 2)):
            k.poly([n + i for i in f], "gold")
    # memory card contacts: six bows beside a black block
    x0, y0, x1, y1 = inl.MMC_BLOCK
    brick(w, k, "C", (440, y0, x1, y1), 1.35, "plastic")
    for y in inl.MMC_SPRINGS:
        block(k, (x0 + 4, y - 25, 440, y + 25), 0.3, "gold")
        block(k, (x0 + 24, y - 15, 446, y + 15), 1.8, "gold")
    for y in range(int(y0) + 77, int(y1), 77):
        block(k, (x0, y - 6, 440, y + 6), 0.9, "plastic")
    # sockets of the two flexible boards: ivory body, dark bar that locks the lead
    for x0, y0, x1, y1 in (inl.FLEX_LID, inl.FLEX_KEYS):
        mid = x0 + (x1 - x0) * 0.56
        block(k, (x0, y0, mid, y1), 1.1, "ivory")
        block(k, (mid, y0 + 10, x1 - 16, y1 - 10), 0.55, "lcdback")
        block(k, (x1 - 38, y0 + 4, x1 - 6, y1 - 4), 1.0, "chip")
        for y in (y0 + 10, y1 - 10):
            block(k, (mid, y - 10, x1, y + 10), 0.9, "ivory")
    # coil, backup cell under its strap, aerial socket, screw boss, contact ring of the microphone
    down(k, *inl.COIL).tube([(1.9, 0), (2.02, 0.4), (2.02, 1.1), (1.7, 1.25), (1.0, 1.25), (0.9, 1.1)], "bead", "z", 8)
    down(k, *inl.CELL).tube([(2.3, 0), (2.38, 0.2), (2.38, 0.9), (2.0, 1.2)], "steel", "z", 20)
    block(k, (210, 398, 300, 560), 1.38, "plate")
    block(k, (225, 385, 312, 412), 0.7, "steel")
    down(k, *inl.RF_SOCKET).box(3.2, 2.9, 0.35, "whitecer").tube(
        [(1.05, 0.3), (1.05, 0.9), (0.85, 0.95), (0.8, 0.5), (0.3, 0.5), (0.25, 0.85)], "gold", "z", 14
    )
    down(k, *inl.RINGS[1][:2]).tube([(0.7, 0), (0.7, 0.35)], "steel", "z", 12)


def can(w):
    """Folded lid of brass-coloured sheet with its rows of holes; hollow."""
    pts = lay.ccw([inl.shield_mm(*p) for p in inl.CAN])
    z0, z1 = inl.ZT + 0.03, inl.ZT + 1.02
    ob = geo.loft("can", [geo.xy(pts, z0), geo.xy(pts, z1 - 0.15), geo.xy(lay.inset(pts, 0.15), z1)], None)
    geo.cut(ob, [geo.prism("c", lay.inset(pts, 0.14), "z", z0 - 1, z1 - 0.12, None)])
    return [w.dress(ob, "canside", "can", None, True)]


def rib(k, path, width, z0, z1, col):
    for a, b in zip(path, path[1:], strict=False):
        n = math.dist(a, b)
        k.at((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
        k.box(n + width, width, z1 - z0, col, z=z0, floor=True)


def gasket(w):
    """Conductive seal that lies on the ground strips: a string of small lugs."""
    k = w.kit()
    for path in inl.RIBS:
        rib(k, [inl.shield_mm(*p) for p in path], 0.5, inl.ZT + 0.03, inl.ZT + 0.16, "gasket")
        for a, b in zip(path, path[1:], strict=False):
            n = max(1, int(math.dist(a, b) / 52))
            for i in range(n):
                t = (i + 0.5) / n
                x, y = inl.shield_mm(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                k.at(x, y).box(0.72, 0.72, 0.1, "gasket", z=inl.ZT + 0.16)
    return [k.make("bits_gasket", w.metal)]


def popport(w, plugs):
    """Shell of the Pop-Port behind its face; the face is the closed machine's own."""
    k = w.kit()
    k.at(-59.05, -28.25).box(7.1, 22.4, 2.9, "steel", z=6.45, floor=True)
    k.at(-54.7, -28.25).box(1.6, 22.4, 0.7, "plastic", z=inl.ZT)
    for y in (-18.4, *(-22.8 - 1.0833 * i for i in range(13))):
        k.at(-53.6, y).box(1.5, 0.6, 0.3, "gold", z=inl.ZT)
    for y in (-18.0, -38.6):
        k.at(-57.2, y).box(2.6, 0.7, 0.6, "plate", z=9.35)
    return [*plugs, k.make("bits_popport", w.metal)]


# --- shield with the key switches ---------------------------------------------------------------------------------------


def tall():
    """Pockets in the underside of the shield over the two parts that would touch it."""
    out = []
    for box, top in inl.TALL:
        (x0, y0), (x1, y1) = inl.shield_mm(*box[:2]), inl.shield_mm(*box[2:])
        size = abs(x1 - x0) + 0.5, abs(y1 - y0) + 0.5, top
        out.append(geo.box("c", size, ((x0 + x1) / 2, (y0 + y1) / 2, 0), None, 0))
    return out


def shield(w):
    x0 = -57.4
    pts = clip(outline(1.95, x0, 63.2), -52.0) + clip(outline(2.75, x0, 63.2), hi=-52.0)
    pts = sorted(pts, key=lambda p: math.atan2(p[1] - lay.CY, p[0]))
    cuts = [
        geo.box("c", (4.4, 25.4, 9), (-55.6, -28.3, 4), None, 0),
        geo.box("c", (6, 8.6, 9), (-57, -12.2, 4), None, 0),
    ]  # Pop-Port, charging socket
    plate = w.slab(
        "shieldplate",
        pts,
        FLOOR,
        7.95,
        "magnesium",
        "keys",
        "shunder",
        [*cuts, *tall(), *(hole(x, y, 0.75) for x, y in inl.CASE_SCREWS)],
    )
    k = w.kit()
    for path in inl.RIBS:
        rib(k, [inl.shield_mm(*p) for p in path], 0.6, inl.ZT + 0.3, FLOOR + 0.05, "magnesium")
    for x, y in inl.CASE_SCREWS:  # raised rings that take the heads
        k.at(x, y).tube([(1.75, FLOOR - 0.4), (1.75, 8.1), (1.55, 8.18), (0.9, 8.18)], "magnesium", "z", 14)
    # white sheet with the domes
    sheet = [(-57.0, -5.2), (-54.0, -5.0), (-53.2, -8.6), (-48.4, -8.6), (-48.0, -4.6), (-1, -4.0), (-0.6, -8.0), (3.8, -8.0), (4.2, -3.8), (30, -4.0), (46, -4.6), (46.4, -7.4), (50.4, -7.4), (50.8, -4.8), (56, -5.0), (58.6, -8.4), (60.4, -9.6), (60.4, -29.4), (59.6, -30.8), (44.4, -30.8),
             (44.4, -47.0), (30, -48.2), (4.2, -48.4), (3.8, -44.6), (-0.6, -44.6), (-1, -48.5), (-30, -48.2), (-49.4, -46.6), (-50.4, -41.6), (-52.9, -40.0), (-52.9, -16.2), (-57.0, -16.2)]  # fmt: skip
    white = w.slab("bits_sheet", sheet, 7.95, SHEET, "dome", "keys")
    for i, (x, y) in enumerate(inl.KEY_DOMES):
        if x < 60:
            k.at(x, y).tube([(1.9, SHEET - 0.05), (1.3, SHEET + 0.12), (0.4, SHEET + 0.18)], "dome", "z", 9)
    # joystick on its flexible square
    sx, sy = lay.STICK
    flex = w.slab("bits_stickflex", rect(sx - 6.6, sy - 5.8, sx + 5.4, sy + 6.4, 1.0), 7.95, 8.1, "flex", "keys")
    k.at(sx, sy).box(8.2, 8.2, 1.0, "steel", z=8.1, taper=0.1).box(7.0, 7.0, 0.5, "plate", z=9.1, taper=0.8)
    k.tube([(3.0, 9.5), (2.4, 9.9), (1.2, 10.0), (1.2, 10.5)], "steel", "z", 18)
    dish = w.slab("bits_dish", geo.rrect(8.6, 8.6, 2.3, 4, sx, sy), 10.1, 10.32, "plastic")
    for a in (-1, 1):
        for b in (-1, 1):
            k.at(sx + a * 4.2, sy + b * 2.6).box(0.7, 1.4, 0.3, "gold", z=8.1)
    # its lead to the main board: amber, round the edge of the board into the shorter socket
    amber(w, k)
    return [plate, white, flex, dish, k.make("bits_shield", w.m)]


def band(k, w, name, path, lo, hi):
    """Ribbon of the width lo..hi in x along a path of (y, z); both faces carry the picture `name`, end to end."""
    u0, v0, u1, v1 = w.rects[name][0]
    ln = [0.0]
    for a, b in zip(path, path[1:], strict=False):
        ln.append(ln[-1] + math.dist(a, b))
    for side in (0.0, 0.12):
        for i in range(len(path) - 1):
            a, b = path[i], path[i + 1]
            n = math.dist(a, b)
            oy, oz = -(b[1] - a[1]) / n * side, (b[0] - a[0]) / n * side
            q = [
                (lo, a[0] + oy, a[1] + oz),
                (hi, a[0] + oy, a[1] + oz),
                (hi, b[0] + oy, b[1] + oz),
                (lo, b[0] + oy, b[1] + oz),
            ]
            va, vb = (v1 - (v1 - v0) * t / ln[-1] for t in (ln[i], ln[i + 1]))
            t = [(u0, va), (u1, va), (u1, vb), (u0, vb)]
            if side:
                q, t = q[::-1], t[::-1]
            j = k._add(q)
            k.poly([j, j + 1, j + 2, j + 3], t)


def amber(w, k):
    x1, x0 = inl.card_mm(0, inl.FLEX_KEYS[1])[0] - 0.9, inl.card_mm(0, inl.FLEX_KEYS[3])[0] + 0.9
    k.at()
    band(k, w, "amber", [(-3.4, 7.2), (-2.25, 7.0), (-2.1, 6.6)], x0, x1)


def hinge_flex(w):
    """The flat lead that leaves the hinge tube, passes the edge of the board and ends in the long socket."""
    x1, x0 = inl.card_mm(0, inl.FLEX_LID[1])[0] - 1.0, inl.card_mm(0, inl.FLEX_LID[3])[0] + 1.0
    k = w.kit()
    k.at()
    band(k, w, "flex_end", [(-1.85, 9.3), (-1.85, 5.4), (-2.0, 4.6), (-2.6, 4.15), (-5.6, 4.15), (-7.6, 4.3)], x0, x1)
    return [k.make("bits_hingeflex", w.m)]


def screws(w, places, top, length):
    """Torx screws with the blue locking compound on their threads."""
    k = w.kit()
    for x, y in places:
        k.at(x, y, top)
        k.tube([(1.3, -0.7), (1.35, -0.2), (1.2, 0.0)], "steel", "z", 14)
        k.box(1.1, 0.42, 0.02, "void", z=0.0)
        for a in (60, 120):
            k.at(x, y, top, a).box(1.1, 0.42, 0.02, "void", z=0.0)
        k.at(x, y, top)
        n = int(length / 0.4)
        prof = [(0.25, -length)] + [
            (0.66 if i % 2 else 0.5, -length + 0.3 + i * (length - 1.0) / n, "blue" if 1 < i < n * 0.65 else "steel")
            for i in range(n + 1)
        ]
        k.tube(prof, "steel", "z", 8)
    return [k.make("bits_screws", w.metal)]


# --- end of the back cover: antenna, socket, microphone ----------------------------------------------------------------------


def antenna(w):
    """Black chamber with the loudspeaker, the green antenna foil on its back, and the thin white aerial lead."""
    x0, x1, y0, y1 = 46.8, 62.4, -44.2, -6.8
    pts = [
        (x0 + 3.6, y0),
        (x1 - 3.6, y0),
        (x1 - 3.6, y0 + 3.6),
        (x1, y0 + 3.6),
        (x1, y1 - 3.0),
        (x1 - 3.4, y1 - 3.0),
        (x1 - 3.4, y1),
        (x0 + 3.8, y1),
        (x0 + 3.8, y1 - 1.0),
        (x0, y1 - 1.0),
        (x0, y0 + 2.6),
        (x0 + 3.6, y0 + 2.6),
    ]
    body = geo.prism("antenna", lay.ccw(pts), "z", 3.0, 6.7, None, 0.3, 2)
    w.dress(body, "plastic")
    k = w.kit()
    k.at()
    e = 0.5
    k.quad(
        [(x0 + e, y0 + 4.2, 6.72), (x1 - e, y0 + 4.2, 6.72), (x1 - e, y1 - 3.4, 6.72), (x0 + e, y1 - 3.4, 6.72)],
        "ant_top",
    )
    k.quad(
        [(x0 + e, y1 - 3.4, 2.98), (x1 - e, y1 - 3.4, 2.98), (x1 - e, y0 + 4.2, 2.98), (x0 + e, y0 + 4.2, 2.98)],
        "ant_back",
    )
    # the speaker stands a little proud, with its two springs
    cx, cy = x0 + e + (x1 - x0 - 2 * e) * 0.49, y1 - 3.4 - (y1 - y0 - 7.6) * 0.64
    k.at(cx, cy).tube(
        [(5.9, 6.7), (5.9, 7.0), (5.5, 7.08), (4.4, 7.08), (4.0, 6.85), (1.4, 6.9), (0.3, 6.95)], "chip", "z", 28
    )
    for a in (-1.6, 1.6):
        k.at(cx + 3.4, cy + a).box(2.6, 0.8, 0.14, "gold", z=7.06)
    k.at(x0 + 1.4, y0 + 4.6).box(2.4, 2.4, 0.5, "steel", z=6.7).tube([(0.8, 7.0), (0.8, 7.15)], "gold", "z", 12)
    px, py = inl.card_mm(*inl.RF_SOCKET)
    path = [
        (px, py, 4.1),
        (px + 1.5, py - 2.0, 4.1),
        (0.2, -26.4, 4.3),
        (2.1, -31.0, 4.6),
        (2.15, -40.0, 4.8),
        (2.6, -43.6, 5.2),
        (4.2, -45.3, 6.3),
        (7.0, -45.45, 6.55),
        (24, -45.45, 6.55),
        (43.5, -45.45, 6.55),
        (47.0, -43.4, 6.75),
        (48.2, -39.6, 6.95),
    ]
    lead = geo.tube("lead", path, 0.42, None, 7, 4)
    w.dress(lead, "coax")
    k.at(px, py, 4.55, 0, 0, 180).tube([(1.25, 0.05), (1.25, 0.6), (1.0, 0.75)], "steel", "z", 14)
    return [body, lead, k.make("bits_antenna", w.m)]


def socket_works(w, faces):
    """The charging socket's block with its two contacts, behind the closed machine's face."""
    k = w.kit()
    k.at(-59.6, -11.8).box(3.6, 5.0, 4.0, "case", z=3.95, floor=True)
    k.at(-54.6, -11.8).box(6.6, 4.7, 2.45, "case", z=3.95, floor=True)
    for d in (-1.3, 1.3):
        k.at(-55.2, -11.8 + d).box(5.2, 1.0, 0.25, "gold", z=6.4, floor=True)
        k.at(-52.9, -11.8 + d).box(0.5, 1.0, 0.6, "gold", z=6.4, floor=True)
    return [*faces, k.make("bits_dcjack", w.m)]


MIC = (-57.0, -33.95)


def microphone(w):
    k = w.kit()
    boot = [(3.6, 1.85), (3.85, 2.15), (3.85, 4.4), (3.5, 4.75), (2.3, 4.75), (2.2, 4.4)]  # 7.7 across, 3 high
    k.at(*MIC).tube(boot, "rubber", "z", 28)
    k.tube([(2.15, 4.35), (2.15, 4.6), (1.5, 4.65), (1.4, 4.4), (0.8, 4.4), (0.7, 4.8), (0.3, 4.85)], "gold", "z", 20)
    return [k.make("bits_mic", w.m)]


# --- battery and cards --------------------------------------------------------------------------------------------------------


def battery(w):
    x0, x1, y0, y1 = 5.05, 42.0, -43.5, -2.95
    ob = geo.box("battery", (x1 - x0, y1 - y0, 5.1), ((x0 + x1) / 2, (y0 + y1) / 2, 1.95), None, 0.7, 3)
    ys = [inl.card_mm(px, 0)[1] for px in inl.BATTERY_SPRINGS]
    geo.cut(ob, [geo.box("c", (2, ys[-1] - ys[0] + 2.4, 5), (x0 - 0.1, (ys[0] + ys[-1]) / 2, 3.6), None, 0)])
    w.dress(ob, "battery")
    k = w.kit()
    e = 0.9
    a, b, c, d = x0 + e, x1 - e, y0 + e, y1 - e
    # the words run across the phone, their top at the contacts, on both faces
    k.quad([(b, c, 7.06), (b, d, 7.06), (a, d, 7.06), (a, c, 7.06)], "bat_back")
    k.quad([(b, d, 1.94), (b, c, 1.94), (a, c, 1.94), (a, d, 1.94)], "bat_front")
    for y in ys:
        k.at(x0 + 0.9, y).box(0.08, 2.0, 1.5, "gold", z=4.0)
    return [ob, k.make("bits_battery", w.m)]


def cards(w):
    k = w.kit()
    k.at()
    x0, x1, y0, y1, z0, z1 = -13.6, 1.4, -37.2, -12.2, 2.5, 3.25
    k.at((x0 + x1) / 2, (y0 + y1) / 2).box(x1 - x0, y1 - y0, z1 - z0, "sim", z=z0, floor=True)
    k.at()
    k.quad([(x0, y1, z1 + 0.02), (x0, y0, z1 + 0.02), (x1, y0, z1 + 0.02), (x1, y1, z1 + 0.02)], "sim_back")
    k.quad([(x0, y0, z0 - 0.02), (x0, y1, z0 - 0.02), (x1, y1, z0 - 0.02), (x1, y0, z0 - 0.02)], "sim_front")
    x0, x1, y0, y1, z0, z1 = -49.6, -17.6, -39.6, -15.6, 1.95, 3.2
    k.at((x0 + x1) / 2, (y0 + y1) / 2).box(x1 - x0, y1 - y0, z1 - z0, "mmc", z=z0, floor=True)
    k.at()
    k.quad([(x0, y1, z1 + 0.02), (x0, y0, z1 + 0.02), (x1, y0, z1 + 0.02), (x1, y1, z1 + 0.02)], "mmc_back")
    k.quad([(x0, y0, z0 - 0.02), (x0, y1, z0 - 0.02), (x1, y1, z0 - 0.02), (x1, y0, z0 - 0.02)], "mmc_front")
    return [k.make("bits_cards", w.m)]
