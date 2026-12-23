"""The Spectravideo SV-328 opened: the upper case comes off with the keyboard in it, then the metal cover, the keyboard, the main board and
the bottom shield. Case, keys and socket faces are the closed machine's own objects (`openable.closed`). Board: sv328_board.py; places:
sv328_layout.py; pictures: sv328_inart.py; sources: sv328.sources.md, "Inside".
ESTIMATE: the bottom shield but for its springs, lengths of the screws and posts, thickness of the keyboard, ribs under the lid."""

import math

import geo
import keyboard as keys_
import openable as op
import pipeline as pl
from bits import Kit
from commodore import swatch
from machines import place
from machines import sv328_board as pcb
from machines import sv328_case as case
from machines import sv328_inart as pictures
from machines import sv328_keys as kb
from machines import sv328_layout as lay

try:
    import bpy
    from mathutils import Matrix, Vector
except ImportError:
    bpy = Matrix = Vector = None

POSTS_FRONT = [(-184.0, 12.0, 5.4), (1.0, 12.0, 5.4), (184.0, 12.0, 5.4)]  # x, y, radius
POSTS_REAR = [(184.3, 204.0, 5.4), (-184.3, 204.0, 5.4), (-74.6, 204.2, 5.2)]
POST_MID = (146.5, 159.8, 4.5)  # through the oval hole of the board; no screw was seen under it
TOP_FRONT, TOP_REAR = 24.6, 34.0  # where the posts of the two halves meet
SHIELD_Z = 5.0
BED = (-0.5, -57.6)  # middle of the keyboard in its own frame
KB_LOW = -6.6  # underside of its board there


def open_art(a):
    return pictures.artwork(a)


def stem(o):
    return o.name.split(".")[0]


def take(obs, *names):
    """Remove the objects with these names from the list and return them."""
    out = [o for o in obs if stem(o) in names]
    obs[:] = [o for o in obs if o not in out]
    return out


def drop(obs, *names):
    for o in take(obs, *names):
        bpy.data.objects.remove(o)


def materials(a):
    keep = {n: bpy.data.materials[n] for n in ("case", "void", "plate")}
    sheet = {n: pl.material(n, "#ffffff", r, q, tex=f"{a}/{f}.png") for n, r, q, f in (
        ("board", 0.4, 0, "sv328_board"), ("under", 0.4, 0, "sv328_under"), ("bits", 0.46, 0, "sv328_inside"), ("tinbits", 0.36, 0.75, "sv328_inside"), ("kbback", 0.36, 0, "sv328_kbback"))}  # fmt: skip
    return keep | sheet


# --- case ---------------------------------------------------------------------------------------


def ring(x, y, r, z, n=18):
    return geo.xy([(x + r * math.cos(math.tau * i / n), y + r * math.sin(math.tau * i / n)) for i in range(n)], z)


def tube_post(m, x, y, r, z0, z1, bore=0.0):
    """Post of the base: bored from below up to `bore`, a narrow hole for the screw above that."""
    if bore:
        loops = [
            ring(x, y, 3.9, z0),
            ring(x, y, r, z0),
            ring(x, y, r, z1),
            ring(x, y, 1.7, z1),
            ring(x, y, 1.7, bore),
            ring(x, y, 3.9, bore),
        ]
        return geo.loft("post", loops, m["case"], closed=True)
    return geo.loft(
        "post",
        [ring(x, y, r, z0), ring(x, y, r, z1), ring(x, y, 1.5, z1), ring(x, y, 1.5, z1 - 6)],
        m["case"],
        False,
        True,
    )


def hanging_post(m, x, y, r, z0, z1):
    return geo.loft(
        "post",
        [ring(x, y, r + 0.4, z1), ring(x, y, r, z0), ring(x, y, 1.2, z0), ring(x, y, 1.2, z0 + 9)],
        m["case"],
        False,
        True,
    )


