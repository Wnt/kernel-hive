"""BBC Micro Model B: case, key panel, rear and underside. Millimetres; y = 0 at the front
edge and 345 at the rear, z = 0 the underside of the case (the feet reach to -8).
Sizes and their sources: bbc.sources.md."""

import math

import geo

try:
    import bpy  # noqa: F401
    from mathutils import Matrix, Vector
except ImportError:
    Matrix = Vector = None

W, D, WALL, R = 410.0, 345.0, 2.5, 4.0
Z0, TS, BREAK = 35.9, 0.1553, 168.0  # the key panel: z = Z0 + TS * y, up to BREAK
ANG = math.degrees(math.atan(TS))
COS = math.cos(math.radians(ANG))
GAP = 0.25
LEFT, RIGHT, UP = (-1, 0, 0), (1, 0, 0), (0, 0, 1)
ON = (0, COS, TS * COS)  # up the slope of the key panel


def panel(y):
    return Z0 + TS * y


def seam(y, rise=47.5):
    return 5.0 + rise * y / D


def roof(y):
    """Lower face of the recess under the keyboard, parallel to the keys."""
    return 27.0 + (y - 108.0) * TS


def arc(cx, cy, r, a0, a1, n):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]  # fmt: skip


def lid_profile(rise=47.5):
    p = [(0.5, seam(0) + GAP)]
    p += arc(4, panel(4) - 4 / COS, 4, 180, 90 + ANG, 5)
    p += [(BREAK - 5, panel(BREAK - 5)), (BREAK, panel(BREAK) - 0.15), (BREAK + 5, panel(BREAK) + 0.05)]
    p += arc(D - 4.5, 61.5, 4.5, 91, 4, 5)
    return [*p, (D - 0.4, seam(D, rise) + GAP)]


def base_profile(rise=47.5):
    p = [(D - 0.4, seam(D, rise) - GAP), (D, seam(D, rise) - 1.2)]
    p += arc(D - 4, 4, 4, 0, -90, 4) + arc(4, 4, 4, -90, -180, 4)
    return [*p, (0.5, seam(0) - GAP)]


def inset(prof, d, over):
    """The profile moved in by d; its last edge, the parting line, moves out by `over`."""
    n, lines = len(prof), []
    for i, p in enumerate(prof):
        q = prof[(i + 1) % n]
        ln = math.hypot(q[0] - p[0], q[1] - p[1])
        e = ((q[0] - p[0]) / ln, (q[1] - p[1]) / ln)
        s = -over if i == n - 1 else d
        lines.append(((p[0] + e[1] * s, p[1] - e[0] * s), e))
    out = []
    for i in range(n):
        (a, ea), (b, eb) = lines[i - 1], lines[i]
        det = ea[0] * eb[1] - ea[1] * eb[0]
        if abs(det) < 0.02:
            out.append(b)
            continue
        t = ((b[0] - a[0]) * eb[1] - (b[1] - a[1]) * eb[0]) / det
        out.append((a[0] + ea[0] * t, a[1] + ea[1] * t))
    return out


def shell(name, prof, mat, lean, wall=0.0, over=0.0, w=W):
    r = R - wall
    rows = [(w / 2 - wall - adv, inset(prof, wall + i, over)) for i, adv in geo.edge_arc(r, 4)]
    rows = [(-x, p) for x, p in rows] + list(reversed(rows))
    return geo.loft(name, [[Vector((x * (1 - abs(z - seam(y)) * lean), y, z)) for y, z in p] for x, p in rows], mat)


def tilted(ob):
    """From the flat drawing of the key panel (y = distance up the slope) into place."""
    ob.data.transform(Matrix.Translation(Vector((0, 0, Z0))) @ Matrix.Rotation(math.radians(ANG), 4, "X"))
    return ob


def on_panel(x, y, h=0.0):
    return (x, y - h * TS * COS, panel(y) + h * COS)


def outline(pts, z0, z1, name="t", mat=None):
    """Prism on the key panel; pts are (x, desk y)."""
    return tilted(geo.prism(name, [(x, y / COS) for x, y in pts], "z", z0, z1, mat))


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def put(m, arts, name, at, right=RIGHT, up=UP, size=None):
    r, asp, h = arts[name]
    h = size or h
    return geo.decal("d_" + name, h * asp, h, at, right, up, m["decal"], r)


