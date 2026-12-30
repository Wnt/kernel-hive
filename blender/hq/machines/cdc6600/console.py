"""The display console (CDC 6602, the dd60A): desk, housing with its two round tubes, keyboard. Own frame: y = 0 at the front tips of the
desk, y toward the back, z from the floor; the outline is the drawing of the site preparation manual, page 6."""

import math

import geo
import keyboard as kb
from machines.cdc6600 import layout as lay
from machines import place

TOP, UNDER = 748.0, 639.0  # desk
HALF = 546.0  # housing
A, TILT = (388.0, 764.0), 10.6  # lower front edge of the housing; its face leans back
FACE = 476.0  # height of the face along its slope
PANEL = (84.0, 70.0, 7.6)  # the grooved panel: height of its foot, depth there, how much more upright than the face it is
HOOD = (690.0, 332.0, 62.0, 172.0)  # opening: width, height, corner, middle above the foot of the panel
PLATE = (600.0, 276.0, 44.0, 58.0)  # the plate with the tubes and its depth
TUBE_X, TUBE_R = 161.0, 132.0
WELL = (143.0, 335.0, 309.0, 251.0)  # y front, y back, half width front and back
PEDESTAL = (707.0, 79.0, 94.0, 1154.0)


def art(a):
    from machines.cdc6600 import art as cdc6600_art

    return cdc6600_art.artwork(a)


def open_art(a):
    from machines.cdc6600 import console_art as cdc6600_console_art

    return cdc6600_console_art.artwork(a)


def open_kit(a, arts):
    """The console comes apart as a unit of its own: cdc6600_console.open.glb."""
    from machines.cdc6600 import console_open as cdc6600_console_open

    return cdc6600_console_open.kit(a, arts)


def on_face(parts):
    """From the frame of the housing's face (x, depth, height along it) to the console's."""
    for p in parts:
        geo.move(p, (0, A[0], A[1]), (-TILT, 0, 0))
    return parts


def on_panel(parts):
    z, d, a = PANEL
    for p in parts:
        geo.move(p, (0, d, z), (a, 0, 0))
    return on_face(parts)


def desk(m):
    x = 762
    f0, f1, h0, h1 = WELL
    plan = [(-x, 1.6), (-h0, f0 + 1.6), (-h1, f1), (h1, f1), (h0, f0 + 1.6), (x, 1.6), (x, 961), (586, 961), (586, 1168), (-586, 1168), (-586, 961), (-x, 961)]
    out = [geo.prism("desk", plan, "z", UNDER, TOP, m["cream"], 1.6, 2)]
    # aluminium fronts of the two wings with a grooved drawer in each; made along +x from the tip, front -Y
    run = math.hypot(x - h0, f0)
    turn = math.degrees(math.atan2(f0, x - h0))
    z0, a = UNDER + 1, m["cd_alu"]
    ds, de, dz0, dz1 = 13.0, 0.745 * run, UNDER + 15, TOP - 14
    n = 7
    h = (dz1 - dz0) / n
    for s in (-1, 1):
        bars = [(de, run - 1, z0, TOP - 0.6), (0, ds, z0, TOP - 0.6), (ds, de, z0, dz0 - 1.5), (ds, de, dz1 + 1.5, TOP - 0.6)]
        front = [geo.box("front", (b - q, 6, zb - za), (-s * (q + b) / 2, 1, za), a, 1.0, 1) for q, b, za, zb in bars]
        front.append(geo.box("gap", (de - ds + 2, 1, dz1 - dz0 + 4), (-s * (ds + de) / 2, 3.4, dz0 - 2), m["cd_void"], 0))
        front += [geo.box("drawer", (de - ds - 4, 4, h - 0.8), (-s * (ds + de) / 2, 1, dz0 + h * i + 0.4), a, 0.5, 1) for i in range(n)]
        for o in front:
            geo.move(o, (s * x, 0, 0), (0, 0, -s * turn))
        out += front
    return out


