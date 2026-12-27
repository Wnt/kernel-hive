"""One display unit of the IBM 3036 with its keyboard, own frame: front -y, rear at y = 0, middle at x = 0, table at z = 747.

The case follows the photos nara-1 and commons-ntm-2: visor with a bowed rim, vent and lower cover under it, keyboard in one line with
the edge of the desk. The IBM 3277 model 2 is a sister machine with covers that come off in the same way.
"""

import math

import geo
import keyboard as kb
from machines import desk_ibm3036_layout as lay
from machines import desk_ibm3036_marks as marks
from machines.ibm7094_kit import box, mark
from machines.ibm7094_wire import W

Z = lay.TOP
HW = 201.0
FACE = 477.0  # depth of the rim from the rear
MID = 1090.0  # height of the tube's axis
TUBE = (294.0, 220.0, 580.0, 262.0, 188.0)  # face, radius, picture
GLASS = 450.0  # depth of the middle of the glass
SEAT = 755.0  # front of the keyboard
KR = 459.0  # and its rear
SLOPE = math.degrees(math.atan2(860 - 801, SEAT - KR))
ROW1 = 654.0  # depth of the upper edge of the first row of keys
JOINT = 570.0


def outline(d, zb, zt, hw, bow, rt, rb, n=6, seg=6):
    """Section across the case at depth d: rounded rectangle whose sides bulge by `bow`."""
    w, h = 2 * hw, zt - zb
    p = geo.rrect(w, h, (rb, rt, rt, rb), seg)
    cz, out = (zb + zt) / 2, []
    for i, a in enumerate(p):
        b = p[(i + 1) % len(p)]
        out.append(a)
        if (i + 1) % (seg + 1) == 0:
            out += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(1, n)]
    res = []
    for x, z in out:
        fx, fz = 1 - (x / hw) ** 2, 1 - (2 * z / h) ** 2
        x2 = x + math.copysign(bow[0], x) * fz if abs(x) > hw - max(rt, rb) else x
        z2 = z + bow[1] * fx if z > h / 2 - rt - 0.01 else z - bow[2] * fx if z < rb + 0.01 - h / 2 else z
        res.append((x2, -d(cz + z2) if callable(d) else -d, cz + z2))
    return [geo.Vector(q) for q in res]


def rear(z):
    """The rear leans out: 19 mm in at the foot, 38 mm over the desk's edge at the top."""
    return 19 - (z - 775) / 393 * 57


def lower(d):
    """Lower edge of the case at depth d: visor, slope with the vent, foot."""
    return 935 - (FACE - d) / 134 * 58


def shell(m):
    """The white case as one skin, open at the visor."""
    top = lambda d: 1231 - (FACE - d) / 515 * 57  # noqa: E731
    f = (5.0, 12.0, 6.0)
    rows = [
        outline(rear, 775, 1168, HW - 7, (0, 6, 0), 16, 1.5),
        outline(120, 775, top(120), HW - 4, (1, 9, 0), 18, 1.5),
        outline(326, 775, top(326), HW - 1, (3, 11, 0), 20, 1.5),
        outline(328, 846, top(328), HW - 1, (3, 11, 0), 20, 3),
        outline(333, 862, top(333), HW - 1, (3, 11, 0), 20, 4),
        outline(345, 874, top(345), HW - 1, (3, 11, 0), 20, 6),
        outline(362, lower(362), top(362), HW - 1, (3, 11, 0), 20, 8),
        outline(452, lower(452), top(452), HW, (4.8, 12, 0.6), 21, 14),
        outline(FACE - 8, 934, 1231, HW, f, 22, 22),
        outline(FACE - 2.5, 936, 1229, HW - 1.4, f, 21, 21),
        outline(FACE, 939, 1226, HW - 4.5, f, 19, 19),
        outline(FACE - 0.6, 943, 1222, HW - 8.5, f, 17, 17),
        outline(FACE - 4, 945, 1220, HW - 10.5, f, 16, 16),
        outline(FACE - 14, 946, 1219, HW - 11.5, f, 15, 15),
    ]
    return geo.loft("case", rows, m["white"], True, False)


