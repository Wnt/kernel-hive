"""Console end of the PDP-1: header with its lamps, punch panel with tape rack, tape reader, operator panel, shelf, foot."""

import itertools
import math

import geo
from machines import pdp1_art as pa
from machines import pdp1_layout as lay
from machines import pdp1_live as live

try:
    import bmesh
    import bpy
except ImportError:
    bmesh = bpy = None


def raw(name, vs, fs, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in vs], [], fs)
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(mat)
    geo.shade(ob)
    return ob


def print_quad(name, pts, uvs, mat, rect):
    """Quad with its own corners in the picture: uvs in 0..1 of `rect`, v up."""
    ob = raw(name, pts, [(0, 1, 2, 3)], mat)
    lay_ = ob.data.uv_layers.new(name="art")
    u0, v0, u1, v1 = rect
    for lp, (a, b) in zip(lay_.data, uvs, strict=True):
        lp.uv = (u0 + (u1 - u0) * a, v0 + (v1 - v0) * b)
    return ob


def frame_at(p, q):
    """Local frame of a sloping face that runs from p down to q, points (y, z): at(u, v, d) gives the point d in front of it."""
    s = math.hypot(q[0] - p[0], q[1] - p[1])
    dy, dz = (q[0] - p[0]) / s, (q[1] - p[1]) / s
    ny, nz = dz, -dy  # to the front and up
    return lambda u, v, d=0.0: (u, p[0] + dy * v + ny * d, p[1] + dz * v + nz * d)


def dome(name, at, u, v, r, mat, n=10, h=2.0):
    """Lamp lens: a low dome standing off the panel."""
    vs, fs = [], []
    rings = ((r, 0.0), (r * 0.72, h))
    for q, d in rings:
        vs += [at(u + q * math.cos(2 * math.pi * i / n), v + q * math.sin(2 * math.pi * i / n), d) for i in range(n)]
    for k in range(len(rings) - 1):
        for i in range(n):
            j = (i + 1) % n
            fs.append((k * n + i, k * n + n + i, k * n + n + j, k * n + j))
    fs.append(tuple(range((len(rings) - 1) * n + n - 1, (len(rings) - 1) * n - 1, -1)))
    ob = raw(name, vs, fs, mat)
    geo.shade(ob, math.radians(75))
    return ob


def solid(name, at, u, v, rings, mat, n, lean=(0.0, 0.0), turn=0.0, smooth=50):
    """Turned part on a panel: rings are (radius, distance); lean shifts it sideways and down per mm of distance."""
    vs, fs = [], []
    for q, d in rings:
        cu, cv = u + lean[0] * max(0, d), v + lean[1] * max(0, d)
        vs += [
            at(cu + q * math.cos(2 * math.pi * i / n + turn), cv + q * math.sin(2 * math.pi * i / n + turn), d)
            for i in range(n)
        ]
    for k in range(len(rings) - 1):
        for i in range(n):
            j = (i + 1) % n
            fs.append((k * n + i, k * n + n + i, k * n + n + j, k * n + j))
    last = (len(rings) - 1) * n
    fs.append(tuple(range(last + n - 1, last - 1, -1)))
    ob = raw(name, vs, fs, mat)
    geo.shade(ob, math.radians(smooth))
    return ob


def lens(m, at, u, v, r, name):
    """A lamp, unlit: the hall lights it by its name."""
    return live.mark(f"lamp_{name}", dome("lamp", at, u, v, r, m["pd_lamp"]))[0]


def toggle(m, at, u, v, side=None, name=None):
    """Miniature toggle switch: hexagonal nut, bushing, bat lever that points down (off), or to one `side`.
    One with a name can be thrown."""
    out = [solid("nut", at, u, v, [(4.3, 0), (4.3, 1.8), (3.7, 2.2)], m["pd_steel"], 6, turn=0.5, smooth=20)]
    out.append(solid("bush", at, u, v, [(3.0, 2), (3.0, 4.4)], m["pd_steel"], 8))
    k = 0.42 if side is None else 0.0
    out.append(
        solid(
            "bat",
            at,
            u - (side or k) * 3.6,
            v - k * 3.0,
            [(1.0, 3.6), (1.25, 9), (1.55, 13.0), (0.9, 14.0)],
            m["pd_chrome"],
            6,
            (side or 0.0, k),
        )
    )
    if name:
        live.mark(f"lever_{name}", out[-1])
    return out


