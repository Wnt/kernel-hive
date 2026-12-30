"""Home-built PC in a black Corsair 4000D Airflow, 2020, with an HP monitor, a cordless K380 and a mouse. Sources: sources.md."""

import geo
from machines.ultra20 import ports as up
from machines import paint, place
from machines.c4000d import art as c4000d_art
from machines.c4000d import case
from machines.c4000d import far as low
from machines.c4000d import c4000d_in as inside
from machines.c4000d import k380
from machines.c4000d import live
from machines.c4000d import rear
from machines.h500 import desk

AT, MON, KEYS, MOUSE = (-292, 20, 0), (142, 20, 0), (118, -212, 0), (326, -222, 0)


def art(a):
    return c4000d_art.artwork(a, rear.shield_jacks(), rear.shield_ports(), rear.card_ports())


def build(a, arts):
    m = case.materials(a)
    m = {**desk.materials(a, dict(m)), **m, "keys": k380.material(a)}
    front, panel = case.front(m, arts)
    roof, flt = case.roof(m, arts)
    right, glass = case.side(m, case.W), case.side(m, -case.W)
    unit = [*front, *roof, *case.chassis(m, arts), *rear.wall(m, arts), *rear.fitted(m, arts), *inside.fitted(m, arts)]
    unit.sort(key=lambda o: ORDER.index(o.data.materials[0].name) if o.data.materials[0].name in ORDER else -1)
    for parts in (unit, panel, flt, right, glass):
        place(parts, AT)
    mon, screen = desk.monitor(m, arts)
    ends = narrow(screen)
    mon += unlit(m, ends)
    place([*mon, screen], MON)
    keys, mouse = place(k380.keyboard(m["keys"]), KEYS), place(desk.mouse(m, arts), MOUSE, -5)

    def at(p):
        return tuple(p[i] + AT[i] for i in range(3))

    def far():
        low.prepare(arts, (AT[0], AT[1]))
        mon = [*desk.far_monitor(m), *unlit(m, ends, 1.0)]
        return [
            *place(low.shell(m), AT),
            *place(mon, MON),
            *place(k380.far_keyboard(m["black"]), KEYS),
            *place(desk.far_mouse(m), MOUSE, -5),
        ]

    groups = {"system": unit, "monitor": mon, "keyboard": keys, "mouse": mouse, "cables": leads(m, arts)}
    return {
        "groups": groups,
        "controls": live.controls(groups, live.LAMPS),
        "glass": screen,
        "panels": {
            "panel_glass": {
                "of": "system",
                "parts": glass,
                "pivot": at((-115, 220, 30)),
                "axis": (0, 0, 1),
                "deg": 20,
                "move": (-170, 0, 0),
                "order": 1,
            },
            "panel_right": {
                "of": "system",
                "parts": right,
                "pivot": at((115, 220, 30)),
                "move": (170, 0, 0),
                "order": 1,
            },
            "panel_front": {
                "of": "system",
                "parts": panel,
                "pivot": at((0, -220, 30)),
                "move": (0, -150, 0),
                "order": 1,
            },
            "panel_filter": {"of": "system", "parts": flt, "pivot": at((0, 0, 466)), "move": (0, 0, 120), "order": 1},
        },
        "bays": {"system": tuple(at(p) for p in inside.BAY)},
        "ground": paint(m["black"]),
        "far": far,
        "noao": ("cables",),
        "ao_size": {"system": (2048, 2048), "keyboard": (2048, 1024), "mouse": (1024, 1024)},
        "far_size": 2048,
    }


ORDER = (
    "net",
    "veil",
    "lat",
    "lat2",
    "decal",
    "dec2",
)  # see-through sheets are drawn in this order: filters lie behind the punched steel


def narrow(screen):
    """The still is 16:10: make the picture that wide on the 16:9 panel. Returns the panel's lower and upper edge as (y, z)."""
    for v in screen.data.vertices:
        v.co.x *= desk.PIC_H * 1.6 / desk.PIC_W
    cs = sorted((v.co for v in screen.data.vertices), key=lambda c: c.z)
    return (cs[0].y, cs[0].z), (cs[-1].y, cs[-1].z)


def unlit(m, ends, back=0.0):
    """Unlit panel beside the picture, the same surface; `back` mm behind it in the far version."""
    (y0, z0), (y1, z1) = ends
    out = []
    for s in (-1, 1):
        x0, x1 = sorted((s * desk.PIC_W / 2, s * desk.PIC_H * 0.8))
        out.append(
            geo.face(
                "unlit",
                [(x0, y0 + back, z0), (x1, y0 + back, z0), (x1, y1 + back, z1), (x0, y1 + back, z1)],
                (0, -1, 0),
                m["tube"],
            )
        )
    return out


def usb_at(m, arts, n, y):
    """Plug n of the lower blue row, standing on its end."""
    x, z = rear.ring_at("usb3", n)
    x += AT[0]
    return (x, z), [geo.move(geo.move(ob, rot=(0, 90, 0)), (x, y, z)) for ob in up.usb_plug(m, arts, 1.9)]


def leads(m, arts):
    back = AT[1] + case.B
    y = back - rear.POCKET + 1
    out = []
    (x1, z1), p = usb_at(m, arts, 0, y)
    out += p
    out.append(geo.tube("mcable", [(MOUSE[0] + 5, MOUSE[1] + 60, 12), (MOUSE[0] + 7, MOUSE[1] + 80, 6), (338, -80, 1.9), (322, 60, 1.9), (270, 230, 1.9), (120, back + 40, 1.9), (-60, back + 90, 1.9),
                                   (x1 + 60, back + 118, 20), (x1 + 8, back + 120, 160), (x1, back + 112, z1 - 80), (x1, back + 84, z1 - 12), (x1, y + 46, z1)], 1.9, m["cable"], 7, 5))  # fmt: skip
    dx, dz = rear.card_at("dp", 1)
    dx += AT[0]
    dy = back - rear.POCKET + 1.6
    out += [geo.move(o, (dx, dy, dz)) for o in desk.dp_plug(m)]
    mx, my = MON[0] - 60, MON[1] + 26
    out.append(geo.tube("vcable", [(mx, my, 184), (mx, my + 1, 150), (mx - 4, my + 24, 90), (mx - 14, my + 84, 24), (mx - 50, 190, 3.2), (10, back + 20, 3.2), (-120, back + 90, 3.2), (dx + 60, back + 110, 30),
                                   (dx + 6, back + 116, 120), (dx, back + 104, dz - 50), (dx, back + 74, dz - 6), (dx, dy + 52, dz)], 3.1, m["cable"], 9, 6))  # fmt: skip
    return out


from machines.c4000d.open import open_art, open_kit  # noqa: E402, F401