def covers(m, wall=3.2):
    """The case divided into the covers that come off, each a sheet of thickness `wall`: {part: object}."""
    skin = shell(m)
    ob = {}
    line = ((-337, 883), (-454, 932))  # just above the slope with the vent
    n = (0, line[1][1] - line[0][1], line[0][0] - line[1][0])
    lean = lambda z: -19 + (z - 775) / 393 * 57 - 9  # noqa: E731
    cuts = [((s * 171.2, 0, 0), (1, 0, 0)) for s in (-1, 1)] + [
        ((0, 0, 1120), (0, 0, 1)),
        ((0, -455, 0), (0, 1, 0)),
        ((0, -322, 0), (0, 1, 0)),
    ]
    cuts += [((0, *line[0]), n), ((0, lean(775), 775), (0, 393, -57))]

    def which(c):
        if c.y > lean(c.z):
            return "rear"
        if c.z < 775.6:
            return None
        if (
            abs(c.x) < 171.2
            and -455 < c.y < -322
            and c.z < line[0][1] + (c.y - line[0][0]) * (line[1][1] - line[0][1]) / (line[1][0] - line[0][0])
        ):
            return "front"
        if abs(c.x) > 171.2 and c.z < 1120 and c.y > -455:
            return "left" if c.x < 0 else "right"
        return "top"

    for name in ("front", "rear", "left", "right", "top"):
        bm = geo.bmesh.new()
        bm.from_mesh(skin.data)
        for at, axis in cuts:
            geo.bmesh.ops.bisect_plane(
                bm, geom=[*bm.verts, *bm.edges, *bm.faces], plane_co=at, plane_no=axis, dist=0.01
            )
        geo.bmesh.ops.delete(bm, geom=[f for f in bm.faces if which(f.calc_center_median()) != name], context="FACES")
        ob[name] = geo._link(f"cover_{name}", bm, m["white"])
        middle = geo.Vector((0, -230, 1000))
        if sum((p.center - middle).dot(p.normal) * p.area for p in ob[name].data.polygons) < 0:
            ob[name].data.flip_normals()
        mod = ob[name].modifiers.new("wall", "SOLIDIFY")
        mod.thickness, mod.offset, mod.use_even_offset = wall, -1, True
        geo.apply_mods(ob[name])
        geo.shade(ob[name])
    geo.bpy.data.objects.remove(skin)
    return ob


def bezel(m, arts, unit):
    """Black mask with the logo, the knob and the eight indicators."""
    f, g = (5.0, 12.0, 6.0), (4.0, 3.0, 3.0)
    w, h = TUBE[:2]
    a = FACE - 14
    k = m["mask"]
    z0, z1 = MID - h / 2, MID + h / 2
    # the glass bulges forward: the lip of the mask follows it
    deep = GLASS - 6
    rows = [
        outline(a + 1, 947, 1218, HW - 12.6, f, 15, 15),
        outline(a - 4, 948, 1217, HW - 13.4, f, 14, 14),
        outline(a - 6, 951, 1214, HW - 16, f, 13, 13),
        outline(a - 9, z0 - 4, z1 + 4, w / 2 + 4, g, 23, 23),
        outline(a - 12, z0 + 1, z1 - 1, w / 2 - 2, g, 20, 20),
        outline(deep - 26, z0 + 4, z1 - 4, w / 2 - 5, g, 18, 18),
    ]
    out = [geo.loft("mask", rows, k, False, False)]
    q = W(arts["shut"], m["print"])
    y = -(a - 6.6)
    q.on((0, y - 0.8, 1210)).label("logo", 14, 5.8)
    for i in range(8):
        z = 1172 - (19 * i if i < 4 else 75 + 16.5 * (i - 4))
        q.on((168, y - 0.8, z)).label("two" if i < 4 else "one", 15, 6.4 if i < 4 else 3.2)
        q.on((171, y - 0.8, z - (7.2 if i < 4 else 5.6))).tube([(2.2, -0.5), (2.2, 0.1)], "steel", "z", 8)
        lamp = W(arts["shut"], m["print"])
        lamp.on((171, y - 0.8, z - (7.2 if i < 4 else 5.6))).tube([(1.6, 0), (1.6, 1), (0.9, 1.7)], "ledoff", "z", 8)
        out.append(mark(lamp.out("led"), f"lamp_check_{unit}_{i}"))
    q.on((-168, y, 1002))
    q.tube([(9.5, 0), (9.5, 1.5), (5, 2)], "black", "z", 20)
    q.tube([(5, 1), (5, 22)], "chrome", "z", 16)
    q.tube([(7.4, 20), (7.4, 38), (6.6, 39), (0.5, 39)], "chrome", "z", 20)
    q.tube([(5.2, 39), (5.2, 39.3)], "greyside", "z", 16)
    out.append(q.out("knob"))
    return out