def lower(m, obs, plain):
    """The base with its screw holes bored through and the posts for lid and board."""
    drop(obs, "screw", "t")
    shell = next(o for o in obs if stem(o) == "lower")
    geo.cut(
        shell,
        [
            geo.cylinder("h", 3.9, -8, b, "z", None, (x, y), 18)
            for ps, b in ((POSTS_FRONT, 15.5), (POSTS_REAR, 6.0))
            for x, y, _ in ps
        ],
        m["case"],
    )
    new = [tube_post(m, x, y, r, 3.0, TOP_FRONT, 16.0) for x, y, r in POSTS_FRONT]
    for o in new:  # flush with the sloping front, a little behind its surface
        geo.cut(
            o,
            [
                geo.prism(
                    "t",
                    [(19.3, 2.0), (6.6, 21.6), (-9, 21.6), (-9, -9), (19.3, -9)],
                    "x",
                    o.data.vertices[0].co.x - 20,
                    o.data.vertices[0].co.x + 20,
                    None,
                )
            ],
        )
    new += [tube_post(m, x, y, r, 2.2, TOP_REAR, 22.0) for x, y, r in POSTS_REAR]
    new.append(tube_post(m, *POST_MID, 2.2, TOP_REAR))
    for u, v in lay.BOARD_SCREWS:
        new.append(tube_post(m, lay.X(u), lay.Y(v), 2.9, 2.2, SHIELD_Z - 0.05))
    plain(new)
    return [*obs, *new]


def upper(m, obs, plain):
    """The lid's inside: long posts, the shaft of the cartridge slot, open slots behind it, ribs along the walls."""
    shell = next(o for o in obs if stem(o) == "upper")
    geo.cut(
        shell, [geo.box("t", (78.0, 27.6, 8.0), (96.25, 200.2, 54.6), None, 0)], m["case"]
    )  # frees the slots from below
    new = [geo.box("rib", (1.6, 28.4, 3.0), (96.25, 200.2, 60.2), m["case"], 0)]
    new += [hanging_post(m, x, y, r - 1.2, TOP_FRONT + 0.1, case.deck(y) - 2.0) for x, y, r in POSTS_FRONT]
    new += [
        hanging_post(m, x, y, r - 1.0, TOP_REAR + 0.1, 67.0 if y > 190 else 59.5) for x, y, r in (*POSTS_REAR, POST_MID)
    ]
    x0, x1, y0, y1, z0, z1 = 57.0, 137.2, 155.6, 183.0, 27.0, 59.6
    for x in (x0, x1):
        new.append(geo.box("wall", (1.8, y1 - y0, z1 - z0), (x, (y0 + y1) / 2, z0), m["case"], 0))
    new.append(geo.box("wall", (x1 - x0, 1.8, z1 - z0), ((x0 + x1) / 2, y1 - 0.9, z0), m["case"], 0))
    new.append(geo.box("wall", (x1 - x0, 1.6, 9.0), ((x0 + x1) / 2, y0 + 0.8, 50.6), m["case"], 0))
    for x in (-150, -8, 132):  # pairs of ribs on the rear wall
        for d in (-1.6, 1.6):
            new.append(geo.box("rib", (1.0, 2.6, 12.0), (x + d, 214.6, 41.0), m["case"], 0))
    for x in (-202.0, 202.0):
        for y in (60, 118):
            for d in (-1.6, 1.6):
                new.append(geo.box("rib", (2.2, 1.0, 6.0), (x, y + d, 35.2), m["case"], 0))
    a = case.on_slope(0, kb.S0, -kb.DEPTH)
    frame = []
    for x, y in frame_screws():  # short posts over the holes of the keyboard's frame
        frame.append(geo.cylinder("post", 2.6, -0.02, 2.75, "z", m["case"], (x, y), 14))
    for o in frame:
        keys_.tilt_onto(o, case.ANGLE, a.y, a.z)
    plain(new + frame)
    return [*obs, *new, *frame]


def case_screws(m, uv):
    k = Kit(uv)
    for ps, z, ln in ((POSTS_FRONT, 16.0, 15.0), (POSTS_REAR, 22.0, 19.0)):
        for x, y, _ in ps:
            k.at(x, y, z, 0, 180).tube([(2.9, 0.02), (2.8, 1.0), (1.8, 1.9)], "steel", "z", 14)
            for w, d in ((3.0, 0.6), (0.6, 3.0)):
                k.box(w, d, 0.03, "void", z=1.9)
            k.at(x, y, z).tube(
                [(1.5 if i % 2 else 1.15, i * (ln - 1) / 17) for i in range(17)] + [(0.3, ln)], "steel", "z", 8
            )
    return [k.make("bits_casescrews", m["tinbits"])]


# --- keyboard, in its own frame: origin at the rear edge of the first row, y negative towards the front, z square to the slope -----------


