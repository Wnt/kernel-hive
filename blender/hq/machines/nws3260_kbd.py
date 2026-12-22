"""Keyboard unit of the NWS-3260, and the three-button mouse.
Case frame while building: x -174..174, y 0 at the rear edge to -169, top face z 0; `lay` tilts it into place."""

import math

import geo
import keyboard as kb
import ports
from parts import wide

from machines import nws3260_art as pa
from machines.nws3260_case import tub

W, D, H, TILT = 348.0, 169.0, 15.0, 12.0
REAR = (-42.2, 49.6)  # y, z of the rear upper edge
U = kb.U
MOUSE = (262.0, -128.0, 0.0)
SOCKET = (-100.7, 9.8)  # y, z on the right side of the foot
FOOT = (-176.0, -82.6, 171.5)  # front, rear, half width


def lay(ob):
    return kb.tilt_onto(ob, TILT, *REAR)


def case(m):
    s = m["shell"]

    def o(i, r=3.0):
        return geo.rrect(W - 2 * i, D - 2 * i, r, 4, 0, -D / 2)

    top = tub("ktop", geo.xy, [(o(0), -7.1), (o(0), -2.2), (o(0.65), -0.65), (o(2.2), 0)], [(o(2.5, 2), -2.5), (o(2.5, 2), -7.1)], s)
    bot = tub("kbottom", geo.xy, [(o(0), -7.5), (o(0), -H + 2), (o(0.6), -H + 0.6), (o(2), -H)], [(o(2.5, 2), -H + 2.5), (o(2.5, 2), -7.5)], s)

    def rec(x0, y0, x1, y1, r=1.6):  # from the left and rear edges
        return geo.rrect(x1 - x0, y1 - y0, r, 3, (x0 + x1) / 2 - W / 2, -(y0 + y1) / 2)

    g = 0.9
    holes = [rec(x - g, pa.FY - g, x + 6.25 * U + g, pa.FY + U + g) for x in pa.FX]
    holes += [rec(pa.MX - g, pa.MY - g, pa.MX + 15.5 * U + g, pa.MY + 5 * U + g), rec(30.6, 28.4, 49.6, 47.6, 2.4)]
    geo.cut(top, [geo.prism("w", p, "z", -9, 4, None) for p in holes], s)
    # fine groove of the template field, slots for the hooks of the lid, moulded corner marks
    x0, y0, x1, y1 = 61.6, 4.6, 313.0, 25.4
    fine = [geo.box("g", (x1 - x0, 0.5, 1), ((x0 + x1) / 2 - W / 2, -y0, -0.45), None, 0)]
    fine += [geo.box("g", (0.5, y1 - y0 - 0.6, 1), (x - W / 2, -(y0 + y1) / 2 - 0.3, -0.45), None, 0) for x in (x0 + 0.25, x1 - 0.25)]
    for q in fine:
        geo.cut(top, [q], s)
    geo.cut(top, [geo.prism("h", rec(x - 1.9, 125, x + 1.9, 138, 1.2), "z", -2.2, 2, None) for x in (9.6, W - 9.6)], m["dark"])
    geo.cut(top, [geo.prism("c", rec(x - 2.6, 2.9, x + 2.6, 11.6, 2.5), "z", -0.45, 1, None) for x in (9, W - 9)], s)
    # thumb recess over the jacks, in the left edge
    geo.cut(bot, [geo.box("t", (8, 38, 20), (-W / 2, -63, -24), None, 2, 2)], s)
    out = [top, bot, geo.box("fill_plate", (W - 8, D - 8, 1), (0, -D / 2, -6.6), m["black"], 0)]
    out += [geo.box("plunger", (2.7, 11.9, 1.9), (x - W / 2, -131.5, -2.3), s, 0.5, 2) for x in (9.6, W - 9.6)]
    out += [geo.prism("pip", rec(x - 2.0, 3.5, x + 2.0, 11.0, 1.95), "z", -0.46, -0.02, s) for x in (9.0, W - 9.0)]
    # small catch across the seam of the right side: outline and body
    for d, r, mat in ((0.03, 0.0, m["dark"]), (0.14, 0.35, s)):
        a = 4.1 - r
        pts = [(-38.6 - a, -2.4 - r), (-38.6 - a, -8.0), (-38.6 - 1.6, -10.8 + r), (-38.6 + 1.6, -10.8 + r), (-38.6 + a, -8.0), (-38.6 + a, -2.4 - r)]
        out.append(geo.prism("catch", pts, "x", W / 2 - 0.5, W / 2 + d, mat))
    return out


