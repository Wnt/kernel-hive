"""Apple Multiple Scan 20 Display (M1823, 1994), 20-inch Trinitron. Companion model ("part"). Origin on the desk at the middle of the
footprint, front -Y, mm.

474 x 474 x 501.5 mm are Apple's own. The front was measured from video frames whose cameras were solved together, the rear cover from
the exploded view of the service manual. Sources and grades: sources.md. Rear cover: rear.py; stand and leads: stand.py."""

import math

import commodore as cbm
import geo
import pipeline as pl
from parts import mark

from machines import paint
from machines.mon_ms20 import art as mon_ms20_art, rear as mon_ms20_rear, stand as mon_ms20_stand
from machines.dim8100.live import tag
from machines.shared.ibm_live import gather

W, H, LOW = 474.0, 397.3, 76.7  # front moulding and the height of its lower edge
EDGE, BOW = -227.25, 23.5  # y of the front's corners; its middle stands so much further out
SEAM = EDGE + 138.0
MID = LOW + H / 2
OPEN, OZ = (398.0, 298.5), 277.5
MOUTH = (395.0, 296.0)  # where the frame meets the glass
RASTER, CZ = (380.0, 285.0), 275.4
TUBE = (EDGE - 18.2, 908.0, 0.0)  # apex, radius sideways, straight up and down
CHIN, CZ0, CZ1 = 310.0, 59.8, 77.3
SET = 5.8  # the chin lies so far behind the front
ROW, SIGNS = 67.0, 72.7  # heights of the buttons and lamps, and of the signs over them
LAMPS = (("color", -98.1), ("convergence", -85.9), ("rotation", -73.7), ("size", -61.6), ("centering", -49.4))
SPLIT = 118.4  # where the power button starts


def art(a):
    return mon_ms20_art.artwork(a)


def materials(a):
    sheet = f"{a}/ms20_print.png"
    m = {
        "paint": pl.material("paint", "#cfccc2", 0.56, grain=a, normal=0.24),
        "print": pl.material("print", "#ffffff", 0.52, tex=sheet),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=sheet, blend=True),
        "steel": pl.material("steel", "#bcbdbb", 0.38, 0.85),
        "screen": pl.material("screen", "#1c2224", 0.1),
        "tube": pl.material("tube", "#1c2224", 0.1),
    }
    m["plate"] = m["print"]
    return m | {n: pl.material(n, c, 0.5) for n, c in mon_ms20_art.SWATCH.items()}


def bow(x):
    return EDGE - BOW * (1 - (2 * x / W) ** 2)


def on_front(parts, x, z, back=0.0):
    """Turn parts made round the origin, facing -y, onto the bowed front."""
    deg = math.degrees(math.atan(8 * BOW * x / W**2))
    for o in parts:
        geo.move(o, (x, bow(x) + back, z), (0, 0, deg))
    return parts


def curved(w, h, r, cz, back, n=12, seg=4):
    return [(x, bow(x) + back, z) for x, z in geo.rrect_n(w, h, r, seg, n, 0, cz)]


def mouth(grow, dy, n=12, seg=4):
    return [
        (x, geo.tube_y(x, z, CZ, *TUBE) + dy, z)
        for x, z in geo.rrect_n(MOUTH[0] + grow, MOUTH[1] + grow, 1.6, seg, n, 0, OZ)
    ]


def face(m, n):
    return geo.crt_face(410, 314, TUBE[1], TUBE[0], CZ, RASTER, m["screen"], m["tube"], n, TUBE[2], 3.0)


def front(m, arts):
    g = m["paint"]
    loops = [
        mouth(0, 1.2),
        mouth(0, -0.5),
        curved(OPEN[0] - 1.6, OPEN[1] - 1.6, 1.8, OZ, 1.4),
        curved(*OPEN, 2.0, OZ, 0.3),
        curved(OPEN[0] + 1.6, OPEN[1] + 1.6, 2.6, OZ, 0),
    ]
    for a, b, y in (
        (4, 10.5, 0),
        (2, 9.2, 0.9),
        (0.6, 7.4, 2.9),
        (0, 5, 6.6),
        (0, 0.6, 17),
        (0, 0, 20),
    ):  # small round; a slope below
        loops.append(curved(W - 2 * a, H - a - b, 12 - a, MID + (b - a) / 2, y))
    back = geo.rrect_n(W, H, 12, 4, 12, 0, MID)
    loops += [geo.xz(back, SEAM - 0.8), geo.xz(geo.rrect_n(W - 1.6, H - 1.6, 11.2, 4, 12, 0, MID), SEAM)]
    body = geo.loft("bezel", loops, g, False, True)
    geo.shade(body, math.radians(34))
    glass, edge = face(m, 12)
    edge.name = "caps_tube_border"  # not "tube_edge": build() makes the far tube in one piece; "caps" keeps its normals
    gasket = geo.loft("gasket", [mouth(1, -0.3), mouth(-1.8, -0.3), mouth(-2.2, 0.4)], m["void"], False, False)
    apple = on_front([mark(m, arts, "apple", 13.2, (0, -0.1, 0))], 0, LOW + 30.3)
    return [body, edge, gasket, *apple], glass


def strip(x0, x1, d0, d1, n):
    """Plan between two lines that follow the bow."""
    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    return [(x, bow(x) + d0) for x in xs] + [(x, bow(x) + d1) for x in reversed(xs)]


