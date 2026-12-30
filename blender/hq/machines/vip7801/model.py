"""Honeywell VIP7801 display terminal (1978), for the Multics station. Desk frame: origin at the desk-top centre, front -Y,
millimetres.

Only the terminal; the DPS-8/M cabinets are a machine of their own, dps8_racks.

How the closed model comes apart (ESTIMATE; the opened version, open.py, follows two Honeywell patents):
0. pull the mains and the keyboard plug.
1. panel_hood: undo the two screws in the upper corners of the black rear panel, lift the hood (roof and flanks) up and back.
   The front frame with the tube, the black pan and the rear panel with its sockets stay.
panel_keytop: undo the screws under the keyboard, lift its upper shell. The keys stay.
"""

import geo
from commodore_live import named
from machines import paint
from machines.vip7801 import art as vip7801_art, case as vip7801_case, keys as vip7801_keys, rear as vip7801_rear
from machines.shared.apple_live import lamp

TERM, KEYS = (0, -132, vip7801_case.FOOT), (0, -340, 0)


def art(a):
    return vip7801_art.artwork(a)


def place(obs, at):
    return [geo.move(o, at) for o in obs]


def plus(p, q):
    return tuple(a + b for a, b in zip(p, q, strict=True))


def controls(terminal, lid):
    """The lamps of the placed parts: docs/lab/HQ-LIVE-PARTS.md."""
    return {
        "lamp_power": lamp("keyboard", named(lid, "lamplit"), "#2fe46a"),
        "lamp_dsr": lamp("keyboard", named(lid, "lampready"), "#ff2418"),
        "lamp_supply": lamp("terminal", named(terminal, "lampsupply"), "#2fe46a"),
        "lamp_test": lamp("terminal", named(terminal, "lamptest"), "#ff2418"),
    }


