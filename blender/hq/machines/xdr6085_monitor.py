"""19-inch display of the Xerox 6085 / 1186 on its swivel pedestal. Sources: xdr6085.sources.md.

Frame: x 0 in the middle, y 0 the foot of the bezel, z 0 the desk. The head is built upright, `q` being the
height above the lower edge of the bezel, and then tipped back by LEAN about that edge.
"""

import math

import geo

# --- the picture tube, all in one place ---------------------------------------------------------
GLASS = (386.0, 294.0, 5.0)  # visible outline: width, height, corner radius
RADIUS = 1050.0  # one sphere; from the sag of the lines in the main photo
APEX = 12.0  # depth of the middle of the glass behind the bezel's face
RASTER = (383.0, 286.3)  # lit picture: 1152 x 861 square dots
QC = 195.5  # height of the middle of the glass

W, H = 482.0, 402.0  # bezel
FEET, LEAN = 68.0, 8.0
TURN, BACK = -2.8, 20.0  # the head is swivelled on its foot, and stands this far behind the foot's front line
SEAM, STEP = 34.0, 70.0  # joint in the side of the case; where the rear funnel starts
REAR = 366.0  # rear face of the box
RIM, LIP = 13.5, 26.0  # width of the cream edge; inset of the sharp inner edge
BOX = (292.0, 236.0, 206.0)  # rear box: width, height, middle above the bezel's edge
PED = (312.0, 270.0, 50.0)  # pedestal: width, depth, its front behind the bezel's foot
PLUG = (156.0, 82.0, 27.0)  # keyboard socket in the right side of the pedestal


def head(ob):
    """From the upright frame into its place."""
    geo.move(ob, (0, BACK, FEET), (-LEAN, 0, 0))
    return geo.move(ob, (0, 0, 0), (0, 0, TURN), (0, PED[2] + PED[1] / 2 - 8, 0))


def at(x, y, q):
    a, t, c = math.radians(LEAN), math.radians(TURN), PED[2] + PED[1] / 2 - 8
    v, z = BACK + y * math.cos(a) + q * math.sin(a) - c, FEET + q * math.cos(a) - y * math.sin(a)
    return geo.Vector((x * math.cos(t) - v * math.sin(t), c + x * math.sin(t) + v * math.cos(t), z))


def tube(x, q, off=0.0):
    return geo.tube_y(x, q, QC, APEX, RADIUS) + off


def ring(w, h, r, y, q=H / 2, n=8, seg=5):
    pts = geo.rrect_n(w, h, r, seg, n, 0, q)
    return [geo.Vector((x, y(x, z) if callable(y) else y, z)) for x, z in pts]