def ell(m, arts):
    """Reversed-L Enter key over rows 2 and 3."""
    x1, xt, xl = pa.MX + 15.5 * U, pa.MX + 14.5 * U, pa.MX + 13.75 * U
    y0, ym, y1 = pa.MY + U, pa.MY + 2 * U, pa.MY + 3 * U

    def loop(i, t, b, rad, z):  # side, top and bottom insets
        p = [(x1 - i, y1 - b), (x1 - i, y0 + t), (xt + i, y0 + t), (xt + i, ym + t), (xl + i, ym + t), (xl + i, y1 - b)]
        return geo.xy(ports.rounded([(x - W / 2, -y) for x, y in p], rad, 3), z)

    tx, h = pa.TOP[0] / 2, 9.4
    ls = [loop(0.45, 0.45, 0.45, 0.7, 0), loop(0.55, 0.5, 0.6, 0.8, 2), loop(tx - 0.5, 1.2, 2.6, 1.9, h - 0.9), loop(tx - 0.1, 1.5, 3.0, 1.7, h - 0.2), loop(tx + 0.4, 1.9, 3.4, 1.6, h)]
    ob = geo.loft("caps_enter", ls, m["gkey"], False, True)
    for q in kb.pl.layer(ob.data, "art").data:
        q.uv = arts["keys"]["white"][:2]
    return [ob, geo.decal("d_enter", 9, 13, ((x1 + xt) / 2 - W / 2 - 2.6, -(ym + 4.5), h + 0.06), (1, 0, 0), (0, 1, 0), m["decal"], arts["k_enter"][0])]


def keys(m, arts):
    ks = pa.layout()
    kb.assign(ks, arts["keys"])
    sculpt = {1: (0.8, 4), 2: (0.2, 1), 3: (0.0, -3)}
    caps = [kb.caps("caps", ks, {"a": m["key"], "g": m["gkey"]}, arts["keys"]["white"], pa.TOP, 9.2, 0.7, sculpt, 1.6, fine=True)]
    # front prints of the number row, on the sloped front of each cap
    for i, k in enumerate([k for k in ks if abs(k.y - pa.MY) < 0.1][1:13]):
        rect, asp = arts[f"pf{i}"]
        caps.append(geo.decal("d_pf", 1.7 * asp, 1.7, (k.x + k.w / 2, -(k.y + k.h - 1.45), 5.1), (1, 0, 0), (0, 0.3, 1), m["decal"], rect))
    for p in caps:
        geo.move(p, (-W / 2, 0, 0))
    caps += ell(m, arts)
    for p in caps:
        geo.move(p, (0, 0, -0.9))
    # POWER ON: a white cap low in its framed square
    x, y = 40.1 - W / 2, -38.0
    fr = [(19, 2.4, -0.3), (18.6, 2.4, 0.25), (14.6, 0.8, 0.25), (14.6, 0.8, -5)]
    frame = geo.loft("pframe", [geo.xy(geo.rrect(w, w + 0.2, r, 4, x, y), z) for w, r, z in fr], m["frame"], False, False)
    cap = geo.box("pcap", (13.6, 13.8, 7), (x, y, -5.4), m["pwhite"], 0.6, 2)
    return [*caps, frame, cap, geo.decal("d_power", 12.2, 12.2, (x, y, 1.63), (1, 0, 0), (0, 1, 0), m["print"], arts["power"][0])]


