"""Commodore Amiga 500 (1987) desk set for the station amiga: US computer, 1084S-D colour
monitor (monitor.py), tank mouse, video, sound, mouse and power leads.

MEASURED   computer 474 W x 330 D x 62 H mm. Everything else, port by port: sources.md.

How the case comes apart (all in the group "system"):
  panel_lid        top half with grille, badge and lamps. Six screws underneath, then straight up 190 mm.
                   The keyboard stays on the bottom half. Order 1.
  panel_trapdoor   memory bay door underneath: 210 mm towards the user, flat on the desk. Order 1.
  panel_expansion  cover of the expansion port, left side: 70 mm outwards. Order 1.
"""

import math

import geo
import pipeline as pl
from commodore import plate, swatch
from commodore_live import named
from machines import paint, place
from machines.a500 import (
    art as a500_art, case as a500_case, keys as a500_keys, monitor as a500_monitor, ports as a500_ports
)
from parts import mark

try:
    from mathutils import Vector
except ImportError:
    Vector = None

LAMPS = ("ledpower", "leddrive")
AT_BOX, AT_MON, AT_MOUSE = (0, -222, 0), (0, 22, 0), (318, -214, 0)


def art(a):
    return a500_art.artwork(a, a500_keys.key_list(), a500_keys.size)


def materials(a):
    g = {"grain": a}
    plain = {n: pl.material(n, c, 0.6) for n, c in a500_art.SWATCH.items()}
    m = plain | {
        "case": pl.material("case", "#cbc2ae", 0.56, normal=0.2, **g),
        "mcase": pl.material("mcase", "#cbc4b5", 0.55, normal=0.2, **g),
        "bezel": pl.material("bezel", "#7f7a70", 0.55, normal=0.2, **g),
        "key": pl.material("key", "#ffffff", 0.45, tex=f"{a}/a500_keys.png", grain=a, normal=0.06),
        "steel": pl.material("steel", "#b6b7b4", 0.45, 0.85),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/a500_decals.png", blend=True),
        "plate": pl.material("flat", "#ffffff", 0.5, tex=f"{a}/a500_decals.png"),
        "screen": pl.material("screen", "#1a2420", 0.1),
        "tube": pl.material("tube", "#2c3236", 0.12),
    }
    m["key"]["flat"] = pl.srgb("#%02x%02x%02x" % a500_art.WHITE)[:3]  # what lies behind the front legends in the far bake
    return m


# --- rear of the computer ------------------------------------------------------

PORTS = (("1 JOYSTICK", 130.5, 9, True), ("2 JOYSTICK", 92.9, 9, True), ("DISK DRIVE", 15.8, 23, False), ("SERIAL PORT", -42.9, 25, True),
         ("PARALLEL PORT", -100.6, 25, False), ("RGB-VIDEO", -173.3, 23, True))  # fmt: skip
SOUND = (("R AUDIO", 67.6, 17.0), ("L AUDIO", 50.9, 17.0), ("MONO", -206.0, 19.3))
POWER = (-138.8, 20.3)
PZ = 15.7


def panel_y(z):
    """The port panel leans: y of its face at height z."""
    return 315.6 + (z + 3) * 3.4 / 44 - 165


