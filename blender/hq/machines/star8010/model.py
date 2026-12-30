"""Xerox Star 8010 Information System (1981): processor, 17-inch display, keyboard, two-button mouse.
Floor frame: origin at the middle, front -Y, millimetres. The processor stands on the floor at the left end of the desk,
display, keyboard and mouse on it, as in 610E12460 figure 2-1. The desk is ours, not Xerox's: group "desk", which a hall may hide.

How the processor comes apart (600P84227 pages 4-3 and 3-x; two quarter-turn studs hold the front and the rear cover):
1. panel_top:   lift the top cover straight up, 160 mm. Its front legs carry the upper half of the window.
2. panel_front: two quarter-turn studs under its foot, pull forward, 200 mm.
3. panel_rear:  two quarter-turn studs at its foot, pull back, 220 mm; the cables stay in the connector plate.
4. panel_left, panel_right: hung on two hooks at the top, take them off sideways, 130 mm.
panel_keytop: release the two fasteners at the rear of the keyboard, lift its upper cover 80 mm.
"""

import pipeline as pl

import geo
from machines import merge, paint, place
from machines.star8010 import (
    art as star8010_art, crt as star8010_crt, keys as star8010_keys, live as star8010_live, unit as star8010_unit
)

TABLE = (-250.0, 650.0, -345.0, 400.0)  # x and y ends of the desk
DESK = 730.0  # height of its top, an ordinary desk
UNIT = (-425.0, -300.0, 0.0)
SCREEN = (95.0, -70.0, DESK)
KEYS = (95.0, -318.0, DESK)
MOUSE, TURN = (418.0, -232.0, DESK), -16.0



def open_art(a):
    from machines.star8010 import inside_art as star8010_inside_art

    return star8010_inside_art.artwork(a)


def open_kit(a, arts):
    from machines.star8010 import inside as star8010_inside

    return star8010_inside.open_kit(a, arts)


def art(a):
    return star8010_art.artwork(a)