def foot(m, arts):
    """Wedge under the case with the sockets, on the desk: machine frame."""
    s, c = m["shell"], ports.circle
    a = math.radians(TILT)

    def under(y):  # height of the case's underside
        return REAR[1] + (y - REAR[0]) * math.tan(a) - H / math.cos(a)

    y0, y1, x = FOOT
    ob = geo.prism("kfoot", [(y0, 0.4), (y1, 0.4), (y1, under(y1) + 1.5), (y0, under(y0) + 1.5)], "x", -x, x, s, 1.0, 2)
    out = [ob]
    sy, sz = SOCKET
    geo.cut(ob, [geo.cylinder("s", 6.4, x - 5, x + 3, "x", None, (sy, sz), 48)], m["dark"])
    sock = [ports.turned("mring", [(c(r, 48), d) for r, d in ((6.2, -4), (6.2, 0.25), (6.0, 0.38), (5.8, 0.35), (5.6, 0.1), (5.6, -3))], m["gold"]), ports.plate("mface", c(5.6, 48), 0, 0, -0.9, m["print"], arts["md"][0], (11.4, 11.4))]
    out += [geo.move(p, (x, sy, sz), (0, 0, -90)) for p in sock]
    # MIC, LINE IN and PHONES on the left; the colours are in the photo, the names in the manual
    jacks = ((-119.0, "red"), (-105.0, "black"), (-92.0, "green"))
    geo.cut(ob, [geo.cylinder("j", 4.0, -x - 3, -x + 5, "x", None, (jy, 9.0), 32) for jy, _c in jacks], m["dark"])
    for jy, col in jacks:
        st = [(3.9, -4), (3.9, -0.2), (3.4, 0.3), (2.2, 0.3), (1.8, -0.2), (1.8, -4)]
        js = [ports.turned("jack", [(c(r, 32), y) for r, y in st], m[col]), ports.plate("jhole", c(1.8, 20), 0, 0, -3.5, m["black"])]
        out += [geo.move(p, (-x, jy, 9.0), (0, 0, 90)) for p in js]
    # two more openings in front of the jacks; no photo shows their shape or reads the print beside them
    for oy in (-131.0, -145.0):
        geo.cut(ob, [geo.prism("o", geo.rrect(7.0, 4.6, 1.0, 3, oy, 8.6), "x", -x - 3, -x + 4, None)], m["dark"])
    for sx in (94, -68):  # sunken screws under the keyboard
        geo.cut(ob, [geo.cylinder("s", 3.9, -2, 2.6, "z", None, (sx, -128), 24)], m["dark"])
        head = geo.cylinder("kscrew", 3.0, 1.2, 3, "z", m["steel"], (sx, -128), 20, 0.4)
        geo.cut(head, [geo.box("c", (a, b, 1.4), (sx, -128, 0.6), None, 0) for a, b in ((3.6, 0.8),)], m["black"])
        out.append(head)
    out.append(geo.decal("d_spk", 34, 34, (135, -138, 0.35), (1, 0, 0), (0, -1, 0), m["decal"], arts["speaker"][0]))
    return out


def keyboard(m, arts):
    parts = case(m) + keys(m, arts)
    parts.append(wide(m, arts, "t_mouse", 12.4, (W / 2 + 0.06, -64.5, -11.0), (0, 1, 0), (0, 0, 1)))
    return [lay(p) for p in parts] + foot(m, arts)


# --- mouse --------------------------------------------------------------------


def roof(y):
    """Height of the mouse's back: flat over the palm, falling towards the cord."""
    return 28.6 - 14.5 * max(0.0, (y + 6) / 56) ** 1.45