def rear(low, m, arts):
    p, left = [], (-1, 0, 0)
    up = Vector((0, 3.4 / 44, 1)).normalized()

    def hole(tool):
        geo.cut(low, [tool], m["case"])

    y = panel_y(PZ)
    for name, x, pins, male in PORTS:
        w = 49.8 if name == "RGB-VIDEO" else a500_ports.DSUB[pins][2] + 1.0  # that opening is tighter
        hole(geo.box("h", (w, 20, 16.8), (x, y, 7.2), None, 0))
        s = [geo.box("shield", (w + 3, 0.8, 18.6), (0, -0.9, -9.4), m["alu"], 0), *a500_ports.socket(m, pins, male)]
        p += a500_ports.move(s, (x, y - 1.6, PZ))
        p.append(mark(m, arts, name, 3.5, (x, panel_y(4.4) + 0.07, 4.4), left, up))
    for name, x, z in SOUND:
        hole(geo.cylinder("h", 6.5, y - 9, y + 9, "y", None, (x, z), 24))
        p += a500_ports.move(a500_ports.phono(m, used=name != "MONO"), (x, y - 2.0, z))
        p.append(mark(m, arts, name, 3.5, (x, panel_y(4.4) + 0.07, 4.4), left, up))
    x, z = POWER
    hole(geo.prism("h", geo.rrect(17.8, 17.6, 1.8, 3, x, z), "y", y - 10, y + 10, None))
    p += a500_ports.move(a500_ports.square_power(m), (x, panel_y(z) - 1.4, z))
    p.append(mark(m, arts, "POWER", 3.5, (x, panel_y(4.4) + 0.07, 4.4), left, up))
    p.append(plate(m, arts, "sticker", 52, 24.5, (181.6, panel_y(15.2) + 0.08, 15.2), left, up))
    return p


def computer(m, arts):
    """(bottom half and what stays with it, top half, trapdoor, expansion cover)."""
    up, low = a500_case.halves(m)
    lip = a500_case.rim(m, up)
    a500_case.wells(up, m)
    lid = a500_case.deck(up, m) + a500_case.upper_details(up, m, arts)
    button, thumb, fills = a500_case.floppy(up, low, m)
    base, door, cover, more = a500_case.bottom(low, m, arts)
    base += rear(low, m, arts)
    geo.shade(up, math.radians(28))
    geo.shade(low, math.radians(28))
    # the lamps sit on the keyboard, under the slots of the lid
    lamps = [o for o in lid if o.name.split(".")[0] in LAMPS]
    lid = [o for o in lid if o not in lamps]
    return [low, *lip, *base, *button, *fills, *more, *lamps, *a500_case.core(m)], [up, *lid, *thumb], door, cover


# --- mouse -------------------------------------------------------------------