def screw(m, at, d, r=3.0, mat="tin", h=1.2):
    """Cross-head screw; d is the outward direction, one of the axes with a sign."""
    ax = "xyz".index(d[1])
    s = 1 if d[0] == "+" else -1
    u = [at[i] for i in range(3) if i != ax]
    plane = {"x": geo.yz, "y": geo.xz, "z": geo.xy}[d[1]]
    out = [geo.loft("screw", [plane([(u[0] + q * math.cos(math.tau * i / 16), u[1] + q * math.sin(math.tau * i / 16)) for i in range(16)], v)
                              for q, v in ((r, at[ax] - s), (r, at[ax] + s * (h - 0.3)), (r - 0.3, at[ax] + s * h))], m[mat])]
    for w, t in ((r * 1.25, r * 0.28), (r * 0.28, r * 1.25)):
        size, pos = [0, 0, 0], list(at)
        size[ax], pos[ax] = 0.3, at[ax] + s * h
        for i, v in zip([i for i in range(3) if i != ax], (w, t), strict=True):
            size[i] = v
        pos[2] -= size[2] / 2
        out.append(geo.box("cross", size, pos, m["void"], 0))
    return out


# --- shells --------------------------------------------------------------------

KEYHOLE = [(-142.2, 115.8), (-142.2, 75.4), (-144.8, 75.4), (-144.8, 40.0), (-78.3, 40.0), (-78.3, 20.2),
           (78.0, 20.2), (78.0, 40.0), (163.6, 40.0), (163.6, 77.9), (177.4, 77.9), (177.4, 96.6), (163.6, 96.6),
           (163.6, 115.8), (115.4, 115.8), (115.4, 133.6), (-96.6, 133.6), (-96.6, 115.8)]  # fmt: skip


def lid(m, arts):
    """Upper case with the key panel, the clear strip and the speaker slots."""
    top = shell("lid", lid_profile(), m["case"], 0.00015)
    geo.cut(top, [shell("in", lid_profile(), None, 0.00015, WALL, 9)], m["case"])
    geo.cut(top, [outline(rect(-185.2, 11.6, 185.2, 165.0), -0.7, 8)], m["seam"])
    film = outline(rect(-185, 11.8, 185, 134.4), -0.8, -0.1, "film", m["film"])
    geo.cut(top, [outline(KEYHOLE, -12, 9)], m["dark"])
    geo.cut(film, [outline(KEYHOLE, -12, 9)], m["dark"])
    parts = [top, film]
    # the pierced outline that covers the ROM sockets
    x0, y0, x1, y1 = -177.6, 63.0, -152.8, 115.6
    for a in (rect(x0, y0, x1, y0 + 0.4), rect(x0, y1 - 0.4, x1, y1), rect(x0, y0, x0 + 0.4, y1), rect(x1 - 0.4, y0, x1, y1)):
        parts.append(outline(a, -0.2, -0.05, "pierced", m["socket"]))
    # clear strip in three lengths: the dark sheet behind it ends short of both ends
    y0, y1 = 134.7, 164.7
    slots = [-175.6 + 6.45 * i for i in range(7)]
    for a, b, mat in ((-186.4, -131.3, "clear"), (-131.2, 173.4, "backing"), (173.5, 180.0, "clear"), (180.0, 182.2, "clearlit"), (182.2, 186.4, "clear")):  # a light streak where the sheet is bent
        prof = [(y0 / COS, -0.7), (y0 / COS, 1.4), (y0 / COS + 2.6, 3.5), (y1 / COS - 0.5, 3.5), (y1 / COS, 3.0), (y1 / COS, -0.7)]
        s = geo.prism("strip", prof, "x", a, b, m[mat])
        for f in s.data.polygons:
            if f.normal.z < 0.9 and abs(f.normal.x) < 0.5:
                f.material_index = 1
        s.data.materials.append(m["acryl"])
        tilted(s)
        if a < -180:
            cut_slots(s, slots, m["slotwall"], 3.5)
        parts.append(s)
    cut_slots(top, slots, m["slotdeep"], 4.0)
    parts.append(outline(rect(-183, 139, -130, 163), -7.5, -6.3, "slotback", m["slotdeep"]))
    for name, x, y, w in (("bbc1", 155.6, 153.9, 0), ("bbc2", 155.6, 138.9, 0), ("owl", 172.6, 146.2, 0)):
        width = arts[name][1] * arts[name][2]
        parts.append(put(m, arts, name, on_panel(x - width / 2, y, 3.56 + w), RIGHT, ON))
    for n, x in (("l_cass", -131.5), ("l_caps", -112.2), ("l_shif", -92.0)):
        parts.append(put(m, arts, n, on_panel(x, 29.8, -0.04), RIGHT, ON))
    return parts