def front(m):
    """Bezel: cream edge, flat mauve ring, sharp step, mask that follows the tube."""
    iv, mv = m["ivory"], m["mauve"]
    mid = QC + 3.0
    plain = lambda *p: ring(*p, n=1)  # noqa: E731
    loops = [plain(W - 2 * RIM + 0.4, H - 2 * RIM + 0.4, 9, 2.0), plain(W - 2 * RIM + 0.4, H - 2 * RIM + 0.4, 9, 0.7), plain(W - 2 * RIM + 1.8, H - 2 * RIM + 1.8, 9.6, 0.0)]
    loops += [plain(W - 2 * i, H - 2 * i, 18 - i, y) for i, y in geo.edge_arc(6.0, 3)]
    loops += [plain(W, H, 18, SEAM - 0.6), plain(W - 1.6, H - 1.6, 17, SEAM), plain(W - 8, H - 8, 14, SEAM)]
    edge = geo.loft("bezel", loops, iv, False, False)
    geo.shade(edge, math.radians(28))
    iw, ih = W - 2 * LIP, 343.0
    g = GLASS
    loops = [ring(W - 2 * RIM + 0.6, H - 2 * RIM + 0.6, 9, 1.8), ring(W - 2 * RIM - 0.6, H - 2 * RIM - 0.6, 8.6, 1.2), ring(iw + 1.2, ih + 1.2, 3.0, 1.2, mid), ring(iw, ih, 2.4, 1.9, mid),
             ring(iw - 1.0, ih - 1.0, 2.0, lambda x, z: tube(x, z, -15.0), mid)]  # fmt: skip
    a = geo.loft("mask", loops, mv, False, False)
    geo.shade(a, math.radians(24))
    loops = [ring(iw - 0.9, ih - 0.9, 2.0, lambda x, z: tube(x, z, -15.0), mid), ring(iw - 5, ih - 4, 3, lambda x, z: tube(x, z, -14.6), mid),
             ring(g[0] + 8, g[1] + 8, g[2] + 3, lambda x, z: tube(x, z, -4.6), QC), ring(g[0] + 6.4, g[1] + 6.4, g[2] + 2.4, lambda x, z: tube(x, z, -5.2), QC),
             ring(g[0] + 1.0, g[1] + 1.0, g[2], lambda x, z: tube(x, z, -3.0), QC), ring(g[0], g[1], g[2], lambda x, z: tube(x, z, -2.0), QC),
             ring(g[0], g[1], g[2], lambda x, z: tube(x, z, 0.8), QC)]  # fmt: skip
    b = geo.loft("mask2", loops, mv, False, False)
    geo.shade(b, math.radians(26))
    glass, rim = geo.crt_face(g[0] + 8, g[1] + 8, RADIUS, APEX, QC, RASTER, m["screen"], m["tube"], 12, 1.0, 5.0)
    return [edge, a, b, rim], glass


def shell(m):
    """Rear cover: short square rim, chamfered step, funnel, and the box with its vents."""
    iv = m["ivory"]
    bw, bh, bq = BOX

    def lp(w, h, r, y, q=H / 2):
        return geo.xz(geo.rrect(w, h, r, 5, 0, q), y)

    loops = [lp(W - 8, H - 8, 14, SEAM + 1.2), lp(W - 1.6, H - 1.6, 17, SEAM + 1.2), lp(W, H, 18, SEAM + 1.8), lp(W, H, 18, STEP - 3), lp(W - 2.4, H - 2.4, 17, STEP)]
    loops += [lp(W - 26, H - 22, 14, STEP + 9), lp(W - 30, H - 26, 13, STEP + 11), lp(W - 32, H - 28, 13, STEP + 36)]
    loops += [lp(bw + 6, bh + 6, 10, 206, bq), lp(bw, bh, 9, 212, bq), lp(bw - 6, bh - 6, 9, REAR - 4, bq), lp(bw - 9, bh - 9, 8, REAR - 1, bq), lp(bw - 16, bh - 16, 6, REAR, bq)]
    ob = geo.loft("shell", loops, iv, False, True)
    geo.shade(ob, math.radians(24))
    # row of slots along the top of the step
    y = STEP + 23.5
    geo.cut(ob, [geo.box("s", (3.4, 17, 30), (-190 + 380 * i / 27, y, H - 27), None, 0) for i in range(28)], m["pit"])
    # ribbed top of the box: long slots front to back
    geo.cut(ob, [geo.box("s", (4.2, 122, 14), (-126 + 252 * i / 21, 288, bq + bh / 2 - 9), None, 0) for i in range(22)], m["pit"])
    # slanted grille in the rear face
    w2, h2, cuts = bw / 2 - 18, bh / 2 - 18, []
    a = math.radians(45)
    for i in range(-17, 18):
        c = i * 14.0
        t0, t1 = max(-w2 - c / 2, -h2 + c / 2), min(w2 - c / 2, h2 + c / 2)
        # the slit runs along x = c/2 + t, q = -c/2 + t, clipped to the field
        if t1 - t0 < 14:
            continue
        p0, p1 = (c / 2 + t0, -c / 2 + t0), (c / 2 + t1, -c / 2 + t1)
        n = (math.sin(a) * 2.1, -math.cos(a) * 2.1)
        q = [(p0[0] - n[0], p0[1] - n[1]), (p0[0] + n[0], p0[1] + n[1]), (p1[0] + n[0], p1[1] + n[1]), (p1[0] - n[0], p1[1] - n[1])]
        cuts.append(geo.prism("s", [(x, bq + z) for x, z in q], "y", REAR - 5, REAR + 4, None))
    geo.cut(ob, cuts, m["pit"])
    neck = geo.loft("neck", [lp(W - 7, H - 7, 14, SEAM - 1.5), lp(W - 7, H - 7, 14, SEAM + 2.5)], m["seam"], False, False)
    out = [ob, neck]
    # brightness wheel, half sunk in the right side behind the screen
    x = W / 2 - 13.0
    slot = geo.box("wheelgap", (1.2, 26, 34), (W / 2 - 0.3, 52, 72), m["pit"], 0.3, 1)
    n = 40
    rim = lambda px: [geo.Vector((px, 52 + (14 - 0.7 * (i % 2)) * math.cos(2 * math.pi * i / n), 89 + (14 - 0.7 * (i % 2)) * math.sin(2 * math.pi * i / n))) for i in range(n)]  # noqa: E731
    wheel = geo.loft("wheel", [rim(x), rim(W / 2 + 2.6)], m["knob"])
    out += [slot, wheel]
    for sx in (-1, 1):  # the four cover screws of the service manual
        for q in (26.0, H - 30.0):
            out.append(geo.cylinder("cscrew", 4.4, STEP + 30, STEP + 38.5, "y", m["black"], (sx * (W / 2 - 24), q), 10))
    # cord entries under the box
    out.append(geo.box("cordplate", (120, 1.6, 26), (0, REAR - 0.4, bq - bh / 2 + 3.5), m["hood"], 0.4, 1))
    for cx in (-38, 0, 38):
        out.append(geo.cylinder("gland", 6.4, REAR, REAR + 9, "y", m["black"], (cx, bq - bh / 2 + 16), 14))
    return out


