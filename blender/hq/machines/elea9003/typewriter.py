"""The Olivetti teleprinter of the console on its brown stand, in its own frame: front -Y, middle of the stand on the floor at the origin."""

import math

import geo
from machines.elea9003 import layout as lay
from machines import place

TOP = 672.0  # top of the stand
SW, SD = 430.0, 460.0  # the stand
HX = 194.0  # half width of the shell
# side view of the shell from the rear edge over the top to the front, (y, z)
SHELL = [(118, 690), (118, 872), (108, 905), (84, 922), (52, 926), (24, 921), (-4, 903), (-30, 872), (-52, 836), (-70, 800), (-82, 768), (-88, 742), (-84, 730), (-40, 726), (40, 690)]
ROLL = (212.0, 905.0, 40.0)  # paper roll: y, z, radius


def placed(obs):
    return place(obs, (*lay.TYPE["at"], 0), lay.TYPE["rz"])


def stand(m):
    out = []
    y0, y1 = -SD / 2, SD / 2
    plan = geo.rrect(SW, SD, (60, 60, 14, 14), 6)  # BR TR TL BL, turned below so that the round corners look forward
    plan = [(x, y) for x, y in ((y * SW / SD, -x * SD / SW) for x, y in plan)]
    out.append(geo.prism("stand", plan, "z", 40, TOP - 8, m["el_brown"], 0, 1))
    grow = [(x * 1.006, y * 1.006) for x, y in plan]
    out.append(geo.prism("standtop", grow, "z", TOP - 8, TOP, m["el_browntop"], 2.5, 2))
    out.append(geo.prism("kick", [(x * 0.94, y * 0.94) for x, y in plan], "z", 0, 42, m["el_foot"]))
    x = -SW / 2
    out.append(geo.box("slit", (2, 16, 470), (x - 0.4, -112, 190), m["el_void"], 0))  # the open joint in the left side
    out.append(geo.box("slit", (2, 60, 3), (x - 0.4, -140, 190), m["el_seam"], 0))
    # tapering box for the punched-out dots, open at the top
    a, b, z0, z1 = -20.0, 92.0, 330.0, TOP - 14
    outer = [(x, a, z1), (x - 74, a, z1), (x - 74, b, z1), (x, b, z1)]
    lower = [(x, a + 8, z0), (x - 34, a + 8, z0), (x - 34, b - 8, z0), (x, b - 8, z0)]
    chute = geo.hull("chute", lower, outer, m["el_brown"], 1.5, 1)
    geo.cut(chute, [geo.hull("c", [(x - 3, a + 12, z0 + 30), (x - 31, a + 12, z0 + 30), (x - 31, b - 12, z0 + 30), (x - 3, b - 12, z0 + 30)], [(x - 3, a + 3, z1 + 2), (x - 71, a + 3, z1 + 2), (x - 71, b - 3, z1 + 2), (x - 3, b - 3, z1 + 2)], None)], m["el_void"])
    out.append(chute)
    out.append(geo.box("chute_low", (30, 96, 290), (x - 15, (a + b) / 2, 40), m["el_brown"], 2, 1))
    out.append(geo.box("hinge", (3, 92, 3), (x - 34, (a + b) / 2, z0 - 2), m["el_dull"], 0))
    # stand frame at the rear
    for s in (-1, 1):
        out.append(geo.box("rearleg", (26, 30, TOP - 12), (s * (SW / 2 - 24), y1 + 6, 0), m["el_black"], 2, 1))
    del y0
    return out


