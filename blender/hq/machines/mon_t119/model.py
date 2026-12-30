"""IBM T119, type 4944, 19-inch flat display (December 2005), on its own beside the p5 550Q. Desk frame: origin on the desk under the
middle of the foot, front -Y, millimetres.

Size 418 x 444 x 246 mm (width, height, depth) and the panel 1280 x 1024 at 0.294 mm MEASURED, from IBM's own page. Front and stand SCALED
from IBM's one picture of it, taken at an angle; back, sockets and the lamp ESTIMATE, no picture of the rear was found.
"""

import math

import art as pic
import commodore as cbm
import geo
import pipeline as pl
import ports
from machines.ultra20 import ports as up
from machines.ultra20 import ports_art as upa
from parts import mark

from machines.p5550q import art as p5
from machines import paint
from machines.dim8100.live import tag
from machines.shared.ibm_live import gather

W, TOP, D = 418.0, 444.0, 246.0
PANEL = (376.4, 301.2)
LOW = 80.0  # lower edge of the head
CZ = TOP - 22.0 - PANEL[1] / 2
FACE = -64.0  # depth of the bezel
RIM, THICK = 22.0, 58.0
TILT = -4.0  # degrees, leaning back
AXIS = (0, 22.0, 60.0)  # hinge
CEIL = 150.0  # roof of the recess with the sockets
SOCKETS = {"power": 78.0, "dvi": -22.0, "vga": -86.0}
SOCKET_Y = FACE + 42.0
BACK, UP = (-1, 0, 0), (0, 0, 1)
PAINT = {
    "dark": "#151617",
    "black": "#1c1d1f",
    "void": "#060607",
    "greenoff": "#2c3b30",
    "button": "#313336",
    "badge": "#26272a",
}
LAMP = {"lamp_monitor": {"on": "#4be36a"}}


def icons(kind):
    f = upa.Face(5, 4, (160, 163, 168, 0), 16)
    c = (160, 163, 168, 255)
    if kind == "power":
        f.line([(0, 0.2), (0, 1.6)], c, 0.35)
        f.line(
            [
                (1.25 * math.cos(math.radians(120 + 12.5 * i)), 1.25 * math.sin(math.radians(120 + 12.5 * i)) - 0.2)
                for i in range(25)
            ],
            c,
            0.35,
        )
    elif kind == "menu":
        for z in (-0.9, 0, 0.9):
            f.line([(-1.2, z), (1.2, z)], c, 0.35)
    elif kind == "input":
        f.line([(-1.6, 1.0), (1.6, 1.0), (1.6, -1.0), (-1.6, -1.0), (-1.6, 1.0)], c, 0.3)
        f.line([(-0.7, 0), (0.7, 0)], c, 0.35)
    else:
        s = 1 if kind == "right" else -1
        f.poly([(-0.9 * s, 1.2), (-0.9 * s, -1.2), (1.1 * s, 0)], c)
    return f.done()


KEYS = ("input", "menu", "left", "right", "power")


