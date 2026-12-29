"""Doors of the AlphaServer GS320: three bowed ones at the front with their crescent openings, silver bands, latches and the operator
control panel, three plain perforated ones at the rear. Which section stands where: gs320_shape.BANDS and gs320.sources.md."""

import math

import geo
import ports

from machines.gs320_live import tag
from machines.gs320_shape import BACK, BANDS, CABS, INSET, TOP, Y1, bow, half, louvres, patch, section
from machines.onyx_shape import screws, slab

LATCH = 52.0  # from the left edge of a door to its latch
NAME = (-118.0, 150.0)  # left end of the machine's name from the right edge, its width
LENS = (172.0, 18.0, 62.0)  # half its width, upper and lower edge below the joint over the control panel


def _smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def waves(h):
    """Soft folds that run from the latch to the right and fade out, and the hollow round the latch."""
    z0, z1 = BANDS["mid"]
    zc, hz = (z0 + z1) / 2, (z1 - z0) / 2

    def f(x, z):
        u = x + h - LATCH
        v = (z - zc) / hz
        rim = _smooth((1 - abs(v)) / 0.3)
        run = _smooth((u + LATCH - 8) / 40) * (1 - _smooth((u - 40) / 200))
        fold = 3.4 * math.cos(v * 8.6 + 0.3 * u / 60) * run * rim
        q = (u / (30 if u < 0 else 58)) ** 2 + (v * hz / 19) ** 2
        return fold * _smooth((q - 0.6) / 1.2) - 7.0 * (1 - _smooth((q - 0.25) / 0.9))

    return f


def smile(h):
    """Control panel section: a rounded fold that hangs from both upper corners, the face below it a little further out."""
    z0, z1 = BANDS["ocp"]

    def f(x, z):
        u, d = abs(x) / h, z1 - z
        line = 8 + 66 * (1 - u**2)
        side = _smooth((u - 0.62) / 0.2) * _smooth((1 - u) / 0.08)
        fold = 3.2 * math.sin((d - 14) / 13.0) * side * _smooth(d / 14) * _smooth((62 - d) / 24)
        return fold + 1.6 * _smooth((d - line) / 7) * _smooth((z - z0) / 8)

    return f


def latch(m, cab):
    cx, h = half(cab)
    x, z = cx - h + LATCH, (BANDS["mid"][0] + BANDS["mid"][1]) / 2
    y = bow(LATCH - h, h)
    c = ports.circle
    p = [ports.turned("latch", [(c(15.5, 20), y + 9), (c(15.5, 20), y - 5), (c(14.6, 20), y - 6.4), (c(12, 20), y - 6.4)], m["black"], x, z),
         ports.turned("latch", [(c(12, 20), y - 6.4), (c(12.4, 20), y - 15), (c(11.4, 20), y - 16.6), (c(5.2, 20), y - 16.6)], m["black"], x, z),
         ports.turned("latch_lock", [(c(5.2, 14), y - 16.2), (c(4.6, 14), y - 17.0)], m["steel"], x, z, False, True)]  # fmt: skip
    return [*p, geo.box("latch_slot", (1.1, 0.5, 5.6), (x, y - 17.1, z - 2.8), m["black"], 0)]


def ink(m, arts, name, cab, x0, z0, w, tall=None, nu=6, out=0.4):
    """Print on the bowed face, from x0 (from the middle of the door) to the right."""
    rect, aspect = arts[name]
    cx, h = half(cab)
    t = tall or w / aspect

    def at(u, v):
        x = x0 + (u + 0.5) * w
        return (cx + x, bow(x, h) - out, z0 + (v + 0.5) * t)

    return geo.wrap_decal("d_" + name, at, m["decal"], rect, nu, 1)


