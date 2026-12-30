"""Xerox Alto II: control cabinet with its Diablo 31 disk drive on ball-caster skids, portrait display and keyboard
on top of it, three-button mouse and five-key keyset. Desk frame: the FLOOR under the middle of the cabinet, front -Y, mm.

Arrangement: Wikimedia Commons "Xerox Alto mit Rechner" (gallery 02): display and keyboard on the cabinet, mouse at the
right front, its cord looping back over the right edge. That machine has no keyset; here it lies at the left front, as in
gallery 03, and to give it room the display and the keyboard stand 35 mm further back than in the photo.

How the cabinet comes apart (photos of an open Alto II, drawing 216299):
1. panel_front: spring the two sheet catches at its sides, pull the louvred panel straight out, 150 mm.
2. panel_drive: the disk drive runs out forward on its slides, 420 mm.
1. panel_leads: unplug the keyboard and video leads, which hang behind the cabinet, and take them straight back, 240 mm.
2. panel_rear:  four screws, pull the slotted cover straight back, 150 mm. The connector chassis below it stays.
"""

import geo
from machines import paint, place
from machines.alto import (
    art as alto_art, cabinet as alto_cabinet, desk as alto_desk, display as alto_display, drive as alto_drive,
    live as alto_live
)
from machines.alto.cabinet import CORD, DROWS, DX, FLOOR, H, J5, PY, tint
from machines.alto.open import open_art, open_kit

__all__ = ["art", "build", "open_art", "open_kit"]

CAB = (0, -319.0, -FLOOR)
BACK = 35.0  # how much further back than in the photo the display and the keyboard stand
DISP = (0, CAB[1] + 161 + BACK, H - FLOOR)
KEYS = (0, CAB[1] + 127 + BACK, H - FLOOR)
MOUSE = (142.0, CAB[1] + 18, H - FLOOR)
KEYSET = (-157.0, CAB[1] + 8, H - FLOOR)


def art(a):
    return alto_art.artwork(a)


def cables(m, arts):
    """(fixed cords: mouse, keyset, mains; the two leads from the display base down to the cabinet)"""
    from machines.alto.desk import hood, nema, round_wire

    wire, lead = [], []
    dy, dz = DISP[1] + 421, DISP[2] + 38
    cy, cz = CAB[1] + PY, CAB[2]
    leads = [*hood(m, arts, -47.5, dz, dy, 62, 14), *hood(m, arts, 14.5, dz, dy, 36, 14)]
    leads += [*hood(m, arts, DX, cz + J5, cy, 62, 14), *hood(m, arts, DX, cz + DROWS["J2"], cy, 49, 14)]
    a, b = dy + 46, cy + 46
    lead.append(round_wire("lead", [(-47.5, a, dz), (-49, a + 26, dz - 6), (-62, a + 34, dz - 90), (-78, a + 24, dz - 330), (-70, b + 34, cz + 52),
                                    (-52, b + 26, cz + 44), (DX, b, cz + J5)], 5.0, None, 10))  # fmt: skip
    lead.append(round_wire("lead", [(14.5, a, dz), (15, a + 22, dz - 5), (22, a + 28, dz - 80), (34, a + 24, dz - 300), (16, b + 36, cz + 96),
                                    (-14, b + 24, cz + 96), (DX, b, cz + DROWS["J2"])], 3.6, None, 8))  # fmt: skip
    # mouse: over the right edge of the cabinet and back up under the display base
    x, y, z = MOUSE
    wire.append(round_wire("cord", [(x, y + 79, z + 17), (x + 5, y + 96, z + 26), (x + 34, y + 106, z + 34), (x + 66, y + 84, z + 14), (x + 86, y + 66, z + 2.4),
                                    (x + 97, y + 84, z + 2.4), (x + 97.5, y + 160, z + 2.4), (x + 88, y + 300, z + 2.4), (x + 70, dy + 14, z + 4), (90, dy + 34, dz - 8), (66, dy + 40, dz)], 2.1, None, 8))  # fmt: skip
    parts = hood(m, arts, 61.5, dz, dy, 36, 14)
    x, y, z = KEYSET
    left = -239.5
    wire.append(round_wire("cord", [(x + 16, y + 146, z + 12), (x + 14, y + 154, z + 5), (x - 30, y + 156, z + 1.6), (left + 1, y + 170, z + 1.6), (left, y + 260, z + 1.6),
                                    (left + 16, y + 420, z + 1.6), (left + 28, dy + 20, z + 3), (-120, dy + 60, z - 4), (20, dy + 62, z - 2), (58, dy + 56, dz - 4), (62, dy + 44, dz)], 1.4, None, 6))  # fmt: skip
    # mains: out of its bushing, down to the floor
    px = CORD[0]
    main = round_wire("mainscord", [(px, cy - 4, cz + CORD[1]), (px + 1, cy + 24, cz + CORD[1] - 4), (px + 8, cy + 48, 22), (px + 40, cy + 66, 6), (px + 130, cy + 78, 4.6),
                                    (px + 210, cy + 110, 4.6), (px + 170, cy + 158, 4.6), (px + 60, cy + 150, 4.6), (px - 40, cy + 142, 6), (px - 86, cy + 160, 11), (px - 90, cy + 178, 12.6)], 4.4, None, 8)  # fmt: skip
    parts += tint(m, arts, "grey", main)
    parts += nema(m, arts, px - 90, cy + 176, 12.8)
    return parts + tint(m, arts, "rubber", *wire), leads + tint(m, arts, "rubber", *lead)