def art(a):
    from machines.mon_t119 import screen as mon_t119_screen

    mon_t119_screen.draw()
    out = {"swatch": {}}
    dt, at = pic.Atlas(512, 256, pad=6), pic.Atlas(1024, 256, bg=(20, 21, 22, 255), pad=6)
    for name, im, atlas in (
        ("ibm", p5.ibm(p5.SILVER, 400), dt), *((k, icons(k), dt) for k in KEYS), ("cross", upa.cross(10), dt),
        ("vga", p5.vga_face(), at), ("dvi", upa.dvi(), at),
    ):  # fmt: skip
        out[name] = (atlas.add(im), im.width / im.height)
    for n, c in PAINT.items():
        r = at.add(pic.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    dt.im.save(f"{a}/t119_decals.png")
    at.im.convert("RGB").save(f"{a}/t119_prints.png")
    return out


def materials(a):
    m = {
        "shell": pl.material("shell", "#26282a", 0.48, grain=a, normal=0.15),
        "steel": pl.material("steel", "#c2c4c4", 0.3, 0.9),
        "decal": pl.material("decal", "#ffffff", 0.4, tex=f"{a}/t119_decals.png", blend=True),
        "print": pl.material("print", "#ffffff", 0.45, tex=f"{a}/t119_prints.png"),
        "screen": pl.material("screen", "#050608", 0.5),
        "tube": pl.material("tube", "#0b0c0e", 0.35),
    }
    return m | {k: pl.material(k, c, 0.5) for k, c in PAINT.items()}


def loop(w, h, r, y, z, seg=5):
    return geo.xz(geo.rrect(w, h, r, seg, 0, z), y)


def head(m, arts):
    s, mid, h = m["shell"], (TOP + LOW) / 2, TOP - LOW
    pw, ph = PANEL
    y = FACE
    rings = [loop(W, h, 6, y + RIM, mid), loop(W, h, 6, y + 2.6, mid), loop(W - 1.4, h - 1.4, 5.4, y + 0.7, mid), loop(W - 5, h - 5, 4, y, mid),
             loop(pw + 5, ph + 5, 1.6, y + 0.2, CZ), loop(pw + 1, ph + 1, 0.6, y + 2.6, CZ), loop(pw, ph, 0.4, y + 4.2, CZ)]  # fmt: skip
    out = [geo.loft("bezel", rings, s, False, False)]
    z = LOW + 180
    back = [loop(W - 3, h - 3, 6, y + RIM - 0.2, mid), loop(W - 3, h - 3, 6, y + RIM + 1.4, mid), loop(W - 7, h - 7, 6, y + RIM + 1.4, mid), loop(W - 9, h - 9, 6, y + RIM + 7, mid),
            loop(330, 262, 22, y + THICK - 4, z), loop(322, 254, 20, y + THICK, z)]  # fmt: skip
    shell = geo.loft("shell", back, s, False, True)
    geo.shade(shell, math.radians(28))
    # vents: rows of slots at the top and beside the arm
    slots = [geo.box("c", (3.0, 12, 24), (-126 + 7 * i, y + THICK, 354), None, 0) for i in range(37)]
    geo.cut(shell, slots, m["void"])
    geo.cut(shell, [geo.box("c", (250, 60, 60), (0, y + 30 + 30, CEIL - 60), None, 0)], m["dark"])
    out.append(shell)
    out.append(geo.box("board", (pw + 6, 1.5, ph + 6), (0, y + 6, CZ - ph / 2 - 3), m["void"], 0))
    x = W / 2
    for q in (-1, 1):  # joint between the side strips and the chin
        out.append(
            geo.box(
                "joint",
                (x - pw / 2 - 3.4, 0.5, 0.5),
                (q * (x + pw / 2 + 1.4) / 2, y + 0.2, CZ - ph / 2 - 3),
                m["void"],
                0,
            )
        )
        out.append(
            geo.box("joint", (0.4, RIM - 3, 0.5), (q * (x - 0.1), y + RIM / 2 + 1, CZ - ph / 2 - 3), m["void"], 0)
        )
    out.append(mark(m, arts, "ibm", 11.0, (0, y - 0.05, TOP - 11.2)))
    # five flat keys in a shallow trough of the chin
    bz = LOW + 16.0
    out.append(geo.box("trough", (139, 0.6, 7.2), (8, y + 0.25, bz - 3.6), m["dark"], 0.2, 1))
    for i, k in enumerate(KEYS):
        kx = -48.0 + 26.0 * i
        out.append(geo.box("key", (21.0, 2.2, 5.0), (kx, y + 0.3, bz - 2.5), m["button"], 0.6, 1))
        out.append(mark(m, arts, k, 3.4, (kx, y - 0.05, bz + 8.0)))
    lens = geo.cylinder("lamp", 1.2, y - 0.35, y + 0.6, "y", m["greenoff"], (71.5, bz), 12)
    out += tag("lamp_monitor", lens)
    return out


def sockets(m, arts):
    out = [geo.box("roof", (248, 26, 1.2), (0, FACE + 43, CEIL - 0.7), m["steel"], 0)]

    def down(parts, x):
        for p in parts:
            geo.move(p, (x, SOCKET_Y, CEIL - 0.7), (-90, 0, 0))
        return parts

    x = SOCKETS
    inlet = geo.prism("inlet", geo.rrect(28, 22, 1.4, 2), "y", -1, 2.4, m["black"], 0.4, 1)
    geo.cut(inlet, [geo.prism("c", ports.iec_outline(24, 17, 5.0), "y", -0.6, 9, None)], m["void"])
    out += down([inlet, *ports.blades({"steel": m["steel"]}, 0, 0, 0)], x["power"])
    dvi = up.chamfer(0, 0, 24.4, 7.2, 0.7, 1.7)
    out += down(
        [
            up.shell(m, dvi, 0.9, -0.5, 5.4, 1.4),
            up.plate(m, arts, "dvi", dvi, 4.1),
            *up.standoff(m, -16.4, 0, 0),
            *up.standoff(m, 16.4, 0, 0),
        ],
        x["dvi"],
    )
    return out + down(ports.dsub(m, arts, 9, 0, 0, 0, "vga", posts=True), x["vga"])


def lean(parts):
    """The head and what hangs on it, leaning back about the hinge."""
    for p in parts:
        geo.move(p, (0, 0, 0), (TILT, 0, 0), AXIS)
    return parts


def ring(w, d, z, r, seg=7):
    return geo.xy(geo.rrect(w, d, r, seg), z)


def foot(m, n=16, seg=9):
    """Loop of flattened tube, 300 x 246 mm."""
    w, d, a, b = 300.0, D, 13.0, 9.0  # half width and half height of the tube
    loops = []
    for i in range(n):
        t = 2 * math.pi * i / n
        q = 2 * a * (1 - math.cos(t)) / 2
        loops.append(ring(w - 2 * q, d - 2 * q, b + 0.6 + b * math.sin(t), max(62 - q, 8), seg))
    return geo.loft("foot", loops, m["shell"], False, False, True)


def stand(m):
    s = m["shell"]
    out = [foot(m)]
    pad = [(104, 13), (108, 22), (104, 33), (60, 34), (12, 27), (10, 22), (14, 20), (60, 24), (92, 18)]
    out.append(geo.prism("pad", pad, "x", -58, 58, s, 1.6, 2))
    out.append(geo.prism("pad", [(88, 6), (118, 6), (118, 16), (104, 31), (90, 26)], "x", -50, 50, s, 1.2, 1))
    # hinge barrel and the arm that goes up behind the head
    y, z = AXIS[1] + 34, 44.0
    out.append(geo.cylinder("barrel", 12.0, -52, 52, "x", s, (y, z), 20, 1.0))
    arm = [
        (y - 11, z + 2),
        (y + 11, z + 4),
        (y - 4, 150),
        (y - 8, 250),
        (y - 14, 256),
        (FACE + THICK + 0.5, 256),
        (FACE + THICK + 0.5, 140),
        (y - 26, 92),
    ]
    out.append(geo.prism("arm", arm, "x", -46, 46, s, 2.0, 2))
    return out


def far(k):
    mid, h, y = (TOP + LOW) / 2, TOP - LOW, FACE
    rings = [loop(*PANEL, 0.4, y + 4.6, CZ, 1), loop(PANEL[0] + 5, PANEL[1] + 5, 1.6, y + 0.2, CZ, 1), loop(W - 5, h - 5, 4, y, mid, 1), loop(W, h, 6, y + 2.6, mid, 1), loop(W, h, 6, y + RIM, mid, 1),
             loop(W - 9, h - 9, 6, y + RIM + 7, mid, 1), loop(324, 256, 20, y + THICK, LOW + 180, 1)]  # fmt: skip
    q = AXIS[1] + 34
    out = lean([geo.loft("f", rings, k)])
    out += [
        foot({"shell": k}, 6, 3),
        geo.prism("f", [(108, 14), (104, 33), (60, 34), (12, 27), (14, 20), (60, 22)], "x", -58, 58, k),
    ]
    return [
        *out,
        geo.prism(
            "f",
            [
                (q - 11, 32),
                (q + 11, 32),
                (q + 11, 48),
                (q - 4, 150),
                (q - 14, 256),
                (FACE + THICK + 0.5, 256),
                (FACE + THICK + 0.5, 140),
                (q - 26, 92),
            ],
            "x",
            -46,
            46,
            k,
        ),
    ]


def build(a, arts):
    m = materials(a)
    glass, border = geo.crt_glass(*PANEL, 0, FACE + 3.8, CZ, PANEL, m["screen"], m["tube"])
    parts = head(m, arts) + sockets(m, arts) + [border]
    lean([*parts, glass])
    parts += stand(m)
    cbm.swatch(parts, arts["swatch"], m["print"])
    return {
        "controls": gather({"monitor": parts}, LAMP, {}),
        "groups": {"monitor": parts}, "glass": glass, "ground": paint(m["shell"]), "noao": (),
        "far": lambda: far(m["shell"]), "far_size": 2048, "ao_size": {"monitor": (2048, 2048)},
    }  # fmt: skip