def materials(a):
    g = {"grain": a}
    return {
        "case": pl.material("case", "#d6ccb8", 0.56, normal=0.7, **g),
        "black": pl.material("black", "#1d1c1c", 0.5, normal=0.35, **g),
        "dark": pl.material("dark", "#121212", 0.55),
        "void": pl.material("void", "#030303", 1.0),
        "rubber": pl.material("rubber", "#17171a", 0.5),
        "grey": pl.material("grey", "#4a4b4a", 0.45),
        "steel": pl.material("steel", "#b9b6ac", 0.36, 0.85),
        "desk": pl.material("desk", "#8f8d88", 0.6, normal=0.3, **g),
        "segment": pl.material("segment", "#3a0c0d", 0.4),  # of the four digits, dark
        "key": pl.material("key", "#ffffff", 0.33, tex=f"{a}/star8010_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.6, tex=f"{a}/star8010_decals.png", blend=True),
        "screen": pl.material("screen", "#202624", 0.12),
        "tube": pl.material("tube", "#202624", 0.12),
    }


def add(p, q):
    return tuple(a + b for a, b in zip(p, q, strict=True))


def desk(m, fine=True):
    """Plain neutral desk, our own: a slab on four square legs."""
    x0, x1, y0, y1 = TABLE
    t, u = m["desk"], star8010_unit
    e = 2.0 if fine else 0
    parts = [u.slab((x0, x1), (y0, y1), (DESK - 28, DESK), e, t, "desktop", 2)]
    for x in (x0 + 12, x1 - 47):
        for y in (y0 + 12, y1 - 47):
            parts.append(u.slab((x, x + 35), (y, y + 35), (0, DESK - 27), e / 2, t, "leg", 1))
    if fine:
        for y in (y0 + 24, y1 - 36):
            parts.append(u.slab((x0 + 40, x1 - 40), (y, y + 12), (DESK - 78, DESK - 27), 0, t, "apron"))
        for x in (x0 + 24, x1 - 36):
            parts.append(u.slab((x, x + 12), (y0 + 40, y1 - 40), (DESK - 78, DESK - 27), 0, t, "apron"))
    return parts


def cabling(m):
    """Display and keyboard cables over the rear edge of the desk to the floor and up into the hood of the rear cover;
    the mains cord out of the same opening; the mouse into the keyboard."""
    u, sk = star8010_unit, star8010_keys
    parts = []
    back, edge = UNIT[1] + u.D, TABLE[3]

    def plug(name, out, *make):
        x, y, z = u.JACKS[name]
        parts.extend(place(make[0](m, x, y, z, *make[1:]), UNIT))
        return add(UNIT, (x, y + out, z))

    def climb(x, y, z, r, x1):
        """From the plug back and down through the open floor of the hood to the floor behind the cabinet."""
        return [(x, y - 3, z), (x, y + 22, z - 6), (x + 2, back - 34, z - 60 if z > 200 else z - 14), (x + 2, back - 28, 110), (x + 4, back - 16, 40),
                (x + 14, back + 26, r + 3), (x1, back + 52, r)]  # fmt: skip

    def over(x, dx, r, foot, y1):
        """Over the desk's rear edge from x, in a bend the cable can take, and down in a slack curve; ends on the floor at foot."""
        bend, z = 20.0, DESK + r
        clear = 0.293 * (bend - r) + 0.2  # so that the bend passes the corner without cutting it
        cy, cz = edge + r + clear - bend, z + clear - bend
        return [(x, cy - 76, z), (x, cy - 48, z + 0.12 * clear), (x, cy - 22, z + 0.62 * clear), (x, cy, cz + bend), (x, cy + 0.707 * bend, cz + 0.707 * bend), (x, cy + bend, cz),
                (x + 0.01 * dx, cy + bend + 1, cz - 26), (x + 0.04 * dx, cy + bend + 4, cz - 90), (x + 0.12 * dx, edge + 22, 520), (x + 0.24 * dx, edge + 32, 300),
                (x + 0.4 * dx, edge + 44, 120), (x + 0.62 * dx, y1 - 6, 36), (x + 0.95 * dx, y1, r + 1), (foot, y1 - 8, r)]  # fmt: skip

    p = plug("display", 40, u.d_plug, True)
    o = add(SCREEN, star8010_crt.OUTLET)
    q = DESK + 4.6
    away = [(o[0], o[1] - 10, o[2]), (o[0], o[1] + 18, o[2]), (o[0] - 8, o[1] + 50, q + 5)]
    parts.append(sk.wire("displaycable", [*away, *over(82, -206, 4.6, -210, 430), *climb(*p, 4.6, -330)[::-1]], 4.6, m["rubber"], 9, 6))
    p = plug("keyboard", 35, u.d_plug, False)
    k = add(KEYS, (-110, 205, 40))
    q = DESK + 4.2
    away = [(k[0], k[1] - 9, k[2]), (k[0], k[1] + 12, k[2] - 6), (k[0] - 14, k[1] + 34, q + 5), (-75, -62, q), (-128, 10, q), (-146, 170, q)]
    parts.append(sk.wire("keyboardcable", [*away, *over(-152, -100, 4.2, -310, 452), *climb(*p, 4.2, -390)[::-1]], 4.2, m["rubber"], 8, 6))
    x, y, z = plug("power", 16, u.gland)
    path = climb(x, y, z, 4.4, x + 60)[:-1]
    end = (-560.0, 482.0)
    parts.append(sk.wire("mainscord", [*path, (x - 20, back + 74, 4.4), (x - 120, back + 126, 4.4), (end[0] - 50, end[1] + 34, 4.6), (end[0] - 82, end[1] + 18, 6),
                                       (end[0] - 62, end[1] + 2, 9), (end[0] - 13, end[1], 12)], 4.4, m["rubber"], 9, 8))  # fmt: skip
    parts += sk.wall_plug(m, end[0], end[1], 0)
    # mouse: thin black cable from its far end to the slot in the rear of the keyboard, 2 1/2 feet
    turn = geo.Matrix.Rotation(geo.math.radians(TURN), 4, "Z")
    a, b = add(MOUSE, turn @ geo.Vector((0, sk.ML / 2 - 3, 19))), add(MOUSE, turn @ geo.Vector((0, sk.ML / 2 + 24, 16)))
    k = add(KEYS, (128, 205, 40))
    loose = [(x, y, DESK + z) for x, y, z in ((446, -112, 3), (430, -52, 1.9), (350, -40, 1.9), (270, -62, 6))]
    parts.append(sk.wire("mousecable", [a, b, *loose, (k[0] + 8, k[1] + 24, k[2] - 12), (k[0], k[1] + 8, k[2] - 1), (k[0], k[1] - 9, k[2])], 1.9, m["rubber"], 7, 11))
    return parts


def build(a, arts):
    m = materials(a)
    unit, panels = star8010_unit.cabinet(m, arts)
    place([*unit, *(p for ps in panels.values() for p in ps)], UNIT)
    glass, screen = star8010_crt.display(m, arts)
    place([glass, *screen], SCREEN)
    keys, lid = star8010_keys.keyboard(m, arts)
    place([*keys, *lid], KEYS)
    mouse = place(star8010_keys.mouse(m), MOUSE, TURN)
    cables = cabling(m)
    table = desk(m)
    merge([*screen, *keys, *mouse], [(m["dark"], m["rubber"])])
    merge(cables, [(m["dark"], m["rubber"])])

    def far():
        """Silhouette solids; the bake paints the rest on them."""
        c, u, s, k = m["case"], star8010_unit, star8010_crt, star8010_keys
        w = u.W / 2
        body = [u.slab((-w, w), (0, u.BODY), (u.FOOT, u.H), 4, c, "f", 1), u.slab((-w, w), (u.BODY - 5, u.D), (u.HOOD, u.BUMP), 4, c, "f", 1),
                u.slab((-w, w), (118, 478), (16, u.FOOT), 0, c, "f")]
        geo.cut(body[0], [u.window(-20, u.IN)], c)
        body += [u.slab((x - 19, x + 19), (y - 25, y + 25), (0, 58), 0, c, "f") for x in (-118, 118) for y in (62, 508)]
        body.append(u.slab((-108, 108), (u.IN - 15.6, u.IN), (513.5, 520), 0, c, "f"))  # ledge of the drive's door
        place(body, UNIT)

        def r(w, h, y, dz=0.0, rad=20):
            return s.ring(w, h, rad, y, dz, 3, 2)

        head = [geo.loft("f", [r(352, 306, s.D, -6), r(388, 340, 320, -2), r(s.W - 3, s.H - 3, s.BACK), r(s.W, s.H, lambda x, z: s.bow(x, z) + 9),
                               r(s.W - 14, s.H - 14, s.bow), r(362, 283, lambda x, z: s.bow(x, z) + 0.5, -2, 16),
                               r(s.OPEN[0], s.OPEN[1], lambda x, z: geo.tube_y(x, z, 0, s.APEX, s.RADIUS) + 0.6, 0, 16)], c, True, False)]  # fmt: skip
        w, d, y = s.FOOT
        head.append(geo.loft("f", [geo.xy(geo.rrect(w - 2 * i, d - 2 * j, 10, 1, 0, y), z) for i, j, z in ((0, 0, 0), (0, 0, 15), (11, 17, 62))], c))
        head.append(u.slab((-s.TRAY[0] / 2, s.TRAY[0] / 2), (y - s.TRAY[1] / 2, y + s.TRAY[1] / 2), (s.TRAY[2], 104), 0, c, "f"))
        place(head, SCREEN)
        cos = geo.math.cos(geo.math.radians(k.SLOPE)) * k.D
        rise = cos * k.TAN
        wedge = [(2, 31 - 13), (0, 31), (cos, 31 + rise), (cos + 2, 18 + rise), (cos - 10, 4), (14, 4)]
        kbd = [geo.prism("f", wedge, "x", -k.W / 2, k.W / 2, c)]
        blocks = [(0, 14.5, 0, 4), (2.68, 11.68, 4, 5), (1.38, 13.38, -2, -1), (-2.99, -0.49, 0, 4), (15.1, 18.6, 0, 4)]
        for x0, x1, r0, r1 in blocks:
            o = geo.box("f", ((x1 - x0) * k.U - 5, (r1 - r0) * k.U - 5, 8), ((x0 + x1) / 2 * k.U + k.X0, k.ROW0 - (r0 + r1) / 2 * k.U + 1, 0), c, 0)
            kbd.append(k.lay(o))
        place(kbd, KEYS)
        rat = place([geo.hull("f", [(-29, -42, 0), (29, -42, 0), (25, 42, 0), (-25, 42, 0)], [(-20, -27, 33), (20, -27, 33), (18.6, 34, 37), (-18.6, 34, 37)], c)], MOUSE, TURN)
        return [*body, *head, *kbd, *rat, *desk({"desk": c}, False)]

    def at(p):
        return add(UNIT, p)

    def panel(parts, pivot, move, order, of="processor"):
        return {"of": of, "parts": parts, "pivot": pivot, "move": move, "order": order}

    return {
        "far_size": 2048,
        "groups": {"processor": unit, "display": screen, "keyboard": keys, "mouse": mouse, "cables": cables, "desk": table},
        "panels": {
            "panel_top": panel(panels["panel_top"], at((0, 0, 600)), (0, 0, 160), 1),
            "panel_front": panel(panels["panel_front"], at((0, 0, 60)), (0, -200, 0), 2),
            "panel_rear": panel(panels["panel_rear"], at((0, 598, 105)), (0, 220, 0), 3),
            "panel_left": panel(panels["panel_left"], at((-152, 280, 590)), (-130, 0, 0), 4),
            "panel_right": panel(panels["panel_right"], at((152, 280, 590)), (130, 0, 0), 4),
            "panel_keytop": panel(lid, add(KEYS, (0, 100, 30)), (0, 0, 80), 1, "keyboard"),
        },
        "controls": star8010_live.controls(unit, UNIT, (0, star8010_unit.PANEL_IN, star8010_unit.HINGE), (0, star8010_unit.IN + 1, 492)),
        "glass": glass, "ground": paint(m["case"]), "far": far, "noao": (),
        "ao_size": {"processor": (2048, 2048), "display": (2048, 2048), "keyboard": (2048, 1024), "mouse": (512, 512), "cables": (512, 512), "desk": (1024, 1024)},
        "planar": {"keyboard": ("key",)},
    }  # fmt: skip