def coarse(pts, bend, stop=None):
    """The path of a real cord with few points, for the far version."""
    p = alto_desk.run(pts, 9.0, bend, 1000)
    return p if stop is None else [q for i, q in enumerate(p) if i == 0 or p[i - 1].z > stop]


def build(a, arts):
    m = alto_cabinet.materials(a)
    fixed, front, rear = alto_cabinet.cabinet(m, arts)
    drive = alto_drive.drive(m, arts)
    cords, leads = cables(m, arts)
    place([*fixed, *front, *rear, *drive], CAB)
    cream = {**m, "case": m["cream"]}
    disp, glass = alto_display.display(cream, arts)
    place([*disp, glass], DISP)
    keys = place(alto_desk.keyboard(cream, arts), KEYS)
    # the keyset first: with a tinted part in front, the unwrap for the shade map packs every face into a thin strip
    small = place(alto_desk.keyset(cream, arts), KEYSET) + place(alto_desk.mouse(m, arts), MOUSE)
    room = ((-205, 40, 24), (205, 600, 380))

    def far():
        """Silhouette solids; the bake paints the rest on them."""
        import bpy

        tones = {"chrome": (0.075, 0.072, 0.068, 1), "steel": (0.2, 0.195, 0.18, 1), "alu": (0.33, 0.32, 0.295, 1)}
        for mat in bpy.data.materials:  # the bake turns metal into flat paint: give it the tone it has beside the case
            for name, dark in tones.items():
                if name in mat.name.split("."):
                    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = dark
        c = m["case"]
        d = alto_display
        w, h = alto_cabinet.W, alto_cabinet.H
        body = [geo.box("f", (w, 634, h), (0, 319, 0), c, 0), geo.box("f", (486, 38, 358), (0, -19, 4), c, 0), geo.box("f", (486, 8, 404), (0, 642, 136), c, 0),
                geo.box("f", (404, 17, 11), (0, -61.5, 529.5), c, 0)]  # fmt: skip
        body.append(geo.prism("f", [(0, 402), (-70, 402), (-70, 468), (-61, 469), (-61, 496), (-23, 536), (0, 541)], "x", -203, 203, c))
        body += [geo.box("f", (23, 70, 140), (s * 214.5, -35, 402), c, 0) for s in (-1, 1)]
        for s in (-1, 1):
            sheet = [(350, 48), (279, 48), (264.5, 39), (256, 4), (249, -2.5), (257.5, 2), (275, 44.8), (350, 45)]
            body.append(geo.loft("f", [[geo.Vector((s * min(x, far_x), y, z)) for x, z in sheet] for y, far_x in ((6, 344), (12, 350), (621, 350), (627, 344))], c))
            for y in (29, 604):
                ball = alto_cabinet.turned("f", [(11, -26.5), (27.5, -10.5), (27.5, 10.5), (17, 23.5)], (s * 310, y, 12), c, 8)
                geo.shade(ball, 1.3)
                body.append(ball)
        ys = (0, 130, 280, d.D)
        base = [geo.loft("f", [[geo.Vector((s * (d.half(y) - k), y, z)) for k, z in ((0, 0), (0, d.top(y)), (d.ARM, d.top(y)), (d.ARM, 0))] for y in (0, 65, 131)], c) for s in (-1, 1)]
        base.append(geo.loft("f", [[geo.Vector((x, y, z)) for x, z in ((-d.half(y), 0), (d.half(y), 0), (d.half(y), d.top(y)), (-d.half(y), d.top(y)))] for y in ys[1:]], c))
        rings = [d.ring(2 * hw, t - b, r, y, k, 1, 2, (t + b) / 2) for y, hw, t, b, r, k in
                 ((354, 107, 98, -123, 11, 0), (290, 122.5, 136, -150, 14, 0.2), (190, 136, 172, -174, 10, 1.2), (90, 144, 185, -185, 5, 2.2), (0, 145, 185.5, -185.5, 3, 2.6))]  # fmt: skip
        rings += [d.ring(w, h, 3, y, k, 1, 2) for w, h, y, k in ((280.6, 361.6, 0, 2.4), (258, 339, 4, 2.4), (212, 272, 41, 1.6))]
        head = geo.loft("f", rings, c)
        base += [d.lean(head), geo.cylinder("f", 50, 70, 150, "z", c, (0, 188), 8)]
        k = alto_desk
        kbd = [k.swept("f", [(6, 1), (4.6, 51), (121, 73), (133, 71.6), (136, 53.5), (173, 46), (177, 12)], c)]
        for x0, x1, r0, r1 in ((-0.4, 14.9, 0, 2), (-0.6, 14.3, 2, 4), (2.8, 11.5, 4, 4.9)):
            kbd.append(k.lay(geo.box("f", ((x1 - x0) * k.U, (r1 - r0) * k.U, 10), ((x0 + x1) / 2 * k.U + k.X0, -(r0 + r1) / 2 * k.U, -3), c, 0)))
        mo = geo.loft("f", [[geo.Vector(p) for p in q] for q in (((-24, 2, 0), (24, 2, 0), (23, 81, 0), (-23, 81, 0)), ((-22, 10, 31), (22, 10, 31), (20, 78, 24), (-20, 78, 24)))], c)
        ks = geo.prism("f", [(0, 0), (0, 12.6), (9, 12.9), (10, 17), (88, 24), (89, 38), (147, 38), (147, 0)], "x", -74, 74, c)
        dy, dz = DISP[1] + 421, DISP[2] + 38
        cy, cz = CAB[1] + PY, CAB[2]
        plugs = [geo.box("f", (w, 42, 14), (x, y + 27, z - 7), c, 0) for x, y, z, w in
                 ((-47.5, dy, dz, 62), (14.5, dy, dz, 36), (61.5, dy, dz, 36), (DX, cy, cz + J5, 62), (DX, cy, cz + DROWS["J2"], 49))]  # fmt: skip
        x, y, z = MOUSE
        cords = [geo.tube("f", p, r, c, 3, 1) for p, r in (*((coarse(q, 60), r) for q, r in alto_desk.PATHS[:2]), (coarse(alto_desk.PATHS[2][0], 34, MOUSE[2] + 4), 2.3), (coarse(alto_desk.PATHS[4][0], 70), 4.4))]
        return [*plugs, *cords, *place(body, CAB), *place(base, DISP), *place(kbd, KEYS), *place([mo], MOUSE), *place([ks], KEYSET)]

    return {
        "groups": {"cabinet": fixed, "display": disp, "keyboard": keys, "small": small, "cables": cords},
        "panels": {
            "panel_front": {"of": "cabinet", "parts": front, "pivot": (0, CAB[1] - 38, 200), "move": (0, -150, 0), "order": 1},
            "panel_rear": {"of": "cabinet", "parts": rear, "pivot": (0, CAB[1] + 646, 350), "move": (0, 150, 0), "order": 2},
            "panel_leads": {"of": "cables", "parts": leads, "pivot": (0, DISP[1] + 440, 300), "move": (0, 240, 0), "order": 1},
            "panel_drive": {"of": "cabinet", "parts": drive, "pivot": (0, CAB[1] - 70, 490), "move": (0, -420, 0), "order": 2},
        },
        "controls": alto_live.controls(drive, CAB),
        "bays": {"cabinet": tuple(tuple(p + q for p, q in zip(c, CAB, strict=True)) for c in room)},
        "glass": glass, "ground": paint(m["case"]), "far": far, "noao": ("cables",), "far_cables": True, "far_size": 2048,
        "ao_size": {"cabinet": (2048, 2048), "display": (2048, 2048), "keyboard": (2048, 1024), "small": (1024, 1024), "cables": (512, 512)},
        "planar": {"keyboard": ("key",)},
    }  # fmt: skip
