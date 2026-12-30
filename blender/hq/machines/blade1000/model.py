"""Sun Blade 1000 with its 21-inch FD Premium monitor, USB Type 6 keyboard and Crossbow mouse. The enclosure is the Ultra 80's."""

import geo
from machines.ultra20 import ports as up
from machines import merge, paint, place
from machines.blade1000 import art as blade1000_art
from machines.blade1000 import bezel as front
from machines.blade1000 import live
from machines.blade1000 import rear as ports
from machines.ultra80 import model as u80
from machines.ultra80 import case as uc
from machines.ultra80 import desk
from machines.ultra80 import rear
from parts import mark

AT_UNIT, AT_MON, AT_KEYS, AT_MOUSE = u80.AT_UNIT, u80.AT_MON, u80.AT_KEYS, u80.AT_MOUSE


def art(a):
    return blade1000_art.artwork(a)


def unit(m, arts):
    cuts, col = ports.ports(m, arts)
    p = {
        "access": uc.access_panel(m, arts, "side"),
        "bezel": place(front.bezel(m, arts), (uc.XC, 0, 0)),
        "top": uc.top_cover(m),
        "right": uc.right_cover(m),
    }
    body = [*uc.chassis(m), *uc.rear_sheet(m, arts, cuts, ("fan1b", "fan2")), *uc.power_supply(m, arts), *col, *uc.stuffing(m)]
    body += rear.audio_card(m, arts) + rear.graphics_card(m, arts) + [rear.bracket(m, arts, i, (), "blank") for i in range(2, 7)]
    body += rear.sticker(m, arts)
    core = next(ob for ob in body if ob.name.startswith("fill_core"))
    live.make_room(core, [ob for ob in p["bezel"] if ob.name.startswith("fill_well")])
    body.append(mark(m, arts, "rating", 21.0, (uc.rx(140), uc.YB + 1.4, uc.rz(1122)), rear.RIGHT))
    return p, body


def materials(a):
    g = {"grain": a}
    m = uc.materials(a, "#a8a59e")
    m["skin"] = uc.pl.material("skin", "#7b7a9b", 0.44, normal=0.2, **g)
    m["bezel"] = uc.pl.material("bezel", "#6d6c66", 0.50, normal=0.2, **g)
    m["shade"], m["gold"] = m["dark"], m["steel"]
    return m


def usb_plug(m, arts, mat):
    """The plain moulded plug without the later keyboard's raised sign."""
    out = up.usb_plug(m, {**arts, "grip": arts["i_power"]}, 1.7, mat)
    for o in out[2:]:
        geo.bpy.data.objects.remove(o)
    return out[:2]


def desk_leads(m, arts):
    """Keyboard into the first USB socket, mouse into the keyboard's right rear."""
    px, py = ports.USB[0]
    ux, uy, z = AT_UNIT[0] + uc.rx(px) - 4.0, AT_UNIT[1] + uc.YB + 0.4, uc.rz(py)
    kx, ky = AT_KEYS[0], AT_KEYS[1]
    r = ky + desk.krear(-120)
    out = u80.turned(usb_plug(m, arts, "lead"), ux, uy, z)
    out.append(geo.tube("klead", [(kx - 120, r - 6, 15), (kx - 120, r + 14, 13), (kx - 150, r + 32, 3), (-140, r + 60, 2.6), (-160, -60, 2.6), (-160, 150, 2.6), (-164, 330, 2.6), (-200, uy + 78, 2.6),
                                  (ux + 60, uy + 112, 8), (ux + 8, uy + 104, 90), (ux, uy + 88, z - 60), (ux, uy + 70, z - 12), (ux, uy + 45, z)], 2.5, m["lead"], 7, 4))  # fmt: skip
    x, y = kx + 196, ky + desk.krear(196)
    out += place(usb_plug(m, arts, "cord"), (x, y - 5, 15))
    a, b, _ = AT_MOUSE
    a, e = a + 9.2, b + desk.ML / 2 + 7.4
    out.append(geo.tube("mlead", [(a, e - 3, 9.2), (a, e + 14, 6), (a - 6, e + 44, 2.2), (a - 34, e + 70, 2.2), (a - 62, e + 74, 2.2), (x + 14, y + 78, 3), (x + 1, y + 62, 10), (x, y + 38, 15)], 2.0, m["cord"], 7, 4))
    return out


def build(a, arts):
    m = desk.materials(materials(a), a)
    p, body = unit(m, arts)
    system = place(body, AT_UNIT)
    for parts in p.values():
        place(parts, AT_UNIT)
    mon, glass = desk.monitor(m, arts)
    mon += live.monitor_lamps(m, mon)
    place([*mon, glass], AT_MON)
    keys = place([*desk.keyboard(m, arts, True), *live.key_lamps(m, arts)], AT_KEYS)
    mouse = place(desk.mouse(m, arts), AT_MOUSE, -8)
    merge(mouse, [(m["cord"], m["dark"])])
    leads = [*u80.monitor_lead(m, 540, 1), *u80.mains(m), *desk_leads(m, arts)]
    merge(leads, [(m["steel"], m["lead"])])

    def far():
        return [*place([*uc.far(m), *place(front.far(m, arts, (AT_UNIT[0] + uc.XC, *AT_UNIT[1:])), (uc.XC, 0, 0))], AT_UNIT), *place(desk.far_monitor(m), AT_MON), *place(desk.far_keyboard(m), AT_KEYS), *place(desk.far_mouse(m), AT_MOUSE, -8)]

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


from machines.blade1000.open import open_art, open_kit  # noqa: E402, F401