def cut_slots(ob, xs, mat, w):
    tools = []
    for x in xs:
        pts = geo.rrect(w, 18.2, w / 2 - 0.02, 4, x, 150.3)
        tools.append(outline(pts, -9, 9))
    geo.cut(ob, tools, mat)


LAMPS = {"lamptape": -131.5, "lampcaps": -112.2, "lampshift": -92.0}


def controls(parts, screen, at_pc, at_mon):
    """The three lamps of the keyboard, cassette motor, caps lock and shift lock, and the lamp of the Cub."""
    from commodore_live import named

    out = {}
    for n, x in LAMPS.items():
        p = on_panel(x, 19.5, 2.2)
        out["lamp_" + n[4:]] = {"of": "computer", "parts": named(parts, n), "at": tuple(a + b for a, b in zip(at_pc, p, strict=True)), "on": "#ff3324"}
    out["lamp_monitor"] = {"of": "monitor", "parts": named(screen, "lamp"), "at": tuple(a + b for a, b in zip(at_mon, (121, -36.2, 7.4), strict=True)), "on": "#ff2c30"}
    return out


def lamps(m):
    out = []
    for n, x in LAMPS.items():
        rings = [geo.xy([(x + q * math.cos(2 * math.pi * i / 16), 19.5 / COS + q * math.sin(2 * math.pi * i / 16)) for i in range(16)], z)
                 for q, z in ((2.4, -6), (2.4, 0.5), (2.1, 1.4), (1.4, 2.0), (0.5, 2.25))]  # fmt: skip
        out.append(tilted(geo.loft(n, rings, m["lampred"])))
    return out


RECESS = [(-200.4, 43.7), (200.4, 43.7), (200.4, 107.3), (-115.5, 107.3), (-115.5, 166.0), (-180.6, 166.0),
          (-180.6, 108.7), (-200.4, 108.7)]  # fmt: skip
HEADERS = (("tube", 162.7, 68.6, 40), ("mhz", 96.4, 61.1, 34), ("user", 41.8, 45.0, 20), ("print", -23.0, 55.1, 26),
           ("disc", -81.7, 60.7, 34))  # fmt: skip