def from_photo(px, py):
    """Place on the keyboard's board for a point of the photo from below."""
    w, h = lay.KB_PX
    return BED[0] + (0.5 - px / w) * lay.KB_W, BED[1] + 1.6 + lay.KB_D / 2 - py / h * lay.KB_D


def frame_screws():
    """Screws that hold the frame to the lid, from the same photo (the wide view, 1950 pixels for 405 mm)."""
    out = []
    for px, side in lay.FRAME_SCREWS:
        if isinstance(side, str):
            out.append((BED[0] + (970 - px) / 4.62, BED[1] + (65.6 if side == "r" else -65.6)))
        else:
            out.append((BED[0] + math.copysign(193.0, 970 - px), BED[1] - 12.0))
    return out


def keyboard_frame(m, uv):
    w, d = lay.KB_FRAME
    cx, cy = BED
    x0, x1, y0, y1, n = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2, 8.8
    mid = (1.0 - 10.0, 1.0 + 10.0)  # the posts of the case need room at the corners and in the middle
    pts = [
        (x0, y0 + n),
        (x0 + 20, y0 + n),
        (x0 + 20, y0),
        (mid[0], y0),
        (mid[0], y0 + n),
        (mid[1], y0 + n),
        (mid[1], y0),
        (x1 - 20, y0),
        (x1 - 20, y0 + n),
        (x1, y0 + n),
        (x1, y1),
        (x0, y1),
    ]
    ob = geo.prism("bits_frame", pts, "z", -3.2, -0.05, m["bits"])
    at = pl.layer(ob.data, "art").data
    for q in at:
        q.uv = uv["kbframe"]
    for f in ob.data.polygons:
        f.use_smooth = False
    return ob


def keyboard_board(m, uv):
    w, d = lay.KB_W, lay.KB_D
    cx, cy = BED[0], BED[1] + 1.6
    ob = geo.box("bits_kbboard", (w, d, 1.6), (cx, cy, KB_LOW), m["bits"], 0)
    ob.data.materials.append(m["kbback"])
    at = pl.layer(ob.data, "art").data
    for f in ob.data.polygons:
        f.use_smooth = False
        f.material_index = 1 if f.normal.z < -0.5 else 0
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            at[li].uv = (0.5 - (c.x - cx) / w, 0.5 + (c.y - cy) / d) if f.material_index else uv["pcbedge"]
    return ob


def keyboard_works(m, uv, rects):
    """Switch bodies between frame and board, screws, the lamps behind their red tape."""
    k = Kit(uv, rects)
    cx, cy = BED
    k.at(cx, cy + 1.6, 0).box(lay.KB_W - 6, lay.KB_D - 6, 1.9, "kbframe", z=-5.05)
    for px, py in lay.KB_SCREWS:
        k.at(*from_photo(px, py), KB_LOW, 0, 180).tube([(1.7, 0), (1.6, 0.5), (0.9, 0.95)], "steel", "z", 10)
    x0, x1, y0, y1 = lay.RED_TAPE
    (a, b), (c, d) = from_photo(x0, y0), from_photo(x1, y1)
    k.at((a + c) / 2, (b + d) / 2, KB_LOW, 0, 180).box(abs(a - c) - 0.4, abs(b - d) - 0.4, 0.15, "redtape")
    for py in (540, 650):
        k.at(*from_photo(2222, py), KB_LOW, 0, 180).tube([(2.6, 0.1), (2.4, 0.9), (1.4, 1.5)], "red", "z", 12)
    return k.make("bits_kbworks", m["bits"])


def frame_screw_heads(m, uv):
    k = Kit(uv)
    for x, y in frame_screws():
        k.at(x, y, -3.2, 0, 180).tube([(2.4, 0.02), (2.3, 0.9), (1.5, 1.7)], "steel", "z", 12)
        for w, d in ((2.4, 0.5), (0.5, 2.4)):
            k.box(w, d, 0.03, "void", z=1.7)
        k.at(x, y, -3.2).tube([(1.2 if i % 2 else 0.95, i * 0.6) for i in range(10)] + [(0.3, 5.7)], "steel", "z", 8)
    return k.make("bits_kbscrews", m["tinbits"])