def glass(m, name):
    w, h, r, rw, rh = TUBE
    scr, edge = geo.crt_face(
        w, h, r, -GLASS, MID, (rw, rh), m["screen" if name == "screen" else "screen_b"], m["tube"], 12
    )
    if name != "screen":  # the kit knows one lit picture: the second is a node of its own, as on the Nokia 9300
        scr.name = "tube_edge_picture"
        mark(scr, name)
    return scr, edge


def lower_cover(m, arts):
    """The front cover: vent on the slope, plain foot; and the joints to the side covers."""
    q = W(arts["shut"], m["print"])
    a, b = (-452.0, lower(452) - 0.6), (-392.0, lower(392))
    n = geo.Vector((0, b[1] - a[1], -(b[0] - a[0]))).normalized()  # out of the slope: forward and down
    up = geo.Vector((0, a[0] - b[0], a[1] - b[1])).normalized()
    c = geo.Vector((0, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2)) + n * 0.7
    for i in range(10):
        p = c + geo.Vector((34 * (i - 4.5), 0, 0))
        q.on(tuple(p), (1, 0, 0), tuple(up)).label("slots", 34, 50)
    q.on(tuple(c + up * 27), (1, 0, 0), tuple(up)).slab(-17, 17, -4.5, 4.5, 0, 3.2, "latch", 1)
    for s in (-1, 1):
        x = s * 171
        q.on(tuple(c + geo.Vector((x, 0, 0)) - up * 18 - n * 0.4), (1, 0, 0), tuple(up)).slab(
            -0.5, 0.5, -44, 46, 0, 0.3, "joint", floor=False
        )
        q.on((x, -326.4 - 0.4, 818)).slab(-0.5, 0.5, -43, 28, -0.2, 0.15, "joint", floor=False)
    out = [q.out("front_bits")]
    q = W(arts["shut"], m["print"])
    q.at()
    q.slab(-HW + 12, HW - 12, -324, -28, 772, 775.4, "void")
    out.append(q.out("shadow"))
    # key of the security lock on the right side
    q = W(arts["shut"], m["print"])
    q.on((HW + 1.6, -330, 990), (0, 1, 0))
    q.tube([(9, 0), (9, 2), (7, 3)], "chrome", "z", 18)
    q.slab(-2, 2, -1.2, 1.2, 3, 12, "chrome")
    q.slab(-13, 11, -4.2, 4.2, 12, 14, "chrome", 0.6)
    q.at()
    return [*out, q.out("lock")]


def base(m, arts):
    out = [box("base", -HW, HW, -KR + 0.6, -23, Z + 0.4, 772, m["white"], 1.5)]
    q = W(arts["shut"], m["print"])
    q.at()
    q.slab(HW - 1, HW + 0.4, -268, -262, 760, 772, "void")
    out.append(q.out("base_bits"))
    return out


def tilt(ob, lift=0.0):
    """From the flat key plane (origin: upper edge of the first row, y towards the rear) onto the slope of the keyboard."""
    a = math.radians(SLOPE)
    y, z = -ROW1, 801 + (SEAT - ROW1) * math.tan(a)
    ob.data.transform(
        geo.Matrix.Translation((0, y - lift * math.sin(a), z + lift * math.cos(a))) @ geo.Matrix.Rotation(a, 4, "X")
    )
    return ob


WELLS = (
    (marks.LEFT - 4, marks.LEFT + marks.U + 4, 4),
    (marks.MAIN - 4, marks.MAIN + 13.5 * marks.U + 3, 5),
    (marks.RIGHT - 3, marks.RIGHT + 2 * marks.U + 4, 4),
)