def shape(arc=16, side=12):
    """Plan outlines of the mouse, stacked upwards: widest at the palm, whose end is a bow between large corners; the
    cord end is narrower and nearly square. The back follows `roof`; the last outline has no width."""

    def ring(w, y0, y1, r, z):
        h, q, bow = w / 2, w / 2 * 0.93, 3.0
        lo = y0 + bow * ((h - r) / h) ** 2 + 0.6
        pts = [(h - r + r * math.sin(t), lo + r - r * math.cos(t)) for t in (math.pi / 2 * i / arc for i in range(1, arc + 1))]
        end = lo + r
        for i in range(1, side + 1):  # side: straight for a while, then drawn in towards the cord
            t = i / side
            pts.append((h - (h - q) * t ** 1.8, end + (y1 - 3 - end) * t))
        pts += [(q - 0.3, y1 - 1.6), (q - 1.3, y1 - 0.4), (q - 3, y1)]
        pts += [(-x, y) for x, y in reversed(pts)]
        pts += [(x, y0 + bow * (x / h) ** 2) for x in (-(h - r) * 0.8, -(h - r) * 0.4, 0, (h - r) * 0.4, (h - r) * 0.8)]
        return geo.xy(pts, z)

    def up(t, d):  # a share of the way from the foot to the back, or d below the back
        return lambda x, y: 4 + (roof(y) - 4 - d) * t

    rings = [ring(60.6, -49.3, 49.4, 17, 0.8), ring(62, -50, 50, 17.5, 2.0), ring(61.8, -49.9, 50, 17.5, 5), ring(58.6, -47.6, 49.6, 16, up(0.5, 3)), ring(54.4, -44.4, 49.0, 14, up(1, 3.6))]
    rings += [ring(53.6, -43.7, 48.8, 13.5, up(1, 2.4)), ring(52.5, -42.8, 48.4, 12.8, up(1, 1.3)), ring(51.0, -41.6, 47.8, 12, up(1, 0.5)), ring(49.4, -40.3, 47.1, 11.2, up(1, 0.12)), ring(47.4, -38.8, 46.3, 10.2, up(1, 0))]
    return rings + [[geo.Vector((v[0] * f, v[1], v[2])) for v in rings[-1]] for f in (0.5, 0.001)]


def mouse(m, arts):
    rings = shape()
    out = [geo.loft("mbody", rings, m["mshell"], cap1=False)]
    import bmesh  # here, because the art step runs outside Blender

    bm = bmesh.new()  # the last loop has no width: join its two sides
    bm.from_mesh(out[0].data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.2)
    bm.to_mesh(out[0].data)
    bm.free()
    geo.shade(out[0], math.radians(60))
    for i in (-1, 0, 1):
        x, a, rows = i * 15.6, 6.0, []
        for y, h in ((16, 0.9), (16.8, 1.7), (22, 1.7), (28, 1.7), (34, 1.7), (40, 1.7), (45, 1.6), (47.6, 0.9), (48.8, -0.9)):
            z = roof(y) + h
            rows.append([geo.Vector((x + p, y, q)) for p, q in ((-a, z - 4), (-a, z - 0.8), (-a + 0.9, z), (a - 0.9, z), (a, z - 0.8), (a, z - 4))])
        out.append(geo.loft("mbutton", rows, m["button"]))
    # pale plate on the sloped palm end with a faint SONY
    bow = [(x, 3.0 * (x / 31) ** 2) for x in range(-14, 15, 4)]
    strip = geo.prism("mplate", [(x, y - 0.35) for x, y in bow] + [(x, y + 1) for x, y in reversed(bow)], "z", -3.2, 3.2, m["mplate"])
    name = wide(m, arts, "sony", 18, (0, -0.41, 0))
    out += [geo.move(p, (0, -48.9, 9.0), (-13, 0, 0)) for p in (strip, name)]
    return [geo.move(p, MOUSE) for p in out]


def cord(m):
    """Mouse cord with its plug, seated in the socket on the right."""
    sy, sz = SOCKET
    plug = [geo.move(p, (171.5, sy, sz), (0, 0, -90)) for p in ports.minidin_plug(m, 0, 0, 0.6, "cable", 20)]
    mx, my, _ = MOUSE
    x = 171.5 + 30
    pts = [(mx, my + 46, 8), (mx, my + 56, 7), (mx - 1, my + 74, 3.2), (mx - 10, my + 92, 2.4), (mx - 27, my + 92, 2.4), (mx - 35, my + 70, 2.6), (mx - 40, my + 42, 4.5), (x + 9, sy + 2.5, 8), (x, sy, sz), (x - 5, sy, sz)]
    return [*plug, geo.tube("mcord", pts, 2.2, m["cable"], 18, 10)]