def build(a, arts):
    m = vip7801_case.materials(a)
    glass, edge = vip7801_case.tube(m)
    fixed = [vip7801_case.front_frame(m), vip7801_case.skirt(m), *vip7801_case.fascia(m), vip7801_case.bezel(m), edge, vip7801_case.badge(m, arts),
             *vip7801_case.pan(m, arts), *vip7801_rear.panel(m), *vip7801_rear.name(m), *vip7801_rear.power(m, arts), *vip7801_rear.tray(m, arts),
             *vip7801_case.fills(m)]  # fmt: skip
    hood = [vip7801_case.hood(m)]
    plug, at = vip7801_rear.keyplug(m)
    cords = [*vip7801_rear.mains(m), *plug]
    place([*fixed, *hood, *cords, glass], TERM)
    keys, lid = vip7801_keys.keyboard(m, arts)
    place([*keys, *lid], KEYS)
    cords += vip7801_keys.cord(m, plus(vip7801_keys.EXIT, KEYS), plus(at, TERM))

    def far():
        """Silhouette solids; the bake paints the rest on them."""
        c = m["case"]
        k = vip7801_case

        def few(lp, keep):
            return [lp[i] for i in keep]

        n = len(k.frame_loop(0, 0, 9, 9))
        h = [0, 2, 5, 8, 11, 13, 16]
        keep = h + [n - 1 - i for i in reversed(h)]
        front = geo.loft(
            "f",
            [
                few(k.frame_loop(d, e, rt, rb), keep)
                for d, e, rt, rb in (
                    (k.SEAM, 0, 15, 0.6),
                    (3, 0, 9.5, 9),
                    (0, 2, 7.5, 7),
                    (0, 5.5, 1.2, 1.2),
                    (k.SUNK, 6.3, 0.7, 0.7),
                    (k.SUNK, k.BORDER, 0.5, 0.5),
                )
            ],
            c,
        )
        x0, x1, z0, z1, r = k.MOUTH
        w, hh, gr = k.GLASS
        rim = [geo.xz(geo.rrect(x1 - x0, z1 - z0, r, 3, (x0 + x1) / 2, (z0 + z1) / 2), y) for y in (-6, k.SUNK)]
        rim += [geo.xz(geo.rrect(w, hh, gr, 3, *k.TUBE), y) for y in (29, 44)]
        geo.cut(front, [k.lean(geo.loft("s", rim, None))], c)
        foot = geo.hull(
            "f",
            [(-229, 46, 0), (229, 46, 0), (229, 60, 0), (-229, 60, 0)],
            [(-226, 40.5, 76), (226, 40.5, 76), (226, 76, 68), (-226, 76, 68)],
            c,
        )
        shell = geo.loft(
            "f",
            [
                k.arch(t, 0, 15, 3)[0:1] + k.arch(t, 0, 15, 3)[2:-2] + k.arch(t, 0, 15, 3)[-1:]
                for t in (0, 0.2, 0.4, 0.6, 0.8, 1)
            ],
            c,
        )
        prof = [
            ((425, 219), 195.8),
            ((431, 219), 195.8),
            (vip7801_rear.FACE[0], 196),
            (vip7801_rear.FACE[1], 203),
            ((449.8, 64.8), 203),
            ((445.5, 64.8), 205),
            ((447, -2.5), 205),
            ((425, -2.5), 205),
        ]
        rear = geo.loft("f", [[geo.Vector((s * x, *p)) for p, x in prof] for s in (1, -1)], c)
        pan = geo.box("f", (412, 377, 19), (0, 248, -20), c, 0)
        feet = [geo.box("f", (20, 20, 6), (x, y, -k.FOOT), c, 0) for x in (-180, 180) for y in (85, 412)]
        kb = vip7801_keys
        kbd = [
            geo.loft(
                "f",
                [
                    kb.ring(0, 1.2, 0, 4, 1),
                    kb.ring(0.04, 0, 0, 4, 1),
                    kb.ring(0.9, 0, 0, 4, 1),
                    kb.ring(1, 2.5, 0, 4, 1),
                ],
                c,
            )
        ]
        kbd.append(geo.box("f", (446, 190, 9), (0, 124, 3.2), c, 0))
        rows = [(0, 15.5, 0, 4), (3.25, 11.25, 4, 5), (16, 19, 0, 5), (19.5, 22.5, 0, 5)]
        rows = [(a0, b, -p * kb.U, -q * kb.U) for a0, b, p, q in rows]
        rows += [(a0, b, kb.FROW + kb.U, kb.FROW) for a0, b in ((0, 7.5), (8, 15.5), (16, 19), (19.5, 22.5))]
        kbd += [
            kb.lay(
                geo.box(
                    "f", ((b - a0) * kb.U - 3, p - q - 3, 11), (((a0 + b) / 2 - kb.MID) * kb.U, (p + q) / 2, -2), c, 0
                )
            )
            for a0, b, p, q in rows
        ]
        return [*place([front, foot, shell, rear, pan, *feet], TERM), *place(kbd, KEYS)]

    room = ((-150, 130, 8), (150, 405, 170))
    return {
        "controls": controls(fixed, lid),
        "groups": {"terminal": fixed, "keyboard": keys, "cables": cords},
        "panels": {
            "panel_hood": {"of": "terminal", "parts": hood, "pivot": (0, 120, 150), "move": (0, 90, 270), "order": 1},
            "panel_keytop": {"of": "keyboard", "parts": lid, "pivot": (0, -230, 60), "move": (0, 0, 90), "order": 1},
        },
        "bays": {"terminal": tuple(plus(p, TERM) for p in room)},
        "glass": glass, "ground": paint(m["case"]), "far": far, "noao": (), "far_size": 2048,
        "ao_size": {"terminal": (2048, 2048), "keyboard": (2048, 1024), "cables": (1024, 512)},
        "planar": {"keyboard": ("key",)},
    }  # fmt: skip


from machines.vip7801.open import open_art, open_kit  # noqa: E402,F401
