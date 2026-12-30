"""Sun Ultra 80 with its 21-inch FD Premium monitor, Type 6 keyboard and Crossbow mouse."""

import math

import geo
import ports as pt
from machines.ultra20 import ports as up
from machines.ultra80 import art as ultra80_art
from machines.ultra80 import bezel as bz
from machines.ultra80 import case as uc
from machines.ultra80 import desk
from machines.ultra80 import live
from machines.ultra80 import rear
from machines import merge, paint, place
from parts import mark

SPEC = {
    "prof": [(9, 20), (20, 21.8), (47, 24.9), (82, 35.5), (118, 41.6), (171, 43.2), (225, 42.8), (260, 38.7), (296, 34.6), (331, 28.8), (367, 24.6), (403, 23.0), (448, 21.5)],
    "width": [(9, 82.5), (30, 84.0), (60, 87.5), (115, 93.5), (160, 98), (215, 101), (300, 100), (390, 97), (448, 95)],
    "waves": [(213.6, 213.6, 39.3, 6.1, 68), (164.4, 164.4, 35.4, 5.8, 61), (115.3, 115.3, 31.5, 5.1, 55), (70.2, 70.2, 29.0, 4.1, 48)],
    "arch": (12.0, 27.5),
    "ztop": 446.0,
    "box": (84.6, 263.5, 447.0),
    "hollow": [(251.5, 5), (254, 40), (262, 68), (280, 85), (310, 94), (355, 96), (400, 92), (447, 86)],
}  # fmt: skip
BAYS = [(-73.9, 74.6, 381.4, 425.4), (-74.9, 75.6, 327.8, 372.9), (-50.5, 52.9, 292.2, 320.0)]
KNOCK = [(-50.5, 51.2, 381.4, 408.2), (-50.8, 52.2, 327.8, 354.9), None]
CIRC = [(math.cos(2 * math.pi * i / 32), math.sin(2 * math.pi * i / 32)) for i in range(32)]


def art(a):
    return ultra80_art.artwork(a)


def pz(py):
    """Height of a row of the front photo."""
    return 228.5 + (650 - py) / 2.95


def px(x):
    return (x - 306) / 2.95


def disc(m, name, x, z, r, y):
    return geo.face(name, [(x + r * c, y, z + r * s) for c, s in CIRC], (0, -1, 0), m["dark"])


def bezel(m, arts):
    sk, out = bz.lower(m, SPEC)
    half, z0, z1 = SPEC["box"]
    box, at = bz.drive_box(m, half, z0, z1, uc.YF - 41.2, uc.YF - 38.7, BAYS)
    for bay, k in zip(BAYS, KNOCK, strict=True):
        out += bz.blank_bay(m, at, bay, k)
    bx, bzz = px(105.5), pz(500)
    y = at(bzz)
    geo.cut(box, [geo.cylinder("c", 6.5, y - 5, y + 9, "y", None, (bx, bzz), 32)])
    out.append(box)
    ring = [geo.xz([(bx + r * c, bzz + r * s) for c, s in CIRC], y + d) for r, d in ((6.0, 6), (6.0, 0.5), (5.5, 0.1), (3.4, 0.9), (0.8, 1.2))]
    out.append(geo.loft("button", ring, m["bezel"], False, True))
    out.append(bz.button_seal(m, bx, bzz, y + 5.8))
    out += [disc(m, "fill_btn", bx, bzz, 6.6, y + 6), *live.button_lamp(m, bx, bzz, y + 1.0)]
    up = (0, (at(z1) - at(z0)) / (z1 - z0), 1)
    out.append(mark(m, arts, "i_power", 5.4, (bx, at(pz(462)) - 0.06, pz(462)), (1, 0, 0), up))
    pm = {**m, "decal": m["print"]}
    tz = pz(499.5)
    out.append(uc.box("tile", px(310) - 26.1, px(310) + 26.1, at(tz) - 0.35, at(tz) + 0.6, tz - 7.3, tz + 7.3, m["bezel"], 0.2, 1))
    out.append(mark(pm, arts, "badge", 14.4, (px(310), at(tz) - 0.45, tz)))
    for x in (px(155), px(463.5)):  # the two snaps under the drive bezel
        out.append(uc.box("snap", x - 3.0, x + 3.0, uc.YF - 38.4, uc.YF - 20, z0 - 1.1, z0 + 0.4, m["bezel"], 0.3, 1))
    out.append(bz.on_skin(sk, m, arts, "crescent", 169.0, 0, 257.4, 12, 3))
    for w in SPEC["waves"]:
        out.append(bz.on_skin(sk, m, arts, "groove", 2 * w[2], 0, w[0] - w[2] * 4.7 / 60, 12, 1))
    out.append(bz.on_skin(sk, m, arts, "sun", 55.9, px(309.5), pz(634)))
    out.append(bz.on_skin(sk, m, arts, "driven", 22.6, px(316), pz(1192), 4, 3))
    return place(out, (uc.XC, 0, 0))