def well(m):
    """The sunken black plate of the keyboard and the rail before it."""
    f0, f1, h0, h1 = WELL
    z0, z1 = 702.0, 726.0
    a = m["cd_alu"]
    low, high = (geo.xy(((-h0, f0 + 8), (h0, f0 + 8), (h1, f1), (-h1, f1)), lambda x, y, d=d: z0 - d + (z1 - z0) * (y - f0 - 8) / (f1 - f0 - 8)) for d in (30, 0))
    out = [geo.hull("well", low, high, m["cd_well"]), geo.box("rail", (2 * h0 - 1, 12, 52), (0, f0 + 5, 656), a, 1.2, 1)]
    out.append(geo.box("lining", (2 * h1, 1.6, TOP - z1 + 8), (0, f1 - 1, z1 - 8.6), a, 0))
    for s in (-1, 1):
        q = [(s * h0, f0 + 2), (s * h1, f1), (s * (h1 - 1.4), f1), (s * (h0 - 1.4), f0 + 2)]
        out.append(geo.prism("lining", q, "z", z0 - 6, TOP - 0.6, a))
    return out


def base(m):
    """Two pedestals and the box between them that holds the electronics; the rear doors are panels."""
    x, w, y0, y1 = PEDESTAL
    g, z = m["grey"], 92.0
    h = UNDER - z
    out = []
    for s in (-1, 1):
        out.append(geo.box("pedestal", (w, 14, h), (s * (x - w / 2), y0 + 7, z), g, 1.5, 2))
        out.append(geo.box("side", (3, 833 - y0, h), (s * (x - 1.5), (847 + y0 + 14) / 2, z), g, 0.8, 1))
        out.append(geo.box("side", (3, 684 - y0, h), (s * (x - w + 1.5), (698 + y0 + 14) / 2, z), g, 0.8, 1))
        out.append(geo.box("side", (3, y1 - 847, h), (s * 584.5, (y1 + 847) / 2, z), g, 0.8, 1))  # narrower behind the desk's step
        out.append(geo.box("side", (x - 583, 3, h), (s * (x + 583) / 2, 845.5, z), g, 0.8, 1))
        for y in (y0 + 32, 640, 860, y1 - 40):
            c = (s * (x - 44 if y < 700 else 548), y)
            out.append(geo.box("foot", (30, 30, z - 24), (*c, 26), m["cd_steel"], 0))
            out.append(geo.cylinder("foot", 9, 12, 28, "z", m["cd_steel"], c, 8))
            out.append(geo.cylinder("foot", 21, 0, 14, "z", m["cd_steel"], c, 12))
        for q in (170, 460):  # hinge blocks of the rear doors
            out.append(geo.box("hinge", (20, 16, 44), (s * 593, y1 - 6, z + q), m["cd_steel"], 1.5, 1))
        out.append(geo.box("bottom", (w - 6, 740, 3), (s * (x - w / 2), y0 + 380, z), g, 0))
    out.append(geo.box("back", (2 * (x - w), 4, h), (0, 698, z), g, 0.8, 1))
    out.append(geo.box("bottom", (1160, y1 - 706, 3), (0, (y1 + 700) / 2, z), g, 0))
    out.append(geo.box("fill_works", (1150, y1 - 716, h - 8), (0, (y1 + 706) / 2, z + 4), m["cd_void"], 0))
    # cable socket on the left pedestal
    p = -(x - w)
    out.append(geo.box("socket", (52, 62, 62), (p + 26, 215, 362), m["cd_alu"], 2, 1))
    out.append(geo.cylinder("socket", 20, 180, 185, "y", m["cd_brass"], (p + 27, 393), 18, 1))
    out.append(geo.cylinder("socket", 13, 178.4, 181, "y", m["cd_dark"], (p + 27, 393), 16))
    return out


def rear_doors(m):
    y1, z = PEDESTAL[3], 95.0
    out = {}
    for s, n in ((-1, "left"), (1, "right")):
        ob = [geo.box("door", (581, 16, UNDER - z - 4), (s * 292, y1 + 8.5, z), m["grey"], 2, 2)]
        ob.append(geo.cylinder("lock", 11, y1 + 15, y1 + 20, "y", m["cd_steel"], (s * 28, 400), 12))
        out["panel_rear_" + n] = {"of": "console", "parts": ob, "pivot": (s * 583, y1 + 16, 360), "axis": (0, 0, 1), "deg": -s * 60, "order": 1}
    return out