def mouse(m, arts):
    """Two-button tank mouse, 62 x 100 mm, lead at +y."""
    k, p = m["case"], []

    def lp(w, y0, y1, r, z):
        return geo.xy(geo.rrect(w, y1 - y0, r, 4, 0, (y0 + y1) / 2), z)

    p.append(geo.loft("under", [lp(58, -48, 48, 4, 1.2), lp(61, -49.6, 49.6, 5, 2.2), lp(62, -50, 50, 5, 9.6)], k))
    p.append(geo.loft("seam", [lp(61, -49.5, 49.5, 5, 9), lp(61, -49.5, 49.5, 5, 11)], m["groove"], False, False))
    body = [lp(62, -50, 50, 5, 10.2), lp(62, -50, 50, 5, 14.6), lp(61.2, -49.6, 49.6, 4.8, 15.6), lp(43.4, -24.8, 32.8, 1.6, 30.4), lp(41.8, -24.0, 32.0, 0.9, 31)]
    top = geo.loft("top", body, k)
    for s in (-1, 1):
        geo.cut(top, [geo.prism("w", geo.rrect(15.0, 25.0, 1.4, 2, s * 11.6, 30.0), "z", 18, 40, None)], m["void"])
        b = [geo.xy(geo.rrect(14.2, 24.2, 1.2, 2), 0), geo.xy(geo.rrect(14.2, 24.2, 1.2, 2), 11.6), geo.xy(geo.rrect(12.8, 21.4, 1.0, 2, 0, 0.8), 12.6)]
        p.append(geo.move(geo.loft("button", b, m["button"]), (s * 11.6, 30, 20.6), (-4.5, 0, 0)))
    p.append(top)
    # underneath: two screws by the lead, a felt strip, the label, the ball in its turning ring, a felt behind it
    for x in (-11.5, 11.5):
        p.append(geo.cylinder("screw", 2.7, 0.7, 2.2, "z", m["steel"], (x, 45.4), 14))
        for q in ((3.2, 0.7), (0.7, 3.2)):
            p.append(geo.box("cross", (*q, 0.1), (x, 45.4, 0.62), m["void"], 0))
    p.append(geo.box("rim", (34.6, 9.4, 0.9), (0, 29.2, 0.6), k, 0.3, 1))
    p.append(geo.box("pad", (32, 7, 0.8), (0, 29.2, 0), m["felt"], 0.2, 1))
    p.append(plate(m, arts, "under_mouse", 47, 14, (0, 16.4, 1.13), (-1, 0, 0), (0, 1, 0)))
    c = -13.5
    arc = [(21.6 * math.cos(math.radians(a)), c + 21.6 * math.sin(math.radians(a))) for a in range(-28, 209, 12)]
    drop = [*arc, (-14.4, -37.0), (-11.6, -40.0), (-4, -41.2), (4, -41.2), (11.6, -40.0), (14.4, -37.0)]
    p.append(geo.prism("ring", drop, "z", 0.9, 1.6, k, 0.2, 1))
    p.append(geo.cylinder("gap", 17.9, 0.85, 1.6, "z", m["groove"], (0, c), 28))
    p.append(geo.cylinder("disc", 17.3, 0.6, 1.6, "z", k, (0, c), 28))
    p.append(geo.cylinder("hole", 7.2, 0.55, 1.6, "z", m["void"], (0, c), 20))
    p.append(geo.loft("ball", [geo.xy(geo.rrect(2 * r, 2 * r, r * 0.999, 5, 0, c), z) for r, z in ((6.6, 1.5), (5.4, 0.5), (3.4, 0.2), (0.6, 0.06))], m["ball"]))
    felt = [(r * math.cos(math.radians(a)), c + r * math.sin(math.radians(a))) for r, a in
            [*((25.6, a) for a in range(-116, -63, 8)), (24.6, -61.5), (22, -58.5), (19.6, -60), *((18.7, a) for a in range(-64, -119, -8)), (19.6, -120), (22, -121.5), (24.6, -118.5)]]  # fmt: skip
    for s in (-1, 1):
        for i in range(8):
            p.append(geo.box("rib", (7.2, 0.7, 0.4), (s * 11.6, c - 5.3 + i * 1.5, 0.35), k, 0))
    p.append(geo.prism("pad", felt, "z", 0, 1.4, m["felt"]))
    r = a500_ports.relief(k, 48.5, 9.5, 6.0, 4.0, 4)
    return p + a500_ports.move(r, (0, 0, 11.5))


def mouse_plug(m, arts):
    """DE-9 plug of the mouse on a socket at y = 0; ribbed grip and a sunk C= on top."""
    k = m["case"]
    p, end = a500_ports.mouse_hood(m, k)
    p.append(mark(m, arts, "plug", 7.4, (0, 23.6, 6.86), (-1, 0, 0), (0, -1, 0)))
    p.append(geo.cylinder("sleeve", 4.4, end - 1, end + 19, "y", k, (0, 0), 14, 0.4))
    p.append(geo.cylinder("collar", 5.2, end + 17.6, end + 19.4, "y", k, (0, 0), 14, 0.4))
    return p, end + 19


ROUND = ("mlead", "video", "sound", "power", "mains")


# --- leads -------------------------------------------------------------------