def cord_ends():
    """Where the three cords leave the head: display, keyboard, mains; in the monitor's frame."""
    q = BOX[2] - BOX[1] / 2 + 16
    return [at(x, REAR + 8, q) for x in (-38, 0, 38)]


def pedestal(m):
    """Two-layer foot with its joint, swivel disc, ribbed feet and the keyboard socket."""
    w, d, y0 = PED
    mv, yc = m["mauve"], PED[2] + PED[1] / 2

    def lp(i, z, r=7.0, f=0.0):
        return geo.xy(geo.rrect(w - 2 * i, d - 2 * i - f, r, 4, 0, yc + f / 2), z)

    low = geo.loft("pedlow", [lp(2, 10.0), lp(0.6, 11.4), lp(0, 13), lp(0, 24.4), lp(0.8, 25.2)], mv)
    top = geo.loft("pedtop", [lp(0.8, 26.4), lp(0, 27.2), lp(0, 31.0), lp(1.4, 45.0, 7, 9.0), lp(3.0, 47.6, 6, 11.0), lp(6.0, 48.6, 5, 12.0)], mv)
    for o in (low, top):
        geo.shade(o, math.radians(26))
    seam = geo.loft("pedseam", [lp(1.8, 24.6), lp(1.8, 27.0)], m["seam"], False, False)
    # swivel: a shallow dish that carries the head, its top leaning with it
    n = 36
    ring_ = lambda r, z, sl=0.0: [geo.Vector((r * math.cos(2 * math.pi * i / n), yc - 8 + r * math.sin(2 * math.pi * i / n), z - sl * r * math.sin(2 * math.pi * i / n))) for i in range(n)]  # noqa: E731
    dish = geo.loft("swivel", [ring_(112, 48.2), ring_(112, 50.4), ring_(104, 53.0), ring_(96, 98.0, 0.14)], mv)
    geo.shade(dish, math.radians(26))
    out = [low, top, seam, dish]
    n2 = 22
    for x in (-w / 2 + 22, w / 2 - 22):
        for y in (y0 + 22, y0 + d - 22):
            rib = lambda r, z, k=1.0, x=x, y=y: [geo.Vector((x + (r - k * (i % 2)) * math.cos(2 * math.pi * i / n2), y + (r - k * (i % 2)) * math.sin(2 * math.pi * i / n2), z)) for i in range(n2)]  # noqa: E731
            f = geo.loft("pfoot", [rib(12, 0), rib(13, 1.2), rib(13, 11)], mv)
            geo.shade(f, math.radians(25))
            out.append(f)
    # 5-pin DIN socket and the plug of the keyboard cord in it
    px, py, pz = PLUG
    out.append(geo.cylinder("sockrim", 10.0, px - 1, px + 0.8, "x", m["black"], (py, pz - 8.2), 20))
    return out