def base(m, arts):
    """Lower case, the recess with the bus headers, grille, feet and screws."""
    low = shell("base", base_profile(), m["case"], 0.00028)
    geo.cut(low, [shell("in", base_profile(), None, 0.00028, WALL, 9)], m["case"])
    geo.cut(low, [geo.prism("t", RECESS, "z", -5, 3.4, None)], m["case"])
    grow = [(-202.0, 41.7), (202.0, 41.7), (202.0, 109.3), (-113.5, 109.3), (-113.5, 168.0), (-182.6, 168.0),
            (-182.6, 110.7), (-202.0, 110.7)]  # fmt: skip
    deck = geo.loft("deck", [geo.xy(grow, 0.8), geo.xy(grow, lambda x, y: roof(y) + 2)], m["case"])
    geo.cut(deck, [geo.loft("t", [geo.xy(RECESS, -4), geo.xy(RECESS, lambda x, y: roof(y))], None)], m["case"])
    for f in deck.data.polygons:
        f.material_index = 0
    deck.data.materials.append(m["film"])
    for f in deck.data.polygons:
        if f.normal.z < -0.9 and f.center.z > 12:
            f.material_index = len(deck.data.materials) - 1
    for a, b in ((-112.4, 4.6), (19.3, 197.6)):
        geo.cut(deck, [geo.box("t", (b - a, 9, roof(107) - 3.4), ((a + b) / 2, 108.5, 3.0), None, 0)], m["case"])
    geo.cut(deck, [geo.box("t", (31, 13, 40), (-132.5, 166.0, 9), None, 0)], m["case"])
    parts = [low, deck, *lip(m), *headers(m), *power(m)]
    slots = [geo.box("t", (69, 3.0, 9), (-152.6, 203.8 + 10.07 * i, -3), None, 0) for i in range(11)]
    geo.cut(low, slots, m["case"])
    for x in (-180.0, 180.0):
        for y in (25.0, 325.0):
            dome = [geo.xy([(x + q * math.cos(2 * math.pi * i / 20), y + q * math.sin(2 * math.pi * i / 20)) for i in range(20)], z)
                    for q, z in ((9.8, 0.5), (9.8, -1.0), (8.8, -4.4), (6.2, -6.9), (2.8, -8.0))]  # fmt: skip
            parts.append(geo.loft("foot", dome, m["dark"]))
    for x, y in ((-159.3, 318.1), (-138.8, 182.2), (-183.9, 182.4)):
        parts += screw(m, (x, y, 0), "-z", 2.6, h=0.5)
    for x, y, q in ((169.0, 48.8, 4.5), (-169.7, 48.8, 4.5), (178.6, 83.0, 3.2), (-179.6, 83.4, 3.2)):
        parts += screw(m, (x, y, roof(y)), "-z", q, "bronze", 1.0)
    return parts + small_print(m, arts)


def lip(m):
    """Tongue inside the parting line, so that no light passes between the shells."""
    loops = []
    for d, dz in ((0, -1.6), (0, 1.8), (-2.2, 1.8), (-2.2, -1.6)):
        loops.append(geo.xy(geo.rrect(W - 5.6 + d, D - 5.6 + d, 2, 3, 0, D / 2), lambda x, y, dz=dz: seam(y) + dz))
    ob = geo.loft("lip", loops, m["seam"], closed=True)
    geo.cut(ob, [geo.box("t", (212, 12, 20), (45, D - 4, 40), None, 0)], m["seam"])
    return [ob]


def small_print(m, arts):
    up = (0, COS, TS * COS)
    out = []

    def p(name, x, y, left=True, size=None):
        """x is the end where the line starts; read from below, so it runs towards -x."""
        w = arts[name][1] * (size or arts[name][2])
        out.append(put(m, arts, name, (x - (w / 2 if left else 0), y, roof(y) - 0.06), LEFT, up, size))

    for n, x, gap in (("tube®", 182.0, 18), ("1MHz BUS", 116.7, 11.6), ("user port", 52.7, 3.7), ("printer", -6.2, 6.6), ("disc drive", -54.5, 15)):
        p("u_arrow", x + 1.4, 75.7)
        p("u_" + n, x - gap, 75.7)
    p("u_serial number", 171, 68.6)
    p("u_serial", 184.2, 60.4)
    p("u_caution", 105.2, 58.4)
    p("u_warning", 3.6, 60.6)
    p("u_design", -114.8, 62.8)
    p("u_power", -118.5, 126.0)
    return out