def lead(m, uv, rects):
    """The keyboard's flat lead: soldered to its board, one loop at the front of the case, down into the main board."""
    k = Kit(uv, rects)
    u0, v0, u1, v1 = rects["film"][0]
    vm = (v0 + v1) / 2
    a = case.on_slope(0, kb.S0, -kb.DEPTH)
    turn = Matrix.Translation((0, a.y, a.z)) @ Matrix.Rotation(math.radians(case.ANGLE), 4, "X")

    def seat(py, off):
        x, y = from_photo(0, py)
        p = turn @ Vector((0, y, KB_LOW - off))
        return p.y, p.z

    xa, xb = from_photo(lay.RIBBON[1], 0)[0], from_photo(lay.RIBBON[0], 0)[0]
    ha, hb = lay.X(2895), lay.X(3525)
    end = lay.Y(1580)
    way = [
        (*seat(600, 0.15), 0),
        (*seat(650, 0.5), 0),
        (*seat(700, 1.1), 0.04),
        (25.0, 25.2, 0.12),
        (23.2, 23.4, 0.2),
        (23.4, 21.0, 0.3),
        (26.0, 18.8, 0.42),
        (33.0, 17.6, 0.6),
        (42.0, 17.3, 0.8),
        (49.0, 16.6, 0.92),
        (end - 0.8, 14.4, 1),
        (end, lay.ZB + 0.3, 1),
    ]

    def at(i, side):
        y, z, t = way[i]
        return Vector(((xa if side else xb) * (1 - t) + (ha if side else hb) * t, y, z))

    for off in (0.0, 0.22):
        for i in range(len(way) - 1):
            p, q = at(i, 0), at(i + 1, 0)
            nn = Vector((0, q.z - p.z, -(q.y - p.y))).normalized() * off
            pts = [at(i, 0) + nn, at(i, 1) + nn, at(i + 1, 1) + nn, at(i + 1, 0) + nn]
            uvs = [(u0, vm), (u1, vm), (u1, vm), (u0, vm)]
            if not off:
                pts, uvs = pts[::-1], uvs[::-1]
            j = k._add(pts)
            k.poly([j, j + 1, j + 2, j + 3], uvs)
    return k.make("bits_lead", m["bits"])


def keyboard(m, uv, rects, obs):
    drop(obs, "keybed")
    a = case.on_slope(0, kb.S0, -kb.DEPTH)
    new = [keyboard_frame(m, uv), keyboard_board(m, uv), keyboard_works(m, uv, rects)]
    for o in new:
        keys_.tilt_onto(o, case.ANGLE, a.y, a.z)
    return [*obs, *new, lead(m, uv, rects)]


# --- shields ----------------------------------------------------------------------------------------


def sheet(name, pts, z0, z1, cutters, m, uv, rects):
    u0, v0, u1, v1 = rects["plate"][0]

    def at(x, y):
        return u0 + (u1 - u0) * (x + 190) / 380, v0 + (v1 - v0) * (y - 25) / 190

    return pcb.slab(name, pts, z0, z1, cutters, at, m, "tinbits", "tinbits", uv["tinplate"])