def unit(m, arts):
    cuts, ports = rear.ports(m, arts)
    p = {"access": uc.access_panel(m, arts, "side"), "bezel": bezel(m, arts), "top": uc.top_cover(m), "right": uc.right_cover(m)}
    body = [*uc.chassis(m), *uc.rear_sheet(m, arts, cuts), *uc.power_supply(m, arts), *ports, *uc.stuffing(m)]
    body += rear.audio_card(m, arts) + rear.graphics_card(m, arts) + [rear.bracket(m, arts, i) for i in range(2, 7)]
    body += rear.sticker(m, arts)
    body.append(mark(m, arts, "rating", 21.0, (uc.rx(140), uc.YB + 1.4, uc.rz(1122)), rear.RIGHT))
    return p, body


def materials(a, arts):
    g = {"grain": a}
    m = uc.materials(a, "#aca89e")
    m["skin"] = uc.pl.material("skin", "#959cb0", 0.46, normal=0.2, **g)
    m["bezel"] = uc.pl.material("bezel", "#cdc9c0", 0.50, normal=0.2, **g)
    # the fine gaps in the pale drive panel are grey, not black, in Sun's photo and in the video
    m["shade"] = uc.pl.material("shade", "#66635c", 0.8)
    m["blank"], m["gold"] = m["steel"], m["steel"]
    return m


AT_UNIT, AT_MON, AT_KEYS, AT_MOUSE = (-330, 40, 0), (130, 90, 0), (124, -290, 0), (432, -282, 0)


def turned(parts, x, y, z):
    """Turn a lying plug onto its end, like the connectors of the main board, and push it in at (x, y, z) of the desk."""
    return [geo.move(p, (x, y, z), (0, -90, 0)) for p in parts]


def monitor_lead(m, px, slot):
    """13W3 plug and the monitor's fixed lead, 2 m in life; it leaves under the rear cover and is held by the clip at the neck."""
    ux, uy = AT_UNIT[0], AT_UNIT[1] + rear.DEEP
    x, z = ux + uc.rx(px), uc.card_z(slot) - 0.7
    out = pt.dsub_plug(m, x, z, uy, 54, 15.5, 38, "lead", 48.2, 8.6, 3.0, 12)
    mx, my = AT_MON[0], AT_MON[1] + desk.F0
    out.append(geo.tube("vlead", [(mx, my + 476, 176), (mx, my + 474, 150), (mx + 2, my + 452, 108), (mx - 2, my + 388, 78), (mx - 22, my + 352, 52), (mx - 60, my + 372, 12), (mx - 130, my + 420, 4.4),
                                  (mx - 260, my + 452, 4.4), (x + 150, uy + 130, 4.4), (x + 40, uy + 142, 16), (x + 4, uy + 116, z - 30), (x, uy + 80, z - 3), (x, uy + 50, z)], 4.2, m["lead"], 9, 4))  # fmt: skip
    c = geo.Vector((x + 34, uy + 142, 17.5))  # ferrite core near the plug, drawn in the GDM-5410 manual, page 5
    e = geo.Vector((1, 0, 0.11)).normalized()
    n = geo.Vector((-e.z, 0, e.x))
    out.append(geo.loft("core", [[c + e * d + n * (r * math.cos(t)) + geo.Vector((0, r * math.sin(t), 0)) for t in up.ring(10)] for d, r in ((-17, 5), (-16, 8.5), (16, 8.5), (17, 5))], m["lead"]))
    out.append(geo.loft("vclip", [[geo.Vector((mx - 22 + r * math.cos(t), my + 356 + d, 56 + r * math.sin(t))) for t in up.ring(12)] for r, d in ((5, -9), (8, -6), (8, 6), (5, 9))], m["lead"]))
    return out


def mains(m):
    """The two mains leads, off the back of the desk."""
    ux, uy = AT_UNIT[0] + uc.rx(243), AT_UNIT[1] + uc.YB + 1.2
    z = uc.rz(1139.5)
    out = turned([pt.iec_plug({"black": m["dark"]}, 0, 0, 0)], ux, uy, z)
    out.append(geo.tube("power", [(ux, uy + 54, z), (ux, uy + 76, z - 4), (ux + 6, uy + 104, 24), (ux + 26, uy + 128, 4.2), (ux + 90, uy + 150, 4.2)], 4.0, m["dark"], 8, 3))
    mx, my = AT_MON[0] + 176.5, AT_MON[1] + desk.F0
    out.append(geo.tube("power", [(mx, my + 484, 186), (mx, my + 486, 166), (mx - 4, my + 494, 90), (mx - 20, my + 520, 14), (mx - 50, my + 548, 4.2), (mx - 120, my + 566, 4.2)], 4.0, m["dark"], 8, 3))
    return out


