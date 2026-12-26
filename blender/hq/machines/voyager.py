"""Sun SPARCstation Voyager (1994): the portable workstation with its colour flat panel, Compact 1 keyboard and mouse.

What comes off, in the service manual's order (chapter 7), each with its own way out:
  1 power supply door, with the mains plug that goes through it: 130 mm to the left
  1 right cap: 120 mm to the right          2 left cap: 130 mm to the left
  3 rear cover: 90 mm back and 60 mm up
Then the manual lifts the display off its shelf (two screws), the front cover up, and the two halves of the base apart. These are
mouldings of their own here too, but they stay: a kit's display cannot move, and it stands over the front covers. The bottom rear
cover holds the ports and their cords.
"""

from commodore import swatch

import geo
from machines import paint, place
from machines import voyager_art as va
from machines import voyager_case as vc
from machines import voyager_desk as vd
from machines import voyager_layout as L
from machines import voyager_live as vl
from machines import voyager_rear as vr
from machines.ultra20_live import gather


def art(a):
    return va.artwork(a)


def far(m):
    c, v, b = m["cream"], m["lav"], vc.bx
    out = [b(-L.XC, L.XB, L.F, L.YF, 0, L.HB, v, 1.5, 1), b(-L.XC, L.XC, L.YF, L.B, 0, L.HB, v, 1.5, 1)]
    out += [b(L.GAP1, L.XC, L.YF, L.YR, 0.5, L.HC, c, 1.5, 1), b(-L.XC, L.GAP0, L.YF, L.YR, L.HB, L.HC, c, 1.5, 1)]
    out += [b(L.GAP0, L.GAP1, L.GAPY, L.YR, L.HB, L.HC, c, 0), b(-L.XR, L.XR, L.RY0, L.RY1, L.HB, L.HT, c, 1.5, 1)]
    out.append(geo.cylinder("f", 11, -122.8, 122.6, "x", c, (-3.4, 209), 8))
    s = 1
    rw, rh = L.RASTER
    f = [
        geo.xz(geo.rrect(L.DW - a, L.DH - a, 3, s, 0, L.DH / 2), y)
        for a, y in ((9, L.DD + 6), (0, L.DD - 0.5), (0, 1.5), (3, 0))
    ]
    f += [geo.xz(geo.rrect(rw + a, rh + a, 1, s, 0, L.RZ), y) for a, y in ((18, 0), (6.4, 6.6), (-1, 7.0))]
    out.append(geo.move(geo.loft("f", f, c, True, False), L.DAT, (L.TILT, 0, 0)))
    d, w = L.KD / 2, L.KW / 2
    kbd = geo.prism(
        "f", [(-d, vd.top(-d) - 19), (-d, vd.top(-d)), (d, vd.top(d)), (d, vd.top(d) - 19)], "x", -w + 2, w - 2, c
    )
    keys = [geo.prism("f", [(q - 95, vd.top(q - 95) + 6), (q, vd.top(q) + 7), (q, vd.top(q)), (q - 95, vd.top(q - 95))], "x", x0, x1, m["key"])
            for q in (L.KY,) for x0, x1 in ((-187, -155.3), (-150.5, 135.2))]  # fmt: skip
    for q, ln in ((L.KY - 5.5, 38.1), (L.KY - 76.2, 19.05)):
        keys.append(
            geo.prism(
                "f",
                [(q - ln, vd.top(q - ln) + 6), (q, vd.top(q) + 7), (q, vd.top(q)), (q - ln, vd.top(q - ln))],
                "x",
                139,
                186.6,
                m["key"],
            )
        )
    keys.append(
        geo.prism(
            "f",
            [(L.KY + 4, vd.top(L.KY + 4) + 6), (L.KY + 23, vd.top(L.KY + 23) + 7), (L.KY + 23, 30), (L.KY + 4, 30)],
            "x",
            -186.6,
            186.6,
            m["keymod"],
        )
    )
    place([kbd, *keys], vd.KAT, vd.KTURN)
    zs = ((2, 1), (0, 8), (0.6, lambda x, y: vd.crown(x, y) - 3.5), (4.5, vd.crown), (16, vd.crown))
    o = [geo.xy(vd.mouse_outline(65 - 2 * q, 99 - 2 * q, 6), z) for q, z in zs]
    return [*out, kbd, *keys, *place([geo.loft("f", o, c)], vd.MAT, vd.MTURN)]


def build(a, arts):
    m = vc.materials(a)
    screen, glass = vr.display(m, arts)
    door = vc.door(m, arts) + vd.mains(m)
    unit = vc.chassis(m) + vr.base_rear(m, arts) + vc.slots(m) + vc.front_cover(m) + vc.base_front(m, arts)
    right, left, rear = vc.right_cap(m, arts), vc.left_cap(m, arts), vc.rear_cover(m)
    keys, mouse = place(vd.compact1(m, arts), vd.KAT, vd.KTURN), place(vd.mouse(m, arts), vd.MAT, vd.MTURN)
    cables = vd.cords(m)
    for g in (screen, door, unit, right, left, rear, keys, mouse, cables):
        swatch(g, arts["swatch"], m["print"])

    def off(parts, move, order):
        return {"of": "system", "parts": parts, "pivot": (0, 0, 0), "move": move, "order": order}

    groups = {"system": unit, "monitor": [*screen, glass[1]], "keyboard": keys, "mouse": mouse, "cables": cables}
    return {
        "groups": groups, "controls": gather(groups, vl.TABLE, {"flap_fd0": vl.HINGE}),
        "glass": glass[0], "ground": paint(m["cream"]), "far": lambda: far(m), "far_size": 2048, "noao": ("cables",),
        "ao_size": {"system": (2048, 2048), "mouse": (512, 512), "keyboard": (2048, 1024)},
        "planar": {"keyboard": ("key", "keymod")},
        "panels": {
            "panel_door": off(door, (-130, 0, 0), 1), "panel_right_cap": off(right, (120, 0, 0), 1),
            "panel_left_cap": off(left, (-130, 0, 0), 2), "panel_rear_cover": off(rear, (0, 90, 60), 3),
                    },
        "bays": {"tower": ((-158, 14, 49), (158, 53, 199)), "tunnel": ((-168, -52, 4), (168, -8, 35))},
    }  # fmt: skip


from machines.voyager_open import open_art, open_kit  # noqa: E402, F401