def lean(u, d):
    """Side view of the housing: u along its face, d behind it, as y, z."""
    a = math.radians(TILT)
    return (A[0] + u * math.sin(a) + d * math.cos(a), A[1] + u * math.cos(a) - d * math.sin(a))


def housing(m):
    """Sheet metal behind the bezel: two sides, top, back and floor."""
    c = m["cream"]
    b0, b1, r1, r0 = lean(12, 46), lean(FACE - 3, 46), (1287.0, 1066.0), (1321.0, 772.0)
    t = 3.0
    out = [geo.prism("cover", [b0, r0, r1, b1], "x", *sorted((s * (HALF - 1.5), s * (HALF - 1.5 - t))), c, 0.8, 1) for s in (-1, 1)]
    n = (r1[0] - b1[0], r1[1] - b1[1])
    q = math.hypot(*n)
    d = (n[1] / q * t, -n[0] / q * t)
    w = HALF - 1.5 - t
    out.append(geo.prism("cover", [b1, (b1[0] + d[0], b1[1] + d[1]), (r1[0] + d[0], r1[1] + d[1]), r1], "x", -w, w, c, 0.6, 1))
    out.append(geo.prism("cover", [r0, r1, (r1[0] - 3, r1[1]), (r0[0] - 3, r0[1])], "x", -w, w, c, 0.6, 1))
    out.append(geo.prism("cover", [b0, r0, (r0[0], r0[1] + 3), (b0[0], b0[1] + 3)], "x", -w, w, c))
    out.append(geo.box("shade", (2 * HALF - 60, 840, A[1] - TOP + 8), (0, 860, TOP - 2), m["cd_void"], 0))  # it stands on a lower base
    for s in (-1, 1):  # fasteners of the back: no photo shows them
        out.append(geo.cylinder("lock", 9, 1296, 1312, "y", m["cd_steel"], (s * 480, 900), 10))
    return out


def bezel(m):
    """Aluminium frame, grooved dark panel, the hood with its plate, the sloping cover below."""
    h, w = HALF, 30.0
    k, a = m["cd_bezel"], m["cd_alu"]
    g = 0.25
    out = []
    for s in (-1, 1):
        q = [(s * h, 0), (s * (h - w), 0), (s * (h - w), FACE - w - g), (s * h, FACE - g)]
        out.append(geo.prism("rim", q, "y", 0, 78, a, 1.0, 2))
    out.append(geo.prism("rim", [(-h, FACE), (-h + w, FACE - w), (h - w, FACE - w), (h, FACE)], "y", 0, 46, a, 1.0, 2))
    out.append(geo.box("rim", (2 * (h - w) - 0.5, 34, 5), (0, 20, 0), a, 0.8, 1))
    z, d, _ = PANEL
    i = h - w - 0.2
    out.append(geo.hull("ledge", [(-i, 6, 5), (i, 6, 5), (i, 40, 5), (-i, 40, 5)], [(-i, d - 1, z + 1), (i, d - 1, z + 1), (i, d + 20, z + 1), (-i, d + 20, z + 1)], m["cd_ledge"]))
    on_face(out)
    # the panel
    top = FACE - w - z + 1.5
    ww, hh, r, cz = HOOD
    mid, shade = geo.box("panel", (ww + 10, 5, top), (0, 2.5, 0), k, 0), geo.box("shade", (2 * i, 3, top), (0, 14, 0), m["cd_void"], 0)
    for ob in (mid, shade):
        geo.cut(ob, [geo.prism("c", geo.rrect(ww, hh, r, 8, 0, cz), "y", -10, 30, k)])
    p = [mid, shade]
    n, x0 = 16, ww / 2 + 5.1
    step = top / n
    for s in (-1, 1):
        p += [geo.box("plank", (i - x0, 9, step - 1.0), (s * (x0 + i) / 2, 4.5, step * j + 0.5), k, 0.6, 1) for j in range(n)]
    pw, ph, pr, pd = PLATE

    def ring(b, c, q, y):
        return geo.xz(geo.rrect(b, c, q, 8, 0, cz), y)

    p.append(geo.loft("hood", [ring(ww + 5, hh + 5, r + 2, 0.5), ring(ww + 4, hh + 4, r + 2, -3), ring(ww, hh, r, -4), ring(ww - 5, hh - 5, r - 2, -2), ring(pw + 6, ph + 6, pr + 3, pd - 3), ring(pw, ph, pr, pd)], k, False, False))
    plate = geo.box("plate", (pw + 8, 8, ph + 8), (0, pd + 4, cz - ph / 2 - 4), k, 0)
    geo.cut(plate, [geo.cylinder("c", TUBE_R, pd - 20, pd + 30, "y", k, (s * TUBE_X, cz), 48) for s in (-1, 1)])
    return out + on_panel([*p, plate, geo.box("fill_back", (pw, 2, ph), (0, pd + 60, cz - ph / 2), m["cd_void"], 0)])