def panel(m, arts):
    """The operator control panel: dark lens with three lamps, the display and the key switch, the closed flap over its buttons."""
    cx, h = half("power")
    z1 = BANDS["ocp"][1]
    w, top, low = LENS

    def face(x, out=1.2):
        return bow(x, h) - out - 1.0

    def edge(x):
        return top + 1.0 + (low - top - 1.0) * (1 - (x / w) ** 2)

    def lens(u, v, grow=0.0, out=1.2):
        x = (2 * u - 1) * (w + 2.4 * grow)
        d0, d1 = top - grow, top + (edge(max(-w, min(w, x))) - top) + grow
        return (cx + x, face(x, out), z1 - (d0 + (d1 - d0) * v))

    p = [
        patch("ocp_lens", lens, 18, 3, m["lens"]),
        patch("ocp_rim", lambda u, v: lens(u, v, 1.6, 0.6), 18, 3, m["black"]),
    ]
    c = ports.circle
    for name, dx in (("secure", -97), ("power", -83), ("halt", -69)):
        y, z = face(dx), z1 - 37
        p.append(
            ports.turned(
                "led_seat",
                [(c(4.0, 12), y + 0.4), (c(4.0, 12), y - 0.7), (c(2.9, 12), y - 0.7)],
                m["black"],
                cx + dx,
                z,
            )
        )
        p += tag(
            f"lamp_{name}",
            ports.turned(
                "led",
                [(c(2.9, 12), y - 0.2), (c(2.4, 12), y - 1.1), (c(1.2, 12), y - 1.5)],
                m["ledoff"],
                cx + dx,
                z,
                False,
                True,
            ),
        )

    def glass(u, v):
        x = -43 + 86 * u
        return (cx + x, face(x) - 0.5, z1 - 22 - 27 * v)

    p += tag("lamp_display_power", patch("ocp_display", glass, 4, 1, m["vfd"]))
    y, x, z = face(73), cx + 73, z1 - 41
    p += [ports.turned("key_ring", [(c(11, 20), y + 0.5), (c(11, 20), y - 1.6), (c(10, 20), y - 2.4), (c(8.2, 20), y - 2.4), (c(8.2, 20), y - 1.4)], m["black"], x, z),
          ports.turned("key_core", [(c(8.2, 20), y - 1.4), (c(7.6, 20), y - 1.9)], m["steel"], x, z, False, True), geo.box("key_slot", (1.5, 0.5, 8), (x, y - 2.0, z - 4), m["black"], 0)]  # fmt: skip
    for name, dx in (("s_lock", -97), ("s_power", -83), ("s_halt", -69), ("s_off", 59), ("s_on", 73), ("s_lock", 87)):
        p.append(ink(m, arts, name, "power", dx - 3, z1 - 11, 6, nu=1, out=1.0))
    for dx in (-55, 55):  # joints of the flap over the three push buttons
        p.append(ink(m, arts, "line", "power", dx - 0.45, z1 - (edge(dx) + 95) / 2, 0.9, 95 - edge(dx), 1, 2.0))
    return p


def _inside(m, cab, z0, z1, solid=False):
    """Black perforated steel over the inside of a front door, in two sheets."""
    cx, h = half(cab)
    a, b, y = cx - h + 2, cx + h - 2, BACK
    mid = (BANDS["mid"][0] + BANDS["mid"][1]) / 2
    p = [slab("door_back", a, b, y, y + 1.5, z0, z1, m["black"])]
    for s, t in ((112, mid - 16), (mid + 16, (1500 if cab == "power" else 1610))):
        if solid and s > 900:
            continue
        p.append(slab("door_mesh", a + 46, b - 46, y + 1.0, y + 2.6, s, t, m["meshd"]))
    for x in (a + 12, b - 12):
        p.append(slab("door_rib", x - 7, x + 7, y + 1, y + 2.6, 115, 1625, m["black"]))
    p.append(slab("door_rib", a + 20, b - 20, y + 1, y + 2.6, mid - 11, mid + 11, m["black"]))
    return p