def plug(m):
    """Keyboard plug seated in the pedestal: sleeve, ribbed grip, cord leaving to the right."""
    px, py, pz = PLUG
    z = pz - 8.2
    out = [geo.cylinder("dsleeve", 7.0, px, px + 5, "x", m["steel"], (py, z), 18), geo.cylinder("dgrip", 8.4, px + 3, px + 24, "x", m["cable"], (py, z), 18, 1.4)]
    out.append(geo.cylinder("drelief", 4.4, px + 22, px + 34, "x", m["cable"], (py, z), 12, 1.0))
    return out, (px + 33, py, z)


def monitor(m):
    parts, glass = front(m)
    parts += shell(m)
    for ob in (*parts, glass):
        head(ob)
    return parts + pedestal(m), glass


def far(mat):
    def lp(w, h, r, y, q=H / 2):
        return geo.xz(geo.rrect(w, h, r, 2, 0, q), y)

    bw, bh, bq = BOX
    ob = geo.loft("f", [lp(W - 8, H - 8, 14, 0), lp(W, H, 18, 4), lp(W, H, 18, STEP), lp(W - 28, H - 24, 14, STEP + 10), lp(W - 32, H - 28, 13, STEP + 36), lp(bw + 4, bh + 4, 9, 208, bq),
                         lp(bw - 8, bh - 8, 8, REAR, bq)], mat)  # fmt: skip
    mid, g = QC + 3.0, GLASS

    def hole(w, h, r, y, q):
        pts = geo.rrect_n(w, h, r, 1, 3, 0, q)
        return [geo.Vector((x, y(x, z) if callable(y) else y, z)) for x, z in pts]

    iw, ih = W - 2 * LIP, 343.0
    cut = geo.loft("s", [hole(iw, ih, 2.4, -6, mid), hole(iw, ih, 2.4, lambda x, z: tube(x, z, -15.0), mid), hole(g[0] - 1.4, g[1] - 1.4, g[2], lambda x, z: tube(x, z, -2.4), QC),
                         hole(g[0] - 1.4, g[1] - 1.4, g[2], lambda x, z: tube(x, z, 6.0), QC)], None)  # fmt: skip
    geo.cut(ob, [cut], mat)
    w, d, y0 = PED
    yc = y0 + d / 2
    ped = geo.loft("f", [geo.xy(geo.rrect(w, d, 6, 1, 0, yc), 8), geo.xy(geo.rrect(w, d, 6, 1, 0, yc), 30), geo.xy(geo.rrect(w - 8, d - 14, 5, 1, 0, yc + 5), 48)], mat)
    return [head(ob), ped, geo.cylinder("f", 104, 46, 96, "z", mat, (0, yc - 8), 16)]


def tube_backing(mat):
    """Far bake only: rays that start behind the glass land on a plate instead of missing."""
    return [head(geo.box("backing", (GLASS[0] + 24, 0.6, GLASS[1] + 24), (0, 56.0, QC - GLASS[1] / 2 - 12), mat, 0))]