def tubes(m):
    """Both pictures as one object; the left tube shows the left half of the file. The edge of the glass lies behind the plate."""
    out = []
    size, radius, pd = 2 * TUBE_R + 6, 285.0, PLATE[3]
    sag = radius - math.sqrt(radius**2 - (size / 2) ** 2)
    for i, s in enumerate((-1, 1)):
        glass, edge = geo.crt_face(size, size, radius, pd + 5 - sag, HOOD[3], (size, size), m["screen"], m["tube"], 8, corner=size / 2 - 3)
        geo.bpy.data.objects.remove(edge)
        geo.one_surface([glass])
        for lp in glass.data.uv_layers["art"].data:
            lp.uv = ((lp.uv[0] + i) / 2, lp.uv[1])
        geo.move(glass, (s * TUBE_X, 0, 0))
        out += on_panel([glass])
    return geo.join(out, "screen")


def keys(m, arts):
    u = kb.U

    def line(x, y, names):
        return [(x * u + i * u, y * u, c, y) for i, c in enumerate(names)]

    spec = line(0, 0, [*"0123456789", "", "=", ""]) + line(0.5, 1, "QWERTYUIOP+-")
    spec += line(-0.25, 2, ["BKSP", *"ASDFGHJKL*/"]) + line(0.25, 3, ["CR", *"ZXCVBNM,.()"])
    ks = []
    for x, y, s, r in spec:
        ks.append(kb.Key(x, y, u, u, (), "a", r, 0.5))
        ks[-1].rect = arts["key" + s]
    bar = kb.Key(1.75 * u, 4 * u, 8.9 * u, u, (), "a", 4, 0.0)
    bar.rect = arts["key"]
    grey = arts["flat"]["cd_key"]
    kw = {"sculpt": {0: (1.5, 8), 1: (0.5, 5), 2: (0.0, 2), 3: (0.0, 0), 4: (0.0, 0)}, "height": 13.0, "r_top": 1.8, "back": 1.0, "seg": 2, "plain": True}
    caps = [kb.caps("caps", ks, {"a": m["print"]}, grey, (6.4, 6.4), **kw), kb.caps("caps_bar", [bar], {"a": m["print"]}, grey, (8, 9.5), **kw)]
    f0, f1, _, _ = WELL
    k = 24.0 / (f1 - f0 - 8)
    y = 274.0
    for c in caps:
        geo.move(c, (-6.35 * u, 0, 0))
        kb.tilt_onto(c, math.degrees(math.atan(k)), y, 702.3 + (y - f0 - 8) * k)
    return caps


def plate(m, arts):
    """The small plate that stands on the front edge of the housing."""
    y, z = lean(FACE, 62)
    z += 0.5
    return [geo.box("sign", (262, 10, 38), (12, y, z), m["cd_alu"], 1.2, 1), geo.decal("print", 261, 37.2, (12, y - 5.2, z + 19), (1, 0, 0), (0, 0, 1), m["print"], arts["console_plate"])]


def build(m, arts):
    """(fixed parts, keycaps, rear doors, glass), all in place."""
    fixed = [*desk(m), *well(m), *base(m), *housing(m), *bezel(m), *plate(m, arts)]
    caps, doors, glass = keys(m, arts), rear_doors(m), tubes(m)
    at = (0, lay.CONSOLE_Y, 0)
    place([*fixed, *caps, glass], at)
    for d in doors.values():
        place(d["parts"], at)
        d["pivot"] = tuple(p + q for p, q in zip(d["pivot"], at, strict=True))
    return fixed, caps, doors, glass