def metal_cover(m, uv, rects):
    """Tinplate over the whole board, open round the cartridge connector, the big capacitors and the keyboard's lead."""
    t, z = 0.6, lay.LID_Z
    pts = [(-167, 30.6), (101, 30.6), (101, 63), (179.4, 63), (179.4, 43), (183, 43), (183, 166), (181.0, 166), (181.0, 194), (175, 194), (175, 209), (161, 209), (161, 145), (49, 145), (49, 187.6),
           (136, 187.6), (136, 209), (33.4, 209), (33.4, 194), (-61, 194), (-61, 209), (-67.4, 209), (-67.4, 197), (-70, 193.6), (-74.6, 192.4), (-79.4, 193.6), (-82, 197), (-82, 209), (-147.6, 209), (-147.6, 194.5),
           (-170, 194.5), (-170, 179), (-183, 179), (-183, 43), (-167, 43)]  # fmt: skip
    h = pcb.drill
    small = [h(-51 - 10.0 * i, y, 1.7, 10) for i in range(12) for y in (73.4, 82.6, 92.0)]
    slots = [h(56 + 8.2 * i, y, 1.6, 10) for i in range(8) for y in (194.2, 202.4)]
    big = [
        h(-173.6, 51.4, 4.7, 20),
        h(-113.8, 152.4, 4.0, 18),
        h(-128, 109, 1.7),
        h(-128.9, 166.4, 1.7),
        h(lay.X(2266), 197, 1.7),
        h(lay.X(3150), 197, 1.7),
    ]
    out = [sheet("bits_cover", pts, z - t, z, [small + slots + big], m, uv, rects)]
    k = Kit(uv, rects)
    for x0, x1, y in (
        (-167, -118, 30.9),
        (-99, -82, 30.9),
        (-64, 21, 30.9),
        (38, 57, 30.9),
        (74, 101, 30.9),
    ):  # folded edges
        k.at((x0 + x1) / 2, y, 0).box(x1 - x0, t, z - t - 11.4, "tinplate", z=11.4, floor=True)
    k.at(-182.7, 111, 0).box(t, 136, z - t - 11.4, "tinplate", z=11.4, floor=True)
    for x, y in ((-128, 109), (-128.9, 166.4)):  # pressed dimples
        k.at(x, y, z).tube([(6.4, 0.0), (5.8, 0.35), (4.6, 0.35), (3.4, 0.05)], "tinplate", "z", 24)
        k.tube([(1.7, 0.06), (1.7, 0.08)], "void", "z", 12)
    for x, y in ((lay.X(2266) + 3.4, 199.4), (lay.X(3150) + 3.2, 199.0)):  # lacquer on the screws
        k.at(x, y, z).tube([(3.6, 0.02), (3.0, 0.16)], "lacquer", "z", 11)
    # black tape round the opening for the keyboard's lead
    k.at(97.4, 55.4, z).box(13.0, 49.6, 0.14, "tape")
    k.at(140, 65.6, z).box(60.0, 6.2, 0.14, "tape")
    k.at(97.4, 30.2, z - 9).box(13.0, 0.3, 9.1, "tape", floor=True)
    return [*out, k.make("bits_coveredges", m["tinbits"])]


def cover_screws(m, uv):
    k = Kit(uv)
    for u in (2266, 3150):
        k.at(lay.X(u), 197, lay.LID_Z).tube([(3.0, 0.02), (2.9, 1.3), (1.9, 2.2)], "steel", "z", 14)
        k.box(3.0, 0.6, 0.03, "void", z=2.2)
        k.box(0.6, 3.0, 0.03, "void", z=2.2)
        k.tube([(1.3 if j % 2 else 1.05, -6.6 + j * 0.6) for j in range(11)] + [(1.3, 0.02)], "steel", "z", 8)
    return [k.make("bits_coverscrews", m["tinbits"])]


def bottom_shield(m, uv, rects, lugs):
    """Tinplate under the board: rows of round holes as they show through the floor's slots, spring clips along the front."""
    z, t = SHIELD_Z, 0.5
    pts = [
        (-181, 31.2),
        (180.6, 31.2),
        (180.6, 194),
        (172, 194),
        (172, 206),
        (36, 206),
        (36, 198),
        (17, 198),
        (17, 204),
        (-50, 204),
        (-50, 198),
        (-62, 198),
        (-62, 194),
        (-102, 194),
        (-102, 198),
        (-168, 198),
        (-181, 194),
    ]
    skip = [(lay.X(u), lay.Y(v), 7.5) for u, v in lay.BOARD_SCREWS] + [(POST_MID[0], POST_MID[1], 15.0)]
    rows = []
    for x0, x1, y0, y1 in ((52, 138, 178, 202), (37, 138, 134, 158), (-128, -50, 104, 127), (-128, -50, 149, 172)):
        n = round((x1 - x0) / 9.4)
        rows += [(x0 + (x1 - x0) * i / n, y) for i in range(n + 1) for y in (y0 + 2, (y0 + y1) / 2, y1 - 2)]
    rows = [p for p in rows if all(math.dist(p, q[:2]) > q[2] for q in skip)]
    u, v, w, h = lay.POST_HOLE
    oval = geo.prism("h", geo.rrect(w / 10, h / 10, h / 20 - 0.05, 6, lay.X(u), lay.Y(v)), "z", 0, 20, None)
    cuts = (
        [pcb.drill(x, y, 2.1, 10) for x, y in rows] + [pcb.drill(x, y, 1.8, 14) for x, y, r in skip if r < 9] + [oval]
    )
    out = [sheet("bits_shield", pts, z, z + t, [cuts], m, uv, rects)]
    k = Kit(uv, rects)
    for u, v in lay.BOARD_SCREWS:  # spacers under the board
        k.at(lay.X(u), lay.Y(v), z + t).tube([(2.9, 0), (2.9, lay.Z0 - z - t - 0.05)], "steel", "z", 14)
    for x0, x1 in lay.CLIPS:
        w = x1 - x0
        k.at((x0 + x1) / 2, 30.2, 0).box(w, 0.6, 13.0, "spring", z=z, floor=True)
        k.box(w, 3.4, 0.5, "spring", y=-1.4, z=z + 12.8, floor=True)
        k.box(w, 2.0, 0.5, "tinplate", y=0.6, z=z, floor=True)
    return [*out, k.make("bits_clips", m["tinbits"]), *lugs]