def headers(m):
    """Latched box headers, open to the front, seen in the slot below the keyboard."""
    out = []
    y0, y1, z0, z1 = 102.5, 113.0, 7.2, 16.6
    for _, cx, w, n in HEADERS:
        w -= 1.4
        in_w = n / 2 * 2.54 + 5
        cz = (z0 + z1) / 2
        rings = [geo.xz(geo.rrect(a, b, 0.6, 1, cx, cz), y) for a, b, y in
                 ((w - 7, z1 - z0, y1), (w - 7, z1 - z0, y0), (in_w, 6.4, y0), (in_w, 6.4, y0 + 7.5))]  # fmt: skip
        ob = geo.loft("header", rings, m["header"])
        ob.data.materials.append(m["socket"])
        for f in ob.data.polygons:
            if f.center.y > y0 + 7 and f.normal.y < -0.9:
                f.material_index = 1
        # the floor-side wall is whole but shorter, so the pin tips show past it; the far wall has the key slot
        geo.cut(ob, [geo.box("t", (in_w, 2.6, 2.6), (cx, y0 + 1.1, z0 - 0.9), None, 0)], m["header"])
        geo.cut(ob, [geo.box("t", (4.4, 7, 3), (cx, y0 + 3, z1 - 1.8), None, 0)], m["void"])
        out.append(ob)
        for i in range(n // 2):
            for dz in (-1.27, 1.27):
                x = cx + (i - (n / 2 - 1) / 2) * 2.54
                out.append(geo.box("pin", (0.64, 6.9, 0.64), (x, y0 + 4.0, cz + dz - 0.32), m["gold"], 0))
        for s in (-1, 1):
            x = cx + s * (w / 2 - 2.2)
            # shoulder, arm, and a hook with its finger tab and teeth on the side of the plug
            ear = [(-6.0, y1), (-6.0, 105.6), (-1.9, 99.8), (-1.9, 97.4), (-3.9, 97.4), (-3.9, 94.8), (-3.0, 94.8), (-3.2, 93.9), (-2.3, 93.9),
                   (-2.5, 93.0), (-1.6, 93.0), (-1.8, 92.1), (-0.7, 91.6), (0.6, 91.9), (1.9, 95.6), (1.9, y1)]  # fmt: skip
            pts = [(x + s * u, y) for u, y in ear]
            out.append(geo.prism("latch", pts[::s], "z", cz - 2.6, cz + 2.6, m["header"], 0))
            out.append(geo.cylinder("pivot", 1.1, cz - 3.1, cz + 3.1, "z", m["header"], (x, 100.6), 10))
    out.append(geo.box("fill_mainboard", (309, 220, 1.6), (42.5, 222, 4.2), m["pcb"], 0))
    kb = geo.box("fill_keyboard", (312, 24, 1.6), (42, 122, 0), m["pcb"], 0)
    for v in kb.data.vertices:
        v.co.z += roof(v.co.y) + 1.2
    out.append(kb)
    return out


def power(m):
    """Six-way auxiliary power outlet, facing forward through the rear wall of the recess."""
    x, y, z = -132.5, 172.0, 24.0
    out = [geo.box("fill_psuboard", (38, 40, 1.6), (x, 187, roof(172) + 6), m["pcb"], 0)]
    body = geo.box("outlet", (19, 11, 14), (x, y + 5.5, z - 7), m["black"], 0.8, 1)
    at = [(x + 5.1 * i, z + 2.9 * j) for i in (-1, 0, 1) for j in (-1, 1)]
    geo.cut(body, [geo.box("t", (4.3, 9, 4.4), (px, y + 1, pz - 2.2), None, 0) for px, pz in at], m["void"])
    return [*out, body, *(geo.cylinder("pin", 0.9, y + 0.8, y + 7, "y", m["gold"], p, 6) for p in at)]


# --- rear ----------------------------------------------------------------------


def din(m, x, z, y, holes, r=7.0, d=1):
    """DIN socket with its face at depth y, facing d along y: rim, insert, contact holes and key."""

    def cyl(name, q, a, b, mat, at=(x, z), n=24, bev=0.0):
        a, b = sorted((y + d * a, y + d * b))
        return geo.cylinder(name, q, a, b, "y", m[mat], at, n, bev)

    ring = [geo.xz([(x + q * math.cos(2 * math.pi * i / 28), z + q * math.sin(2 * math.pi * i / 28)) for i in range(28)], y + d * h)
            for q, h in ((r + 1.8, -6), (r + 1.8, 0), (r, 0.6), (r - 0.2, 0.6), (r - 0.2, -3))]  # fmt: skip
    o = [geo.loft("din", ring, m["black"], False, True), cyl("insert", r - 1.1, -6, -0.6, "socket", bev=0.3)]
    for px, pz in holes:
        o.append(cyl("contact", 0.8, -1.6, -0.52, "void", (x + px, z + pz), 8))
    o.append(geo.box("key", (2.6, 0.4, 1.8), (x, y - d * 0.5, z - r + 0.9), m["void"], 0))
    return o


def fan(n, a, r=3.75):
    """n contacts on an arc of a degrees, open side down."""
    return [(r * math.cos(math.radians(90 - a / 2 + a * i / (n - 1))), r * math.sin(math.radians(90 - a / 2 + a * i / (n - 1))))
            for i in range(n)]  # fmt: skip


DINS = ((106.2, [*fan(5, 240), (0, 0)]), (85.9, [(-3, 2.2), (3, 2.2), (-3, -2.2), (3, -2.2), (0, 0)]), (65.7, fan(7, 270)),
        (-75.9, fan(5, 180)))  # fmt: skip


def rear(m, arts, low):
    """Black label with its ports; seen from behind +x is on the left."""
    film = geo.prism("rearfilm", [(190.8, 51), (157.4, 51), (157.4, 45.2), (56.4, 45.2), (56.4, 49.4), (36.2, 49.4), (36.2, 45.2),
                                  (-67.0, 45.2), (-67.0, 51), (-100.0, 51), (-97.9, 6.0), (-96.4, 4.4), (185.6, 4.4), (187.2, 6.0)],
                     "y", D - 0.3, D + 0.22, m["film"])  # fmt: skip
    geo.cut(low, [geo.box("t", (b - a, 9, 12), ((a + b) / 2, D, 45.7), None, 0) for a, b in ((57.2, 156.2), (-65.8, 35.3))], m["case"])
    tools = lambda: [*(geo.cylinder("t", 9.0, D - 8, D + 3, "y", None, (x, 17), 36) for x, _ in DINS),  # noqa: E731
                     geo.cylinder("t", 6.6, D - 8, D + 3, "y", None, (165.4, 16.7), 30),
                     geo.box("t", (39.8, 11, 12.7), (-4.9, D - 2, 7.6), None, 0)]  # fmt: skip
    for ob in (low, film):
        geo.cut(ob, tools(), m["dark"])
    p = [film]
    y = D + 0.27
    for x, holes in DINS:
        p += din(m, x, 17, D - 3.6, holes)
    p += [*bnc(m, 136.8, 17.0), *phono(m, 165.4, 16.7), *dsub(m, -4.9, 13.6)]
    p += [*screw(m, (183.1, y - 0.2, 46.0), "+y", 4.2, "bronze"), *screw(m, (-93.6, y - 0.2, 45.6), "+y", 4.2, "bronze")]
    for n, x, z in (("designed", 73.8, 36.5), ("registered", -21.0, 36.1), ("UHF out", 163.9, 29.7), ("video out", 136.1, 29.8), ("RGB", 105.1, 29.6),
                    ("RS423", 85.5, 29.6), ("cassette", 65.2, 29.4), ("analogue in", -4.0, 28.8), ("econet", -75.4, 29.2)):  # fmt: skip
        p.append(put(m, arts, n, (x, y, z), LEFT))
    return p


def bnc(m, x, z):
    c = lambda n, r, a, b, mat, k=20, bev=0.0: geo.cylinder(n, r, D + a, D + b, "y", m[mat], (x, z), k, bev)  # noqa: E731
    tube = [geo.xz([(x + q * math.cos(2 * math.pi * i / 24), z + q * math.sin(2 * math.pi * i / 24)) for i in range(24)], D + h)
            for q, h in ((4.85, 1.5), (4.85, 12), (4.6, 12.3), (3.9, 12.3), (3.9, 4))]  # fmt: skip
    o = [c("washer", 7.0, 0.2, 1.1, "tin", 24, 0.2), c("nut", 6.0, 1.0, 3.0, "tin", 6, 0.2), geo.loft("bnc", tube, m["steel"], False, True)]
    o += [c("sleeve", 2.2, 4, 10.5, "white", 14), c("centre", 0.75, 4, 11.0, "gold", 8)]
    a, b = x - 5.9, x + 5.9
    return [*o, geo.cylinder("bayonet", 1.0, a, b, "x", m["steel"], (D + 8.6, z), 10, 0.2)]


def phono(m, x, z):
    tube = [geo.xz([(x + q * math.cos(2 * math.pi * i / 24), z + q * math.sin(2 * math.pi * i / 24)) for i in range(24)], D + h)
            for q, h in ((5.6, -5), (5.6, -1.4), (4.2, -1.2), (4.2, 3.4), (3.9, 3.8), (3.2, 3.8), (3.2, -3))]  # fmt: skip
    return [geo.loft("phono", tube, m["steel"], False, True), geo.cylinder("sleeve", 2.6, D - 4, D + 2.6, "y", m["white"], (x, z), 16),
            geo.cylinder("centre", 1.5, D - 4, D + 2.75, "y", m["void"], (x, z), 10)]  # fmt: skip


def dsub(m, x, z):
    """15-way socket on its plated flange, sunk behind the window."""
    y = D - 5.0
    o = [geo.box("flange", (39.2, 1, 12.4), (x, y - 0.5, z - 6.2), m["brass"], 0)]
    for s in (-1, 1):
        o.append(geo.cylinder("hole", 1.6, y - 0.4, y + 0.08, "y", m["void"], (x + s * 16.6, z), 12))
        o.append(geo.cylinder("jack", 2.5, y, y + 1.6, "y", m["tin"], (x + s * 16.6, z), 12, 0.3))
        o.append(geo.box("slot", (4.4, 0.2, 0.8), (x + s * 16.6, y + 1.65, z - 0.4), m["void"], 0))

    def d(q, h):
        return geo.xz([(x + a * (1.0 if b > 0 else 0.92) * q, z + b * q) for a, b in geo.rrect(25.4, 8.6, 2.4, 3)], y + h)

    o.append(geo.loft("dsub", [d(1.0, 0), d(1.0, 5.6), d(0.985, 5.9), d(0.95, 5.9), d(0.95, 5.0)], m["steel"], False, False))
    o.append(geo.loft("dface", [d(0.95, 0), d(0.95, 5.3)], m["white"], False, True))
    for k in range(15):
        top = k < 8
        px = x + ((k - 3.5) if top else (k - 11)) * 2.77
        o.append(geo.cylinder("contact", 0.6, y + 5, y + 5.4, "y", m["void"], (px, z + (1.42 if top else -1.42)), 8))
    return o


def supply(m, arts, low):
    """The power unit's own rear plate behind its opening."""
    x0, x1, z0, z1 = -189.8, -130.2, 5.2, 44.6
    geo.cut(low, [geo.box("t", (x1 - x0, 9, z1 - z0), ((x0 + x1) / 2, D, z0), None, 0)], m["case"])
    y = D - 2.4
    p = [geo.box("psuplate", (64, 1.2, 44), ((x0 + x1) / 2, y - 0.6, 3), m["film"], 0)]
    cx, cz = -147.0, 20.1
    frame = [geo.xz(geo.rrect(w, h, 1.2, 2, cx, cz), y + d) for w, h, d in ((24, 27.4, 0), (24, 27.4, 1.2), (23.2, 26.6, 1.6), (17.6, 21, 1.6), (17.6, 21, -0.5))]
    p.append(geo.loft("switchframe", frame, m["black"], False, True))
    rock = [(y - 0.4, cz - 10.2), (y + 1.4, cz - 10.2), (y + 1.9, cz - 1), (y + 5.6, cz + 9.4), (y + 4.6, cz + 10.2), (y - 0.4, cz + 10.2)]
    p.append(geo.prism("rocker", rock, "x", cx - 8.4, cx + 8.4, m["socket"], 0.5, 2))
    p.append(geo.box("gland", (13, 6, 14), (-178.0, y + 2, 10), m["black"], 2.2, 2))
    y += 0.07
    for n, x, z in (("psu1", -152.5, 40.0), ("On", -163.4, 30.0), ("Off", -163.4, 12.4), ("volts", -176.6, 29.0)):
        p.append(put(m, arts, n, (x, y, z), LEFT))
    return p


def fills(m):
    """Dark stand-ins for what is inside; left out of the model that opens."""
    return [geo.box("fill_core", (308, 205, 34), (42, 226, 8), m["void"], 0), geo.box("fill_psu", (76, 146, 40), (-152, 262, 5), m["void"], 0),
            geo.box("fill_rear", (300, 2, 24), (42, 326, 38), m["void"], 0)]  # fmt: skip


def keybed(m):
    """The keyboard's own plate, dark between the keys."""
    return [outline(rect(-152, 14, 194, 137), -14.5, -13, "keybed", m["dark"])]