def front(m, arts, cab):
    s, sl, v = m["silver"], m["slate"], m["void"]
    b = BANDS
    p = section("band", cab, *b["cap"], s, out=1.5, wide=1.5)
    if cab == "power":
        p += section("band_ocp", cab, *b["ocp"], s, relief=smile(half(cab)[1]), step=18, nz=12) + panel(m, arts)
        p += louvres("louvres", cab, 1323.5, b["upper"][1], sl, v) + louvres(
            "louvres", cab, b["upper"][0], 1322.0, sl, v
        )
    elif cab == "one":
        p += section("plain", cab, 1322.0, b["ocp"][1], sl) + section("plain", cab, b["upper"][0], 1320.5, sl)
    else:
        p += louvres("louvres", cab, 1323.5, b["ocp"][1], sl, v) + louvres("louvres", cab, b["upper"][0], 1322.0, sl, v)
    held = cab != "two"
    p += section(
        "band",
        cab,
        *b["mid"],
        s,
        out=0.8,
        relief=waves(half(cab)[1]) if held else None,
        step=20 if held else 62,
        nz=12 if held else 1,
    )
    p += (
        louvres("louvres", cab, 722.0, b["lower"][1], sl, v)
        + louvres("louvres", cab, 422.0, 720.5, sl, v)
        + louvres("louvres", cab, b["lower"][0], 420.5, sl, v)
    )
    p += section("foot_panel", cab, *b["foot"], sl) + _inside(m, cab, b["foot"][0] + 2, b["cap"][1] - 2, cab == "one")
    cx, h = half(cab)
    if (
        cab == "two"
    ):  # lip behind the gap to the middle door, ESTIMATED: that gap shows no daylight in Compaq's pictures
        p.append(slab("lip", cx + h - 6, cx + h + 44, BACK, BACK + 1.6, b["foot"][0] + 6, b["cap"][1] - 8, m["black"]))
    if held:
        p += latch(m, cab)
        p.append(ink(m, arts, "name", cab, h + NAME[0] - NAME[1] + 80, b["mid"][0] + 62, NAME[1], out=1.3))
    if cab == "one":
        p.append(ink(m, arts, "compaq", cab, -57, (b["cap"][0] + b["cap"][1]) / 2, 114, out=2.0))
    if cab == "power":  # the panel's electronics behind the door and the plug of its cable
        z = BANDS["ocp"][1]
        p += [slab("ocp_box", cx - 180, cx + 178, BACK + 1, BACK + 16, z - 96, z - 6, m["black"]), slab("ocp_card", cx - 100, cx - 20, BACK + 16, BACK + 17.5, z - 60, z - 10, m["white"], 0.5, 1),
              slab("ocp_plug", cx - 104, cx - 48, BACK + 17, BACK + 38, z - 78, z - 60, m["black"], 3), geo.decal("d_ports", 46, 20, (cx - 60, BACK + 17.7, z - 38), (-1, 0, 0), (0, 0, 1), m["decal"], arts["ports01"][0])]  # fmt: skip
    return p


def rear(m, cab):
    """Flat steel door, 48 mm deep, its panel perforated: the maker's plan and the view through it in the photo of a GS80."""
    a, b = CABS[cab]
    a, b, y0, y1, z0, z1 = a + INSET, b - INSET, Y1 + 2, 498.0, 62.0, 1688.0
    s = m["slate"]
    p = [slab("rear_frame", a, a + 42, y0, y1, z0, z1, s, 1.5, 1), slab("rear_frame", b - 42, b, y0, y1, z0, z1, s, 1.5, 1), slab("rear_frame", a + 42, b - 42, y0, y1, z0, z0 + 46, s, 0),
         slab("rear_frame", a + 42, b - 42, y0, y1, z1 - 46, z1, s, 0), slab("rear_frame", a + 42, b - 42, y0 + 6, y1 - 3, 850, 884, s, 0)]  # fmt: skip
    p.append(slab("rear_mesh", a + 40, b - 40, y1 - 9, y1 - 7, z0 + 44, z1 - 44, m["meshd"]))
    x = b - 22 if cab == "two" else a + 22
    p.append(
        ports.turned(
            "latch",
            [(ports.circle(13, 16), y1 - 1), (ports.circle(13, 16), y1 + 6), (ports.circle(10, 16), y1 + 8)],
            m["black"],
            x,
            940,
            False,
            True,
        )
    )
    return p + screws(
        m, [(a + 20, z0 + 22), (b - 20, z0 + 22), (a + 20, z1 - 22), (b - 20, z1 - 22)], y1, 3.4, 1.4, True
    )


def hinges(m):
    """Black brackets at the turning side of every front door: left on cabinet 2, right on the others."""
    p = []
    for cab, side in (("two", -1), ("one", 1), ("power", 1)):
        a, b = CABS[cab]
        x = a if side < 0 else b
        for z in (TOP - 62, 62):
            p += [
                slab("hinge", x - side * 6, x - side * 92, -451.6, -450, z, z + 44, m["black"]),
                geo.cylinder("hinge", 6, z + 8, z + 34, "z", m["black"], (x - side * 13, -462), 10),
                slab("hinge", x - side * 2, x - side * 6, -468, -450, z + 8, z + 34, m["black"]),
            ]
            p += screws(
                m, [(x - side * 76, z + 12), (x - side * 76, z + 32), (x - side * 40, z + 32)], -451.6, 4, 1.0, n=6
            )
    return p