def cables(m, arts):
    p = []
    bx, by = AT_BOX[0], AT_BOX[1]
    mx, my = AT_MON[0], AT_MON[1]
    lead, k = m["lead"], m["case"]
    y = by + panel_y(PZ) - 1.6
    # mouse lead into port 1
    x = bx + PORTS[0][1]
    q, end = mouse_plug(m, arts)
    p += a500_ports.move(q, (x, y, PZ))
    ax, ay = AT_MOUSE[0], AT_MOUSE[1]
    th = math.radians(-8)
    tip = (ax - math.sin(th) * 57, ay + math.cos(th) * 57, 11.5)
    p.append(geo.tube("mlead", [(x, y + end - 1, PZ), (x + 3, y + end + 13, 12), (x + 30, y + end + 21, 6.0), (x + 60, y + end + 12, 7.0), (x + 92, y + end - 4, 4.6), (258, -96, 2.6),
                                (292, -122, 2.8), (tip[0] - 3, tip[1] + 16, 7), (tip[0], tip[1] - 2, 11.5)], 2.3, k, 7, 5))  # fmt: skip
    # video lead: DB-23 at the computer, DE-9 at the monitor
    x = bx + PORTS[5][1]
    q, end = a500_ports.ribbed(m, 23, lead, 33)
    p += a500_ports.move(q, (x, y, PZ))
    ry = my + a500_monitor.PY - 1.6
    rx, rz = mx + a500_monitor.RGB[0], a500_monitor.RGB[1]
    q, e2 = a500_ports.ribbed(m, 9, lead, 25)
    p += a500_ports.move(q, (rx, ry, rz))
    p.append(geo.tube("video", [(x, y + end - 1, PZ), (x - 0.4, y + end + 10, 14.0), (x - 3, y + end + 24, 8.6), (x - 11, y + end + 42, 5.2), (x - 28, y + end + 68, 5), (-219, 95, 5), (-226, 210, 5), (-206, 345, 5),
                                (-120, 404, 5.2), (-30, 408, 9), (rx - 2, ry + e2 + 17, 18), (rx, ry + e2 - 1, rz)], 4.9, lead, 8, 6))  # fmt: skip
    # sound: two thin leads side by side round the other flank
    for i, (px, (jx, jz, col)) in enumerate(((SOUND[0][1], (54.0, 49.6, "red")), (SOUND[1][1], (41.0, 49.6, "white")))):
        yy = by + panel_y(PZ) - 2
        p += a500_ports.move(a500_ports.phono_plug(m, col), (bx + px, yy, 17))
        p += a500_ports.move(a500_ports.phono_plug(m, col), (mx + jx, my + a500_monitor.PY - 1.9, jz))
        d = i * 4.0
        p.append(geo.tube("sound", [(bx + px, yy + 32, 17), (bx + px + 3, yy + 40, 11), (bx + px + 46, yy + 50 - d, 2.2), (170, yy + 54 - d, 2.2), (221 - d, 60, 2.2),
                                    (222 - d, 220, 2.2), (206 - d, 352, 2.2), (140, 398 - d, 7), (108, 394 - d, 15.5), (mx + jx + 24, 384 - d, 18), (mx + jx + 4, my + a500_monitor.PY + 48, jz - 6),
                                    (mx + jx, my + a500_monitor.PY + 30, jz)], 1.7, lead, 6, 4))  # fmt: skip
    # computer power: the supply stands off the desk, so this lead goes over its rear edge
    x, z = bx + POWER[0], POWER[1]
    yy = by + panel_y(z) - 1.4
    p += a500_ports.move(a500_ports.power_plug(m, lead), (x, yy, z))
    p.append(geo.tube("power", [(x + 0.8, yy + 49, z + 1.4), (x - 5, yy + 66, 19), (x - 22, yy + 80, 15.8), (x - 42, yy + 91, 15.2), (x - 67, yy + 105, 14.6), (-232, 60, 6.4), (-240, 112, 3.8), (-241, 220, 3.8), (-236, 380, 3.8), (-232, 440, 3.8)],
                      3.6, lead, 8, 4))  # fmt: skip
    # monitor mains
    ix, iz = mx + a500_monitor.IEC[0], a500_monitor.IEC[1]
    iy = my + a500_monitor.PY
    p.append(geo.box("iecplug", (15.6, 34, 23.4), (ix, iy + 8, iz - 11.7), m["cable"], 2.0, 2))
    p.append(geo.box("iecgrip", (19, 17, 27), (ix, iy + 12, iz - 13.5), m["cable"], 2.4, 2))
    q = a500_ports.relief(m["cable"], 0, 20, 6.6, 4.6, 4)
    p += a500_ports.move(q, (ix, iy + 24, iz))
    p.append(geo.tube("mains", [(ix, iy + 42, iz), (ix + 2, iy + 58, iz - 8), (ix + 10, iy + 82, 14), (ix + 16, iy + 104, 4), (ix + 18, 440, 4)], 3.8, m["cable"], 8, 4))
    for o in p:
        geo.shade(o, math.radians(64 if o.name.split(".")[0] in ROUND else 40))
    return p