# --- the whole ---------------------------------------------------------------------------------------


def closed_parts(a, arts):
    from machines import sv328 as machine

    return op.closed(machine.build(a, arts), "system", "keys"), machine.AT_PC


def turned(v, deg):
    """Vector turned about the x axis, as a part that has been hinged by `deg`."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return v[0], v[1] * c - v[2] * s, v[1] * s + v[2] * c


def open_kit(a, arts):
    c, home = closed_parts(a, arts)
    away = tuple(-q for q in home)
    m = materials(a)
    uv, rects = {k: tuple(v) for k, v in arts["in_uv"].items()}, arts["in"]

    def plain(obs):
        swatch(obs, arts["swatch"], m["plate"])

    base, top, keys = (place(c[n], away) for n in ("system", "panel_top", "panel_keys"))
    # the board of the closed model stands in for the real one, 3.6 mm too high at the expansion connector
    ways = take(base, "way")
    din = take(base, "dinblock", "dinring", "dinface", "key", "tab") + [
        o for o in ways if o.data.vertices[0].co.x < -140
    ]
    for o in ways:
        if o not in din:
            bpy.data.objects.remove(o)
    drop(base, "edge", "board", "cassette", "resist")
    faces = take(base, "shroud", "pin", "rocker", "dot")
    face = take(base, "bracket", "rivet", "rivethole")
    lugs = take(base, "lug")
    low = [o for o in lugs if o.data.vertices[0].co.z < 9]
    ic = pcb.chips(m, uv, rects)
    logic = ic.pop("")
    obs = {
        "base": lower(m, base, plain), "screws_case": case_screws(m, uv), "panel_top": upper(m, top, plain), "keyboard": keyboard(m, uv, rects, keys),
        "cover": metal_cover(m, uv, rects), "screws_cover": cover_screws(m, uv), "screws_board": pcb.board_screws(m, uv),
        "mainboard": [pcb.board(m, uv), pcb.small_parts(m, uv, rects), *logic, *pcb.bridge(m, uv, rects, face + [o for o in lugs if o not in low])],
        "shield": bottom_shield(m, uv, rects, low), "heat_sink": pcb.heat_sink(m, uv, rects), "port_cartridge": pcb.cartridge(m, uv, rects),
        "connectors": pcb.side_sockets(m, uv, rects, faces), "port_av": pcb.av_socket(m, uv, din), **ic,
    }  # fmt: skip
    heads = [frame_screw_heads(m, uv)]
    p0 = case.on_slope(0, kb.S0, -kb.DEPTH)
    keys_.tilt_onto(heads[0], case.ANGLE, p0.y, p0.z)
    obs["screws_keyboard"] = heads
    for g in obs.values():
        place(g, home)

    P, go = op.Part, op.move
    hx, hy, hz = home
    pivot, side = (hx, hy + 200, hz + 36), (1, 0, 0)
    tip = [go(2, (0, 0, 78), (0, 0.45)), go(2, (0, 40, -54), (0.5, 1)), op.hinge(2, pivot, side, -80, (0.4, 1))]
    n = (0, math.sin(math.radians(case.ANGLE)), -math.cos(math.radians(case.ANGLE)))  # square out of the lid
    out = turned(tuple(q * 46 for q in n), -80)
    back = turned(tuple(q * 24 for q in n), -80)
    aside = [
        go(4, out, (0.15, 0.45)),
        go(4, (430, 60, 0), (0.45, 0.9)),
        op.hinge(4, pivot, side, 118, (0.55, 1)),
        go(4, (0, -60, 20), (0.6, 1)),
    ]
    free = [go(6, (-6.15, -4.0, 0), (0, 0.2)), go(6, (0, 0, 130), (0.24, 1)), go(6, (6.15, 4.0, 0), (0.7, 1))]

    def up(z, a=0.0, b=1.0):
        return [go(8, (0, 0, z), (a, b))]

    M = "mainboard"
    parts = [
        P("base", "Base", obs["base"], ao=(1024, 1024), note="The hollow posts guide the case screws and hold the board."),
        P("screws_case", "Case screws", obs["screws_case"], [go(1, (0, 0, -52), (0.4, 1))], note="Three in the sloping front, three deep in holes under the rear."),
        P("panel_top", "Upper case", obs["panel_top"], tip, ao=(2048, 1024), note="The square shaft guides a game cartridge down to its connector on the board."),
        P("keyboard", "Keyboard", obs["keyboard"], [*tip, *aside], ao=(2048, 1024), planar=("key",), note="Full-travel keys with a number pad; a clear flat lead joins its board to the main board."),
        P("screws_keyboard", "Keyboard screws", obs["screws_keyboard"], [*tip, go(4, back, (0, 0.3)), go(4, tuple(q * 1.6 for q in back), (0.3, 0.5))], note="They hold the keyboard to the inside of the upper case."),
        P("cover", "Metal cover", obs["cover"], [go(3, (0, 0, 90), (0.1, 0.5)), go(3, (-412, 0, 0), (0.42, 0.86)), go(3, (0, 0, -150), (0.72, 1))], ao=(1024, 512), note="Tinplate over the whole board keeps radio interference in."),
        P("screws_cover", "Cover screws", obs["screws_cover"], [go(3, (0, 0, 30), (0, 0.12)), go(3, (0, 0, 90), (0.1, 0.5)), go(3, (-412, 0, 0), (0.42, 0.86)), go(3, (0, 0, -150), (0.72, 1))], note="They are sealed with red lacquer."),
        P(M, "Main board", obs[M], free, ao=(2048, 1024), note="The white print says 318-01, the number of the smaller sister model; the copper says 328-01."),
        P("screws_board", "Board screws", obs["screws_board"], [go(5, (0, 0, 34))], M),
        P("shield", "Bottom shield", obs["shield"], [*free, go(7, (0, 0, -66))], ao=(1024, 512), note="Spring clips along its front edge hold it to the board."),
        P("ic_cpu", "Z80A processor", obs["ic_cpu"], up(34, 0, 0.8), M, note="It runs at 3.58 MHz."),
        P("ic_vdp", "Video chip with its heat sink", obs["ic_vdp"], up(34, 0.05, 0.85), M, note="A Texas Instruments chip of the TMS9918 family under an aluminium bar; it makes the picture and has 16 KB of memory of its own."),
        P("ic_sound", "AY-3-8910 sound chip", obs["ic_sound"], up(34, 0.1, 0.9), M, note="Three voices and a noise generator."),
        P("ic_ppi", "8255 port chip", obs["ic_ppi"], up(34, 0.15, 0.95), M, note="Reads the keyboard."),
        P("rom", "32 KB ROM", obs["rom"], up(26, 0.05, 0.9), M, note="Two chips of 16 KB with Microsoft BASIC."),
        P("ram_main", "64 KB RAM", obs["ram_main"], up(24, 0.1, 0.9), M, note="Eight chips of 64 kilobits."),
        P("ram_video", "16 KB video RAM", obs["ram_video"], up(24, 0.15, 1), M, note="Eight older chips of 16 kilobits that only the video chip can reach. 64 + 16 makes the 80K on the sticker."),
        P("heat_sink", "Heat sink with voltage regulators", obs["heat_sink"], up(56, 0, 0.8), M, note="The round metal can makes 5 volts, the small one beside it 12 volts."),
        P("port_cartridge", "Cartridge connector", obs["port_cartridge"], up(30, 0.1, 0.9), M, note="It sits upright under the door in the lid."),
        P("connectors", "Joystick sockets, switch and power socket", obs["connectors"], [go(8, (26, 0, 0), (0, 0.6)), go(8, (0, 0, 14), (0.3, 1))], M),
        P("port_av", "Television socket", obs["port_av"], [go(8, (0, 0, 28), (0, 0.8))], M, note="A lead runs from here to the modulator box."),
    ]  # fmt: skip
    return {
        "parts": parts,
        "steps": lay.STEPS,
        "replaces": ["system", "keys"],
        "at": (0, 0, 0),
        "motions": [go(1, (0, 0, 60), (0, 0.4))],
    }