def shell(m, arts):
    """Hammered gold shell, lofted from side to side; its shoulders are round."""
    c = (20.0, 770.0)
    loops = []
    n = 7
    steps = [(-HX + 30 * (1 - math.cos(math.pi / 2 * i / n)), math.sin(math.pi / 2 * i / n)) for i in range(n + 1)]
    steps = steps + [(-x, k) for x, k in reversed(steps)]
    for x, k in steps:
        pts = []
        for y, z in SHELL:
            f = 0.0 if z < 760 else min(1.0, (z - 760) / 110)  # only the upper part draws in
            q = 1 - f * (1 - k) * 0.34
            pts.append((x, c[0] + (y - c[0]) * (1 - f * (1 - k) * 0.22), 760 + (z - 760) * q if z > 760 else z))
        loops.append([geo.Vector(p) for p in pts])
    body = geo.loft("shell", loops, m["el_gold"])
    geo.shade(body, math.radians(48))
    out = [body]
    out.append(geo.box("seamline", (324, 1.0, 1.0), (0, 2, 908.5), m["el_seam"], 0))
    # the tray round the keys: outer and inner outline, the rim rises to the shell at the rear
    seg = 6
    o = lambda d: geo.rrect(2 * (HX - d), 186 - 2 * d, (44 - d, 12 - d, 12 - d, 44 - d), seg, 0, -139)  # noqa: E731
    i = lambda d: geo.rrect(2 * HX - 44 + 2 * d, 154 + 2 * d, (34 + d, 8 + d, 8 + d, 34 + d), seg, 0, -137)  # noqa: E731
    rise = lambda x, y: 706 + 44 * max(0.0, min(1.0, (y + 150) / 90)) ** 2  # noqa: E731

    loops = [geo.xy(o(0), 679), geo.xy(o(0), lambda x, y: rise(x, y) - 9), geo.xy(o(3), lambda x, y: rise(x, y) - 2.5), geo.xy(o(8), rise)]
    loops += [geo.xy(i(3), rise), geo.xy(i(0), lambda x, y: rise(x, y) - 4), geo.xy(i(0), 690)]
    rim = geo.loft("rim", loops, m["el_gold"], cap0=True, cap1=False)
    geo.shade(rim, math.radians(50))
    out.append(rim)
    out.append(geo.box("well", (2 * HX - 40, 160, 4), (0, -130, 686), m["el_void"], 0))
    out.append(geo.box("bar_under", (2 * HX - 24, 170, 8), (0, -138, TOP), m["el_browntop"], 2, 1))
    # badge on the ridge, right
    p, q = (24, 921), (-4, 903)
    up = (0, p[0] - q[0], p[1] - q[1])
    mid = (118, 10.0 - 0.9, 912.6 + 1.2)
    out.append(geo.decal("badge_t", 48, 11, mid, (1, 0, 0), up, m["print"], arts["badge"]))
    # window with its ruler over the front
    a, b = (-32, 866), (-54, 828)
    ny, nz = -0.878, 0.478
    strip = [(a[0] + ny * 3, a[1] + nz * 3), (a[0] + ny * 10, a[1] + nz * 10), (b[0] + ny * 24, b[1] + nz * 24), (b[0] + ny * 20, b[1] + nz * 20)]
    out.append(geo.prism("ruler", strip, "x", -142, 142, m["el_ruler"], 1, 1))
    dark = [(a[0] + 12, a[1] + 14), (a[0] + 6, a[1] + 18), (b[0] + 8, b[1] + 22), (b[0] + 14, b[1] + 18)]
    out.append(geo.prism("rulerbar", dark, "x", -147, 147, m["el_black"], 1, 1))
    for x in (-134, 0, 134):
        out.append(geo.cylinder("rivet", 3.4, a[0] - 3, a[0] + 6, "y", m["el_steel"], (x, a[1] + 8), 10))
    return out


def key_board(m, arts):
    """Four rows of round black keys on their levers and the bar in front."""
    out = []
    u0, v0, u1, v1 = arts["type"]
    pitch = 24.0
    for r in range(4):
        y, z = -104 - 23 * r, 742 - 9.5 * r
        x0 = -pitch * 5.5 + (0, 8, 13, 18)[r] - 8
        for c in range(12):
            x = x0 + pitch * c
            ob = geo.prism("tkey", [(x + 10.2 * math.cos(math.radians(36 * k)), y + 10.2 * math.sin(math.radians(36 * k))) for k in range(10)], "z", z - 7, z, m["el_gloss"])
            out.append(ob)
            w, h = (u1 - u0) / 12, (v1 - v0) / 4
            out.append(geo.decal("tkey_p", 12.4, 12.4, (x, y, z + 0.25), (1, 0, 0), (0, 1, 0), m["print"], (u0 + w * (c + 0.06), v1 - h * (r + 0.94), u0 + w * (c + 0.94), v1 - h * (r + 0.06))))
            out.append(geo.box("lever", (3, 9, 12), (x, y + 2, z - 17), m["el_rubber"], 0))
    bed = [(-66, 690), (-66, 738), (-172, 697), (-172, 690)]
    out.append(geo.prism("bed", bed, "x", -158, 158, m["el_black"]))
    y, z = -198, 703
    for a, b in ((-140, -98), (-84, 78), (92, 140)):
        out.append(geo.box("bar", (b - a, 15, 8), ((a + b) / 2, y, z), m["el_gloss"], 2.5, 2))
        for x in (a + 8, b - 8):
            out.append(geo.box("lever", (3, 5, 14), (x, y, 690), m["el_rubber"], 0))
    return out