def lever(m, at, u, v, text):
    """Large lever switch of the ledge, tapering lever with a red end, leaning left and up as it stands in the photos."""
    out = [solid("ring", at, u, v, [(8.2, 0), (8.2, 2.2), (6.6, 3.6), (5.2, 3.8), (4.4, 1.2)], m["pd_brass"], 16)]
    out.append(solid("ball", at, u, v, [(4.4, 1.0), (3.6, 4.6)], m["pd_black"], 12))
    lean = (-0.36, -0.22)
    out.append(solid("lev", at, u, v, [(3.0, 3), (3.5, 8), (3.9, 13), (2.1, 34), (1.9, 34.4)], m["pd_alu"], 12, lean))
    out.append(solid("tip", at, u, v, [(1.95, 34.3), (1.7, 36.2), (0.8, 37)], m["pd_red"], 10, lean))
    if text in live.LEDGE:
        live.mark(live.button(text), *out[-2:])
    return out


def operator_panel(m, arts):
    """Sheet-metal box with a bent face; every lamp and switch stands where the photos have it."""
    A, B, C = lay.A, lay.B, lay.C
    wa, wb, wc = lay.WA, lay.WB, lay.WC
    out = []
    fr = [(-wa, *A), (wa, *A), (wb, *B), (wc, *C), (-wc, *C), (-wb, *B)]
    bk = [(x, -0.6, z) for x, _, z in fr]
    n = len(fr)
    faces = (
        [(5, 2, 1, 0), (4, 3, 2, 5)]
        + [((i + 1) % n, (i + 1) % n + n, i + n, i) for i in range(n)]
        + [tuple(range(n, 2 * n))]
    )
    box = raw("opbox", fr + bk, faces, m["pd_panel"])
    bm = bmesh.new()
    bm.from_mesh(box.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(box.data)
    bm.free()
    geo.bevel(box, 0.9, 2, 12)
    out.append(box)
    # light underside: the box goes back to the wall under the ledge
    b1 = [
        (-wc + 6, C[0] + 10, C[1] - 0.4),
        (wc - 6, C[0] + 10, C[1] - 0.4),
        (wc - 6, -1, C[1] - 0.4),
        (-wc + 6, -1, C[1] - 0.4),
    ]
    b0 = [(-wc + 26, -8, 700), (wc - 26, -8, 700), (wc - 26, -1, 700), (-wc + 26, -1, 700)]
    out.append(geo.hull("under", b0, b1, m["cream"], 1.0, 1))
    top, low = frame_at(A, B), frame_at(B, C)
    s1, s2 = 242.1, 58.4
    e = 1.4
    ka = lambda x: 0.5 + x / (2 * wb)  # noqa: E731
    ia, ib, ic = wa - e - 0.2, wb - e, wc - e
    out.append(
        print_quad(
            "p_operator",
            [top(-ib, s1 - 0.5, 0.25), top(ib, s1 - 0.5, 0.25), top(ia, e, 0.25), top(-ia, e, 0.25)],
            [(ka(-ib), 0.5 / s1), (ka(ib), 0.5 / s1), (ka(ia), 1 - e / s1), (ka(-ia), 1 - e / s1)],
            m["print"],
            arts["operator"],
        )
    )
    out.append(
        print_quad(
            "p_ledge",
            [low(-ic, s2 - e, 0.25), low(ic, s2 - e, 0.25), low(ib, 0.6, 0.25), low(-ib, 0.6, 0.25)],
            [(ka(-ic), e / s2), (ka(ic), e / s2), (ka(ib), 1 - 0.6 / s2), (ka(-ib), 1 - 0.6 / s2)],
            m["print"],
            arts["ledge"],
        )
    )
    lamp = lambda x, v, name: out.append(lens(m, top, x, v, 4.55, name))  # noqa: E731
    for row, names in live.REGISTERS.items():
        for x, n in zip(lay.COL[-len(names) :], names, strict=True):
            lamp(x, lay.ROWS[row], n)
    for i, x in enumerate(lay.COL):
        if i != 1:
            out.extend(toggle(m, top, x, lay.ROWS["ad"], name=live.ADDRESS[i - 2] if i else "extend"))
        out.extend(toggle(m, top, x, lay.ROWS["tw"], name=live.WORD[i]))
    for v, n in zip(lay.MID_V, live.STATUS, strict=True):
        lamp(lay.MID_X, v, n)
    for v, n in zip((49.3, 61.6, 74.1), live.MODES, strict=True):
        lamp(123.0, v, n)
        power = n == "power"  # the only one that is on: to the left
        out.extend(toggle(m, top, 141.9, v, side=-0.42 if power else 0.42, name=None if power else n))
    for x, sense, flag in zip(lay.RIGHT_X, live.SENSE, live.FLAGS, strict=True):
        lamp(x, 105.7, sense)
        out.extend(toggle(m, top, x, 124.0, name=sense))
        lamp(x, 157.6, flag)
    for x, n in zip(lay.RIGHT_X, live.IR, strict=False):
        lamp(x, 191.4, n)
    for x, text in lay.LEDGE:
        out.extend(lever(m, low, x, lay.LEDGE_V, text))
    return out


def header(m, arts):
    y = lay.HEADY
    w = lay.W - lay.LIP - 0.6
    out = [
        geo.box("header", (2 * w, 3, lay.H - lay.LIP - lay.S1 - 9), (0, y + 1.5, lay.S1 + 8), m["pd_header"], 0.8, 2)
    ]
    x0, x1, z0, z1 = lay.HEAD
    out.append(
        geo.decal(
            "p_header",
            x1 - x0,
            z1 - z0,
            ((x0 + x1) / 2, y - 0.25, (z0 + z1) / 2),
            (1, 0, 0),
            (0, 0, 1),
            m["print"],
            arts["header"],
        )
    )
    zb, zt, q = (
        lay.S1 + 10,
        lay.H - lay.LIP - 2.6,
        w - 1.6,
    )  # plain faces round the print in its plane, so that its edge does not show
    for a, b, c, d in ((-q, x0, zb, zt), (x1, q, zb, zt), (x0, x1, zb, z0), (x0, x1, z1, zt)):
        out.append(
            geo.face(
                "header_f",
                [(a, y - 0.25, c), (b, y - 0.25, c), (b, y - 0.25, d), (a, y - 0.25, d)],
                (0, -1, 0),
                m["pd_header"],
            )
        )
    at = lambda u, v, d=0.0: (u, y - 0.2 - d, -v)  # noqa: E731
    for row, names in zip(pa.header_lamps(), live.HEADER, strict=True):
        for (x, z), n in zip(row, names, strict=True):
            out.append(lens(m, at, x, -z, 4.4, n))
    for s in (-1, 1):
        out.append(geo.cylinder("hole", 3.2, y - 0.5, y + 0.2, "y", m["pd_void"], (s * (w - 13), lay.H - 26), 12))
    return out


def seam(m, z):
    """Light extrusion between two panels with the dark gap under it."""
    w = lay.W - lay.LIP
    return [
        geo.box("rail", (2 * w, 7, 5.5), (0, 0.5, z + 1.5), m["pd_light"], 1.2, 2),
        geo.box("gap", (2 * w, 3, 13), (0, 6.5, z - 5), m["pd_void"], 0),
    ]


def cream(m, name, x0, x1, z0, z1):
    return geo.box(name, (x1 - x0, 14, z1 - z0), ((x0 + x1) / 2, 9, z0), m["cream"], 1.4, 2)


def punch(m):
    """Punch panel in two parts with the tape slot between them, its lining, the chute at the foot of the slot."""
    w = lay.W - lay.LIP - 0.8
    z0, z1 = lay.S2 + 8, lay.S1 - 3
    a, b = lay.SLOT
    left = [cream(m, "punch_l", -w, a, z0, z1)]
    right = [cream(m, "punch_r", b, w, z0, z1)]
    fixed = [geo.box("lining", (b - a + 8, 2, z1 - z0), ((a + b) / 2, 62, z0), m["pd_door2"], 0)]
    for x in (a - 3, b + 3):
        fixed.append(geo.box("lining", (2, 46, z1 - z0), (x, 40, z0), m["pd_door2"], 0))
    # below the blue lining the slot is open: two bright guides, chamfered at the top, and the end of a punched tape between them
    fixed.append(geo.box("chute", (b - a + 4, 2, 148), ((a + b) / 2, 58, z0), m["pd_void"], 0))
    for s, x in ((-1, a), (1, b)):
        g = [(x, z0 + 18), (x, z0 + 106), (x - s * 3.4, z0 + 100), (x - s * 3.4, z0 + 18)]
        fixed.append(geo.prism("guide", g if s < 0 else g[::-1], "y", -9, 40, m["pd_alu"], 0.3, 1))
    side = [(50, z0 + 130), (34, z0 + 92), (18, z0 + 58), (2, z0 + 36), (-14, z0 + 22), (-24, z0 + 9)]
    side += [(y - 0.5, z - 0.5) for y, z in reversed(side)]
    mid = (a + b) / 2 - 1
    tape = geo.prism("tape", side, "x", mid - 12.7, mid + 12.7, m["pd_tape"])
    geo.shade(tape, math.radians(60))
    fixed.append(tape)
    return left, right, fixed


def rack(m, arts):
    """Blue holder with folded tapes on the punch panel, as in the museum. The tapes stand higher than the holder and bend forward, with their
    names written down the front. Those that the station can read are buttons."""
    x0, x1, z0, z1 = lay.RACK
    w, h = x1 - x0, z1 - z0
    cx = (x0 + x1) / 2
    out = [
        geo.box("rk_back", (w, 3, h), (cx, -2.2, z0), m["pd_rack"], 1, 1),
        geo.box("rk_low", (w, 38, 8), (cx, -21, z0), m["pd_rack"], 2.5, 2),
    ]
    n = 8
    p = (w - 4) / n
    for i in range(n + 1):
        end = i in (0, n)
        out.append(
            geo.box(
                "rk_wall",
                (4.4 if end else 1.8, 38 if end else 22, h),
                (x0 + 2.2 + p * i, -21 if end else -13, z0),
                m["pd_rack"],
                1.2 if end else 0.4,
                1,
            )
        )
    for i, (kind, top, bend) in enumerate(
        ((1, 226, 13), (0, 238, 24), (0, 231, 17), (0, 240, 26), (0, 236, 14), (0, 252, 22), (0, 234, 18), (1, 228, 9))
    ):
        x = x0 + 2.2 + p * (i + 0.5)
        k = 160.0
        side = [
            (-5, 8),
            (-31, 8),
            (-32, k),
            (-34 - bend * 0.4, top - 24),
            (-35 - bend, top - 6),
            (-31 - bend, top),
            (-22 - bend * 0.6, top - 1),
            (-9 - bend * 0.25, top - 14),
            (-5, k),
        ]
        side = [(y, z0 + z) for y, z in side]
        a, b = x - 12.7 - (i % 3 == 1) * 1.5, x + 12.7 - (i % 3 == 1) * 1.5
        mine = [geo.prism("tape", side, "x", a, b, m["pd_tape2" if kind else "pd_tape"], 0.5, 1)]
        front = side[5:0:-1]  # its picture, from the top down
        far = [0.0, *itertools.accumulate(math.dist(*e) for e in itertools.pairwise(front))]
        for (e, f), (s, t) in zip(itertools.pairwise(front), itertools.pairwise(far), strict=True):
            pts = [(u, v[0] - 0.35, v[1]) for u, v in ((a + 0.3, e), (a + 0.3, f), (b - 0.3, f), (b - 0.3, e))]
            s, t = min(1, s / lay.TAPE[0]), min(1, t / lay.TAPE[0])
            mine.append(print_quad("p_tape", pts, [(s, 0), (t, 0), (t, 1), (s, 1)], m["print"], arts[f"tape_{i}"]))
        for q in (0.3, 0.6):  # folds seen as dark lines on the side of the pack
            line = [
                (-5 - 26 * q, 10),
                (-5 - 27 * q, k),
                (-7 - 27 * q - bend * 0.45, top - 14),
                (-7.8 - 27 * q - bend * 0.45, top - 14),
                (-5.8 - 27 * q, k),
                (-5.8 - 26 * q, 10),
            ]
            mine.append(geo.prism("fold", [(y, z0 + z) for y, z in line], "x", a - 0.15, b + 0.15, m["pd_tan"]))
        out += live.mark(f"button_tape_{i + 1}", *mine) if i in lay.TAPES else mine
    return out


def brush(ob, m, rect):
    """Brushed metal: the grain runs across, laid on by place, 500 mm to the picture."""
    me = ob.data
    me.materials.clear()
    me.materials.append(m["print"])
    uv = me.uv_layers.get("art") or me.uv_layers.new(name="art")
    u0, v0, u1, v1 = rect
    for p in me.polygons:
        for li in p.loop_indices:
            c = me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv = (
                u0 + (u1 - u0) * (0.5 + c.x / 500),
                v0 + (v1 - v0) * min(0.99, max(0.01, (c.z - 1095) / 200 + c.y / 500)),
            )
    return ob


BIN_UP = [
    (-240, 1277),
    (-123, 1277),
    (-100.5, 1218.5),
    (-110, 1224),
    (-147, 1261),
    (-152, 1262.5),
    (-157, 1261),
    (-213, 1221.5),
    (-240, 1221.5),
]
BIN_LOW = [
    (-240, 1104),
    (-240, 1159),
    (-211, 1159),
    (-157, 1118),
    (-151.5, 1116.5),
    (-146, 1118),
    (-121, 1177),
    (-118.5, 1177),
    (-118.5, 1104),
]


def reader(m, arts):
    """Photoelectric tape reader: two brushed bins of six sides, the head between them behind its cover plate."""
    out = []
    for s in (-1, 1):
        flip = lambda p, s=s: [(x * -s, z) for x, z in (p if s < 0 else p[::-1])]  # noqa: E731
        out.append(
            brush(geo.box("binplate", (112, 4, 172), (s * 176, -1.5, 1104.5), m["pd_alu2"], 0.6, 1), m, arts["brushed"])
        )
        for p in (BIN_UP, BIN_LOW):
            b = geo.prism("bin", flip(p), "y", -41, -2, m["pd_alu"], 1.0, 2)
            out.append(brush(b, m, arts["brushed"]))
    out.append(cream(m, "reader_back", -lay.W + lay.LIP + 0.8, lay.W - lay.LIP - 0.8, lay.S3 + 8, lay.S2 - 3))
    plate = [
        (-117.5, 1103),
        (114, 1103),
        (114, 1188),
        (67.5, 1188),
        (57, 1177.5),
        (-66.5, 1177.5),
        (-76, 1188),
        (-117.5, 1188),
    ]
    out.append(brush(geo.prism("cover", plate, "y", -49.5, -47, m["pd_alu"], 0.7, 2), m, arts["brushed"]))
    for x in (-100, 97):
        for z in (1116, 1170):
            out.append(geo.cylinder("post", 4, -47.2, 0, "y", m["pd_steel"], (x, z), 8))
    out.append(geo.box("deckplate", (226, 3, 88), (-1, -3, 1103), m["pd_kick"], 0.5, 1))
    # drive knob with turned face
    kx, kz = -80, 1211
    out.append(geo.cylinder("knob", 21, -34, 0, "y", m["pd_black"], (kx, kz), 32, 1.5))
    out.append(geo.cylinder("knobface", 17.6, -36, -33, "y", m["pd_alu"], (kx, kz), 32, 0.8))
    out.append(disc(m, arts, kx, kz, 16.6, -36.15))
    # lamp housing
    out.append(geo.box("lamphouse", (50, 40, 57), (-1.5, -23, 1197), m["pd_chrome"], 2.4, 3))
    out.append(geo.cylinder("screw", 2.2, -44, -42.8, "y", m["pd_black"], (-1.5, 1202), 10))
    # guide rollers on both sides, capstan behind the plate
    for x in (-37, 36):
        out.append(geo.cylinder("disc", 10, -8, 0, "y", m["pd_steel"], (x, 1197), 18, 0.8))
        out.append(geo.cylinder("pin", 4.6, -32, -6, "y", m["pd_steel"], (x, 1197), 14))
        out.append(geo.cylinder("pin", 7.2, -40, -31, "y", m["pd_alu"], (x, 1197), 18, 2.2))
    out.append(geo.cylinder("capstan", 18, -40, 0, "y", m["pd_black"], (-1.5, 1171), 28, 1))
    out.append(geo.cylinder("capstan", 16.5, -41.5, -39, "y", m["pd_alu"], (-1.5, 1171), 28, 0.6))
    # brake
    out.append(geo.box("brake", (38, 32, 11), (77, -27, 1201), m["pd_kick"], 1.2, 2))
    out.append(geo.box("brakelow", (38, 30, 6), (77, -26, 1194.5), m["pd_black"], 0.6, 1))
    for x in (66, 88):
        out.append(geo.cylinder("bscrew", 2.4, 1211.8, 1213.6, "z", m["pd_steel"], (x, -20), 10, 0.5))
        out.append(geo.box("shoe", (14, 28, 12), (x, -26, 1182), m["pd_steel"], 0.6, 1))
    out.append(geo.cylinder("idler", 7, -38, 0, "y", m["pd_steel"], (106, 1191), 14, 0.8))
    out.append(geo.box("armblock", (52, 26, 7), (-70, -20, 1180), m["pd_kick"], 0.8, 1))
    out.append(geo.cylinder("idler", 6, -36, 0, "y", m["pd_steel"], (-80, 1184), 12, 0.8))
    return out


def disc(m, arts, x, z, r, y):
    n = 32
    u0, v0, u1, v1 = arts["turned"]
    ring = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
    ob = raw("p_turned", [(x + r * a, y, z + r * b) for a, b in ring], [tuple(range(n))], m["print"])
    uv = ob.data.uv_layers.new(name="art")
    for lp, (a, b) in zip(uv.data, ring, strict=True):
        lp.uv = ((u0 + u1) / 2 + (u1 - u0) * 0.48 * a, (v0 + v1) / 2 + (v1 - v0) * 0.48 * b)
    return ob


def shelf(m):
    hw, d, t, top = lay.SHELF
    ww = lay.SHELF_WALL
    plan = lambda e: [(-hw + e, -d + e), (hw - e, -d + e), (ww - e, -2), (-ww + e, -2)]  # noqa: E731
    out = [
        geo.prism("shelf", plan(0), "z", top - t, top - 1, m["pd_edge"], 1.8, 2),
        geo.prism("shelftop", plan(1.2), "z", top - 1.4, top, m["pd_shelf"], 0.5, 1),
    ]
    for s in (-1, 1):  # brackets under it, not seen in any photo
        out.append(
            geo.prism(
                "bracket",
                [(-6, top - t), (-300, top - t), (-300, top - t - 16), (-6, top - t - 90)],
                "x",
                s * 250 - 2,
                s * 250 + 2,
                m["pd_kick"],
                0.8,
                1,
            )
        )
    return out


def low_panels(m):
    """Blue sheet under the shelf, a light strip, and the grey foot plate."""
    w = lay.W - lay.LIP - 0.8
    z0, z1 = lay.KICK + 6, lay.SHELF[3] - lay.SHELF[2] - 4
    blue = geo.box("lowblue", (2 * w, 14, z1 - z0), (0, 9, z0), m["pd_door2"], 1.4, 2)
    strip = geo.box("lowstrip", (2 * w, 6, 4.5), (0, 0.6, lay.KICK + 0.6), m["pd_light"], 1, 1)
    kick = geo.box("kick", (2 * w, 12, lay.KICK - lay.BOT - 1), (0, 10, lay.BOT), m["pd_kick"], 1.2, 2)
    return [blue], [strip, kick]