def keyboard(m, arts):
    """{part: objects}: rear plate, front plate, side walls and pan, keys."""
    k, w = m["black"], m["white"]
    prof = [(-KR, 747.5), (-SEAT, 747.5), (-SEAT - 0.5, 797), (-SEAT + 3, 801.4), (-KR, 860.5)]
    sides = [geo.prism("kside", prof, "x", *sorted((s * HW, s * (HW - 5.5))), w, 1.3, 2) for s in (-1, 1)]
    ln = lambda d: (ROW1 - d) / math.cos(math.radians(SLOPE))  # noqa: E731
    y1, yj, y0 = ln(KR + 0.5), ln(JOINT), ln(SEAT - 6)
    rear = tilt(box("krear", -HW + 5.8, HW - 5.8, yj + 0.5, y1, -5, 0, k, 1.0))
    U, e = marks.U, HW - 5.8
    edges = [-e, *(q for x0, x1, _ in WELLS for q in (x0, x1)), e]
    slabs = [(-e, e, 3, yj - 0.5)] + [(a, b, y0, 3) for a, b in zip(edges[::2], edges[1::2], strict=True)]
    slabs += [(x0, x1, y0, -n * U - 2.5) for x0, x1, n in WELLS]
    fronts = [tilt(box("kfront", *q, -5, 0, k, 0)) for q in slabs]
    lip = box("klip", -HW + 5.8, HW - 5.8, -SEAT, -SEAT + 7, 748, 801.4, k, 2.2)
    back = box("kback", -HW + 5.8, HW - 5.8, -KR - 3, -KR, 775, 858, k, 0)
    q = W(arts["shut"], m["print"])
    q.at()
    q.slab(-HW + 6, HW - 6, -SEAT + 8, -KR - 4, 748, 750, "void")
    pan = [q.out("kpan")]
    q = W(arts["shut"], m["print"])
    q.at()
    q.slab(-190, 190, -4.9 * U, 0, -17, -14, "void")
    q.slab(marks.RIGHT + 9, marks.RIGHT + 22, 27, 28.4, 0.1, 0.5, "white")
    floor = [tilt(q.out("kfloor"))]
    keys = []
    sculpt = {0: (0.8, 4), 1: (0.4, 2), 2: (0, 0), 3: (0, -3), 4: (0.2, -5)}
    all_keys = marks.keys()
    for tone in ("light", "dark"):
        ks = []
        for (key, t), r in zip(all_keys, arts["keys"], strict=True):
            if t == tone:
                p = arts["shut"]["flat"]["key" + tone]
                key.rect = r or (*p, *p)
                key.dish = 0.0 if key.w > 20 or t == "dark" else 0.8
                ks.append(key)
        keys.append(
            kb.caps(
                "caps",
                ks,
                {"a": m["print"]},
                arts["shut"]["flat"]["key" + tone],
                marks.TOP,
                9.0,
                0.8,
                sculpt,
                1.5,
                False,
                1,
                True,
                True,
            )
        )
    step = kb.Key(marks.MAIN, 0, 0.52 * U, 0.96 * U, (), "a", 0, 0)
    p = arts["shut"]["flat"]["keylight"]
    step.rect = (*p, *p)
    keys.append(kb.caps("caps", [step], {"a": m["print"]}, p, (1.6, 4.4), 3.0, 0.8, None, 0.8, False, 1, True, True))
    keys = [tilt(o, 1.0) for o in keys]
    return {"kb_rear": [rear, back], "kb_front": [*fronts, lip], "kb_pan": [*sides, *pan], "keys": [*keys, *floor]}


def unit(m, arts, letter):
    """({part: objects}, picture) of display `letter`, in its own frame."""
    scr, edge = glass(m, "screen" if letter == "a" else "screen_b")
    parts = {
        "case": [shell(m)],
        "bezel": bezel(m, arts, letter),
        "tube": [edge],
        "cover": lower_cover(m, arts),
        "base": base(m, arts),
        **keyboard(m, arts),
    }
    if letter != "a":
        parts["tube"].append(scr)
        scr = None
    return parts, scr