def desk_leads(m):
    """Keyboard into the round socket of the system, mouse into the keyboard's right rear."""
    ux, uy = AT_UNIT[0] + uc.rx(377), AT_UNIT[1] + uc.YB + 0.9
    z = uc.rz(498)
    kx, ky = AT_KEYS[0], AT_KEYS[1]
    r = ky + desk.krear(-120)
    out = turned(pt.minidin_plug(m, 0, 0, 0, "lead", 22), ux, uy, z)
    out.append(geo.tube("klead", [(kx - 120, r - 6, 15), (kx - 120, r + 14, 13), (kx - 150, r + 32, 3), (-140, r + 60, 2.6), (-160, -60, 2.6), (-160, 150, 2.6), (-164, 330, 2.6), (-200, uy + 78, 2.6),
                                  (ux + 60, uy + 96, 8), (ux + 8, uy + 86, 90), (ux, uy + 70, z - 60), (ux, uy + 52, z - 12), (ux, uy + 29, z)], 2.5, m["lead"], 7, 4))  # fmt: skip
    x, y = kx + 196, ky + desk.krear(196)
    out += place(pt.minidin_plug(m, 0, 0, 0, "cord", 20), (x, y - 1.5, 15))
    a, b, _ = AT_MOUSE
    a, e = a + 9.2, b + desk.ML / 2 + 7.4  # the mouse lies 8 degrees askew
    out.append(geo.tube("mlead", [(a, e - 3, 9.2), (a, e + 14, 6), (a - 6, e + 44, 2.2), (a - 34, e + 66, 2.2), (a - 66, e + 58, 2.2), (x + 14, y + 58, 3), (x + 1, y + 46, 10), (x, y + 25, 15)], 2.0, m["cord"], 7, 4))
    return out


def build(a, arts):
    m = desk.materials(materials(a, arts), a)
    p, body = unit(m, arts)
    system = place(body, AT_UNIT)
    for parts in p.values():
        place(parts, AT_UNIT)
    mon, glass = desk.monitor(m, arts)
    mon += live.monitor_lamps(m, mon)
    place([*mon, glass], AT_MON)
    keys = place([*desk.keyboard(m, arts), *live.key_lamps(m, arts)], AT_KEYS)
    mouse = place(desk.mouse(m, arts), AT_MOUSE, -8)
    merge(mouse, [(m["cord"], m["dark"])])

    leads = [*monitor_lead(m, 540, 1), *mains(m), *desk_leads(m)]
    merge(leads, [(m["steel"], m["lead"])])

    def far():
        return [*place(uc.far(m), AT_UNIT), *place(far_bezel(m), AT_UNIT), *place(desk.far_monitor(m), AT_MON), *place(desk.far_keyboard(m), AT_KEYS), *place(desk.far_mouse(m), AT_MOUSE, -8)]

    return {
        "controls": live.controls({"system": p["bezel"], "monitor": mon, "keyboard": keys}),
        "groups": {"system": system, "monitor": mon, "keyboard": keys, "mouse": mouse, "cables": leads},
        "glass": glass,
        "ground": paint(m["cover"]),
        "far": far,
        "far_size": 2048,
        "noao": ("cables",),
        "ao_size": {"system": (2048, 2048), "mouse": (512, 512), "keyboard": (2048, 1024)},
        "planar": {"keyboard": ("key", "keymod")},
        "panels": uc.panels("system", p, AT_UNIT),
        "bays": {"system": tuple(tuple(q + d for q, d in zip(c, AT_UNIT, strict=True)) for c in uc.BAY)},
    }


def far_bezel(m):
    """Bowed bezel and drive bezel for the far version."""
    sk = bz.Skin(SPEC)
    zs = (8, 47, 100, 171, 235, 262, 330, 446)
    loops = []
    for z in zs:
        w = sk.half(z)
        xs = [-1, -0.8, -0.4, 0, 0.4, 0.8, 1]
        loops.append([geo.Vector((x * w, sk.y(x * w, z), z)) for x in xs] + [geo.Vector((w, uc.YF - 2, z)), geo.Vector((-w, uc.YF - 2, z))])
    half, z0, z1 = SPEC["box"]
    out = [geo.loft("fb", loops, m["skin"]), uc.box("fb", -half, half, uc.YF - 40, uc.YF, z0, z1, m["bezel"], 0)]
    return place(out, (uc.XC, 0, 0))


from machines.ultra80.open import open_art, open_kit  # noqa: E402, F401
