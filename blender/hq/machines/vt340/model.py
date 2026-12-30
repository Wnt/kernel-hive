"""Videoton VT-340 (EC 7168) display terminal, Hungary 1972. Desk frame: origin at the table top under the middle of the set, front -Y,
millimetres. Front of the unit with round lamps; how each size was found is in sources.md."""

import geo
from machines import paint, place
from machines.vt340 import art as vt340_art, case as vt340_case, keys as vt340_keys, rear as vt340_rear

AT = (0, -185, 0)


def art(a):
    return vt340_art.artwork(a)


def middle(ob):
    pts = [ob.matrix_world @ v.co for v in ob.data.vertices]
    return tuple((min(p[i] for p in pts) + max(p[i] for p in pts)) / 2 for i in range(3))


def fillers(m):
    c = vt340_case
    x = c.W / 2 - c.WALL - 3
    dark = m["void"]
    return [geo.prism("fill_core", [(52, 22), (vt340_rear.Y - 4, 22), (vt340_rear.Y - 4, 338), (74, 338), (34, 120), (52, 112)], "x", -x, x, dark)]


def build(a, arts):
    m = vt340_case.materials(a)
    glass, edge = vt340_case.tube(m)
    case = [vt340_case.hood(m), *vt340_case.side_screws(m), vt340_case.front(m), *vt340_case.ring(m), *vt340_case.strip(m), *vt340_case.lamp_plate(m, arts),
            *vt340_case.lower(m), *vt340_case.chassis(m), *vt340_rear.rear(m, arts), *fillers(m), edge]  # fmt: skip
    lamps = vt340_case.lamps(m)
    power = vt340_case.power(m, arts)
    box, cover, keys, under = vt340_keys.keyboard(m, arts)
    cables = vt340_rear.cords(m)
    terminal = [*case, *[o for p in lamps.values() for o in p], *power]
    board = [*box, *cover, *keys, *under]
    place([*terminal, *board, *cables, glass], AT)

    def far():
        b, k = m["blue"], m["black"]
        out = [vt340_case.hood(m, False), vt340_case.front(m, False), vt340_rear.sheet(m, False),
               geo.box("f", (384, 2, 90), (0, vt340_case.LOWER_Y, 23), k, 0), geo.box("f", (384, 480, 2), (0, 285, 20), k, 0)]  # fmt: skip
        out += [geo.box("f", (20, 20, 20), (s * 173, y, 0), k, 0) for s in (-1, 1) for y in (42, 512)]
        out += vt340_case.far_front(m)
        flat = [vt340_keys.cover(m, False), *vt340_keys.far_keys(k)]
        for ob in flat:
            vt340_keys.lay(ob)
        out += [*flat, vt340_keys.lay(vt340_keys.tray(m, False)), *vt340_keys.foot(m, False)]
        del b
        return place(out, AT)

    controls = {n: {"of": "terminal", "parts": p, "at": middle(p[0]), "on": vt340_case.LAMPS[n[5:]][3]} for n, p in lamps.items()}
    q = geo.math.radians(vt340_case.LEAN)
    controls["button_power"] = {"of": "terminal", "parts": power, "at": middle(power[0]), "press": (0, 4.0 * geo.math.cos(q), -4.0 * geo.math.sin(q)), "name": "Power button"}
    return {
        "groups": {"terminal": terminal, "keyboard": board, "cables": cables},
        "controls": controls,
        "glass": glass, "ground": paint(m["blue"]), "far": far, "noao": (),
        "ao_size": {"terminal": (2048, 2048), "keyboard": (2048, 1024), "cables": (512, 512)},
        "planar": {"keyboard": ("key",)},
    }  # fmt: skip


from machines.vt340.open import open_art, open_kit  # noqa: E402,F401