# --- far version -----------------------------------------------------------------


def far_box(m):
    k = m["case"]
    top = [(0, 8), (1, 13), (6.5, 16.5), (178, 63), (183, 61.3), (292, 61.3), (296, 58), (319, 57.5), (324, 40), (330, 40), (330, 18), (321, 17.6), (313, 1.8), (9, 2)]
    out = [geo.prism("f", [(d - 165, z) for d, z in top], "x", -236.5, 236.5, k)]
    for x0, x1, s0, s1 in ((-225, 71, 41, 117), (-211, 56, 22, 41), (-225, 52, 128, 147), (81, 138, 99, 118), (81, 138, 41, 60), (100, 119, 60, 79), (149, 225, 22, 117)):
        b = geo.box("f", (x1 - x0, s1 - s0, 12), ((x0 + x1) / 2, (s0 + s1) / 2, -4), k, 0)
        for v in b.data.vertices:
            if v.co.z > 0:
                front = 6 if s0 == 128 else 2  # the F keys lean clear of the number row, whose backs the bake would hit
                v.co.y += front if v.co.y < (s0 + s1) / 2 else -1
        out.append(a500_case.tilted(b))
    return out


def far_mouse(m):
    lp = [geo.xy(geo.rrect(w, b - a, 4, 1, 0, (a + b) / 2), z) for w, a, b, z in ((62, -50, 50, 1), (62, -50, 50, 15), (43, -25, 32, 31))]
    return [geo.loft("f", lp, m["case"])]


def place_on(s):
    p = a500_case.on(209.4, s, -1)
    return tuple(p[i] + AT_BOX[i] for i in range(3))


def build(a, arts):
    m = materials(a)
    m["flat"] = m["plate"]
    base, lid, door, cover = computer(m, arts)
    for g in (base, lid, door, cover):
        place(g, AT_BOX)
    keys = place([*a500_keys.caps(m, arts), *a500_keys.plate(m)], AT_BOX)
    mon, glass = a500_monitor.monitor(m, arts)
    place([*mon, glass], AT_MON)
    mou = place(mouse(m, arts), AT_MOUSE, -8)
    wires = cables(m, arts)
    for g in (base, lid, door, cover, keys, mon, mou, wires):
        swatch(g, arts["swatch"], m["plate"])

    def far():
        return [*place(far_box(m), AT_BOX), *place(a500_monitor.far(m), AT_MON), *place(far_mouse(m), AT_MOUSE, -8)]

    x, y, _ = AT_BOX
    controls = {
        "lamp_power": {"of": "system", "parts": named(base, "ledpower"), "at": place_on(142.3), "on": "#ff2b1c"},
        "lamp_fd0": {"of": "system", "parts": named(base, "leddrive"), "at": place_on(134.0), "on": "#3fe86a"},
        **a500_monitor.controls(mon, AT_MON),
    }
    return {
        "controls": controls,
        "groups": {"system": base, "keys": keys, "monitor": mon, "mouse": mou, "cables": wires},
        "glass": glass,
        "ground": paint(m["case"]),
        "far": far,
        "noao": ("cables",),
        "ao_size": {"system": (2048, 2048), "keys": (2048, 1024), "monitor": (1024, 1024), "mouse": (512, 512)},
        "planar": {"keys": ("key",)},
        "panels": {
            "panel_lid": {"of": "system", "parts": lid, "pivot": (x, y + 165, 28), "move": (0, 0, 190), "order": 1},
            "panel_trapdoor": {"of": "system", "parts": door, "pivot": (x + 94, y - 65, 3), "move": (0, -210, 0), "order": 1},
            "panel_expansion": {"of": "system", "parts": cover, "pivot": (x - 229, y - 12, 9), "move": (-70, 0, 0), "order": 1},
        },
        "bays": {"system": ((x - 208, y + 19, 6), (x + 208, y + 134, 50))},
    }


from machines.a500.open import open_art, open_kit  # noqa: E402, F401