def chin(m, arts):
    g, half = m["paint"], CHIN / 2
    back = [(half, SEAM - 30), (-half, SEAM - 30)]
    xs = [-half + CHIN * i / 20 for i in range(21)]
    body = geo.prism("chin", [(x, bow(x) + SET) for x in xs] + back, "z", CZ0, CZ1 + 8, g)
    top = CZ1 - 5.0  # over the power button the chin runs on as a ledge
    geo.cut(body, [geo.prism("s", strip(SPLIT, half + 6, SET - 9, SET + 7, 6), "z", CZ0 - 4, top, None)], m["line"])
    geo.bevel(body, 1.0, 2, 50)
    out = [body]
    button = geo.prism("power", strip(SPLIT + 0.5, half - 0.1, SET - 0.4, SET + 8, 6), "z", CZ0 + 0.1, top - 0.5, g)
    geo.bevel(button, 0.7, 2, 50)
    sign = on_front([mark(m, arts, "i_power", 4.6, (0, -0.5, 0))], 139.5, ROW, SET)
    out += tag("button_power", button, *sign)

    def lens(name, x, tone, w=4.2, h=1.5, proud=0.25):
        return tag(
            name, *on_front([geo.box("lens", (w, 2.4, h), (0, 1.2 - proud, -h / 2), m[tone], 0.4, 1)], x, ROW, SET)
        )

    for n, x in LAMPS:
        out += on_front([mark(m, arts, "i_" + n, 5.0, (0, -0.08, 0))], x, SIGNS + 0.3, SET)
        out += lens("lamp_" + n, x, "lampoff")
    out += on_front([mark(m, arts, "i_standby", 4.6, (0, -0.08, 0))], 107.0, ROW, SET)
    out += lens("lamp_standby", 113.4, "lampoff")
    out += lens("lamp_monitor", 124.6, "ledoff", proud=0.65)
    out += keys(m, arts)
    return out


def keys(m, arts):
    """The wide buttons, the small round one and the hole of the reset switch."""
    g, out = m["paint"], []

    def key(x0, x1, sign, parts):
        x, w = (x0 + x1) / 2, x1 - x0
        out.extend(on_front([geo.box("keygap", (w + 0.7, 0.5, 5.5), (0, 0.2, -2.75), m["line"], 0)], x, ROW - 0.4, SET))
        size = (w - 0.35 * (parts - 1)) / parts
        for i in range(parts):
            at = -w / 2 + size / 2 + i * (size + 0.35)
            out.extend(on_front([geo.box("key", (size, 6, 4.8), (at, 0.4, -2.4), g, 1.3, 2)], x, ROW - 0.4, SET))
        if parts == 2:
            for s, n in ((-1, "i_minus"), (1, "i_plus")):
                out.extend(on_front([mark(m, arts, n, 3.0, (s * w / 4, -2.68, 0))], x, ROW - 0.4, SET))
        out.extend(on_front([mark(m, arts, sign, 5.0, (0, -0.08, 0))], x, SIGNS + 0.5, SET))

    key(-26.0, -4.5, "i_command", 1)
    key(9.6, 41.6, "i_sun", 2)
    key(55.1, 87.2, "i_contrast", 2)
    out.extend(on_front([geo.cylinder("reset", 1.1, -0.06, 1, "y", m["void"], (0, 0), 12)], -141.0, ROW, SET))
    small = [
        geo.cylinder("ringgap", 2.3, -0.06, 1, "y", m["line"], (0, 0), 18),
        geo.cylinder("control", 1.9, -0.9, 1, "y", g, (0, 0), 18, 0.4),
    ]
    out.extend(on_front(small, -125.0, ROW, SET))
    for n, x in (("i_reset", -141.0), ("i_control", -125.0)):
        out.extend(on_front([mark(m, arts, n, 3.9, (0, -0.08, 0))], x, SIGNS + 0.3, SET))
    return out


def far(m):
    g = m["paint"]
    loops = [
        mouth(0, 1.0, 3, 1),
        curved(*OPEN, 2, OZ, 0, 3, 1),
        curved(W - 5, H - 12, 10, MID + 4, 0.4, 3, 1),
        curved(W, H, 12, MID, 14, 3, 1),
    ]
    loops += mon_ms20_rear.far_loops()
    body = geo.loft("far_body", loops, g, False, True)
    mon_ms20_rear.far_bay(body, g)
    half = CHIN / 2
    chin_ = geo.prism(
        "far_chin",
        [(x, bow(x) + SET) for x in (-half, -half / 2, 0, half / 2, half)] + [(half, SEAM - 30), (-half, SEAM - 30)],
        "z",
        CZ0,
        CZ1 + 6,
        g,
    )
    return [body, chin_, *mon_ms20_stand.far(m)]


def build(a, arts):
    m = materials(a)
    parts, glass = front(m, arts)
    parts += chin(m, arts) + mon_ms20_rear.rear(m, arts) + mon_ms20_stand.stand(m, arts)
    tube = geo.join(face(m, 5), "far_tube")  # picture and border in one mesh: one draw
    geo.one_surface([glass, next(p for p in parts if p.name.startswith("caps_tube_border")), tube])
    pl.order_layers(tube, ("art",))
    light = tube.data
    geo.bpy.data.objects.remove(tube)

    def shell():
        glass.data = light  # build.py calls this after the near file is written
        return far(m)

    cables = mon_ms20_stand.leads(m, arts)
    for g in (parts, cables):
        cbm.swatch(g, arts["swatch"], m["print"])
    groups = {"monitor": parts, "cables": cables}
    about = {
        "lamp_monitor": {"on": "#5fe02c"},
        "lamp_standby": {"on": "#ffb52e"},
        "button_power": {"press": (0, 1.2, 0)},
    }
    about |= {"lamp_" + n: {"on": "#5fe02c"} for n, _ in LAMPS}
    return {
        "groups": groups, "controls": gather(groups, about, {}), "glass": glass, "ground": paint(m["paint"]), "noao": (),
        "far": shell, "far_size": 2048, "ao_size": {"monitor": (2048, 2048), "cables": (512, 512)}, "under": 60,
    }  # fmt: skip