def carriage(m):
    """What stands open behind the shell: frame, motor, platen, arms for the paper."""
    out = [geo.box("frame", (330, 128, 130), (0, 178, 700), m["el_black"], 3, 1)]
    out.append(geo.box("frame", (300, 60, 62), (0, 150, 828), m["el_black"], 3, 1))
    for s in (-1, 1):  # the gold walls behind the shell, a little higher than the punch
        out.append(geo.box("wall", (4, 112, 182), (s * (HX - 3), 170, 688), m["el_gold"], 1.5, 1))
    out.append(geo.box("wall", (2 * HX - 2, 4, 60), (0, 226, 688), m["el_gold"], 1.5, 1))
    out.append(geo.box("motor", (118, 92, 96), (-104, 178, 800), m["el_black"], 4, 2))
    out.append(geo.box("label", (44, 1, 30), (-120, 131.5, 850), m["el_white"], 0))
    out.append(geo.box("bracket", (70, 5, 70), (-20, 128, 846), m["el_dull"], 1, 1))
    out.append(geo.cylinder("platen", 17, -124, 124, "x", m["el_rubber"], (146, 906), 18, 1))
    for s in (-1, 1):
        out.append(geo.cylinder("platenknob", 13, *sorted((s * 124, s * 142)), "x", m["el_rubber"], (146, 906), 12, 1.5))
        # curved guide of sheet iron with a spoke pattern: a band on an arc
        arc = [(238 - 92 * math.cos(math.radians(t)), 918 + 114 * math.sin(math.radians(t))) for t in range(0, 181, 12)]
        inner = [(238 + (y - 238) * 0.86, 918 + (z - 918) * 0.88) for y, z in arc]
        out.append(geo.prism("guide", arc + inner[::-1], "x", s * 114 - 1.5, s * 114 + 1.5, m["el_black"]))
        out.append(geo.prism("spoke", [(196, 916), (204, 916), (246, 1020), (238, 1020)], "x", s * 114 - 1.5, s * 114 + 1.5, m["el_dull"]))
        out.append(geo.box("arm", (4, 190, 26), (s * 122, 218, 890), m["el_dull"], 1, 1))
    out.append(geo.cylinder("rollaxle", 6, -124, 124, "x", m["el_steel"], ROLL[:2], 10))
    out.append(geo.cylinder("rod", 4, -118, 118, "x", m["el_steel"], (308, 905), 8))
    out.append(geo.cylinder("roll", ROLL[2], -107, 107, "x", m["el_paper"], ROLL[:2], 24, 1))
    return out


def paper(m):
    """The web: off the platen, over the guide, a long loop behind and back up to the roll."""
    key = [(150, 922), (140, 968), (150, 1012), (190, 1040), (246, 1034), (300, 992), (330, 900), (344, 760), (352, 600), (340, 500), (306, 470), (274, 500), (262, 620), (256, 780), (252, 906)]
    path = []
    p = [key[0], *key, key[-1]]
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1 : i + 3]
        for s in range(3):
            t = s / 3
            path.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t**3) for j in (0, 1)))
    path.append(key[-1])
    back = []
    for i, q in enumerate(path):
        a, b = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
        k = math.hypot(b[0] - a[0], b[1] - a[1])
        back.append((q[0] + 0.7 * (b[1] - a[1]) / k, q[1] - 0.7 * (b[0] - a[0]) / k))
    web = geo.prism("web", path + back[::-1], "x", -107, 107, m["el_paper"])
    geo.shade(web, math.radians(50))
    return [web]


def punch(m):
    """The tape punch on the left side: a black japanned box, a crank wheel and small iron parts under it."""
    x1 = -HX - 4
    x0 = x1 - 122
    xm = (x0 + x1) / 2
    prof = [(-108, 764), (-108, 846), (-98, 856), (92, 862), (104, 850), (104, 764)]
    out = [geo.prism("punch", prof, "x", x0, x1, m["el_gloss"], 5, 3)]
    out.append(geo.box("flap", (3, 40, 50), (x0 + 1.5, -84, 722), m["el_gloss"], 1, 1))
    out.append(geo.box("maw", (70, 10, 40), (x0 + 60, -104, 754), m["el_void"], 0))
    out.append(geo.box("punchframe", (92, 176, 90), (xm + 10, 4, 678), m["el_black"], 2, 1))
    out.append(geo.box("lip", (52, 34, 4), (x0 + 40, -116, 742), m["el_dull"], 1, 1))
    out.append(geo.box("block", (26, 26, 34), (x0 + 40, -100, 716), m["el_black"], 2, 1))
    out.append(geo.cylinder("shaft", 5, x0 + 50, x1 + 4, "x", m["el_black"], (-114, 752), 10, 1))
    out.append(geo.cylinder("nob", 12, x1 - 4, x1 + 4, "x", m["el_cream"], (-114, 752), 18, 1.5))
    out.append(geo.cylinder("gear", 34, x1 - 12, x1 - 5, "x", m["el_foot"], (-100, 712), 26, 1))
    out.append(geo.cylinder("gearhub", 12, x1 - 18, x1 - 2, "x", m["el_black"], (-100, 712), 12, 1))
    out.append(geo.box("plate", (100, 3, 80), (xm, -90, 676), m["el_black"], 1, 1))
    out.append(geo.cylinder("sideknob", 9, x0 - 10, x0, "x", m["el_dull"], (60, 800), 12, 1.5))
    out.append(geo.cylinder("tapereel", 22, x0 + 74, x0 + 96, "x", m["el_dull"], (152, 722), 24, 1))
    out.append(geo.box("bracket", (6, 90, 16), (x0 + 36, 110, 726), m["el_dull"], 1, 1))
    return out


def lead(m):
    """The black lead from the stand along the floor to the console, in the console frame."""
    pts = [(-1090, -110, 420), (-1150, -40, 200), (-1130, 60, 30), (-960, 150, 9), (-780, 130, 9), (-600, 250, 9), (-420, 330, 9), (-330, 360, 60)]
    return [geo.tube("lead", pts, 8.5, m["el_rubber"], 8, 5)]
