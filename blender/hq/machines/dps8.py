"""Honeywell VIP7201 display terminal, for the Multics station (Honeywell DPS-8/M). Desk frame: origin at the
desk-top centre, front -Y, millimetres.

Only the terminal; the DPS-8/M cabinets are a machine of their own, dps8_racks.

How it comes apart (three screws along the lower rear edge, terminals-wiki photo 3; the rest is ESTIMATE):
0. pull the keyboard plug, the two data plugs and the mains plug.
1. panel_hood: undo the three screws, draw the rear hood straight back, 260 mm. The front frame with the
   black fascia, the tube and the bottom plate stays; the sockets sit on the board and stay too.
panel_keytop: undo the screws under the keyboard, lift its upper shell 80 mm. The keys stay.
"""

import geo
from machines import dps8_art, dps8_case, dps8_keys, dps8_rear, paint

TERM, KEYS = (0, -100, dps8_case.FOOT), (0, -287, 0)


def art(a):
    return dps8_art.artwork(a)


def place(obs, at):
    return [geo.move(o, at) for o in obs]


def plus(p, q):
    return tuple(a + b for a, b in zip(p, q, strict=True))


def fills(m):
    """Black stand-ins for the insides, close behind the slots, the seam and the sockets."""
    v = m["void"]
    core = []
    # (height, height of the outline taken there, inset at the front, at the rear): 4 mm inside the hollow of the case
    for z, at, front, rear in ((4.0, 4, 45, 22), (58, 58, 63, 26), (66, 66, 80, 16), (73, 73, 80, 13), (100, 100, 75, 13), (145, 158, 75, 9), (172, 185, 75, 9),
                               (200, 213, 75, 9), (235, 248, 75, 9), (262, 275, 72, 9), (280, 293, 50, 9), (288, 300, 42, 9)):  # fmt: skip
        core.append([geo.Vector((p.x, p.y, z)) for p in dps8_case.level(at, 13 if 100 < z < 270 else 10, front, rear)])
    out = [geo.loft("fill_core", core, v)]
    for s in (-1, 1):  # behind the seam between frame and hood, along each flank
        strip = []
        for z in (4, 40, 58, 63, 66, 70, 95, 120, 150, 180, 210, 240, 262, 280):
            a, b = (dps8_case.level(z, 6.5)[i] for i in (6, 7))
            mid = 54 + (z - 68) * 0.2027
            q = [(a.x + (b.x - a.x) * (y - a.y) / (b.y - a.y), y) for y in (mid - 9, mid + 9)]
            strip.append([geo.Vector((s * (x - e), y, z)) for (x, y), e in ((q[0], 0), (q[1], 0), (q[1], 1.5), (q[0], 1.5))])
        out.append(geo.loft("fill_seam", strip, v))
    return out


def build(a, arts):
    m = dps8_case.materials(a)
    frame, hood = dps8_case.shell(m["case"], dps8_rear.holes())
    for c in dps8_case.fascia_cutters():
        geo.cut(frame, [c], m["case"])
    glass, edge = dps8_case.tube(m)
    front = [frame, dps8_case.fascia(m), dps8_case.bezel(m), edge, *dps8_case.controls(m, arts)]
    back = [hood, *dps8_rear.name(m), *dps8_rear.plaques(m), *dps8_rear.labels(m, arts)]
    fixed = [*front, *dps8_rear.ports(m, arts), *dps8_rear.bottom(m, arts), *dps8_rear.notch(m), *fills(m)]
    niche = [o for o in fixed if o.name.split(".")[0] in ("d_main", "d_aux", "d_kb", "line")]
    fixed = [o for o in fixed if o not in niche]
    back += niche
    mains = dps8_rear.mains(m, -dps8_case.FOOT)
    place([*fixed, *back, *mains, glass], TERM)
    keys, lid = dps8_keys.keyboard(m, arts)
    place([*keys, *lid], KEYS)
    cables = dps8_keys.cord(m, plus(dps8_keys.EXIT, KEYS), plus((dps8_rear.KB, dps8_rear.NICHE - 3.0, dps8_rear.JZ), TERM))

    def far():
        """Silhouette solids; the bake paints the rest on them."""
        c = m["case"]
        zs = [0.0, 64.2, 66.2, 95, 134, 160, 195, 217, 250, 290, 300, 306, 311]
        loops = []
        for z in zs:
            lp = dps8_case.level(z)
            half = [lp[i] for i in (0, 2, 4, 6, 7, 10, 12)]
            loops.append(half + [geo.Vector((-p.x, p.y, p.z)) for p in reversed(half)])
        shell = geo.loft("f", loops, c)
        x0, x1, z0, z1, r = dps8_case.MOUTH
        w, h, gr = dps8_case.GLASS
        cx, cz = dps8_case.TUBE
        ring = [geo.xz(geo.rrect(x1 - x0, z1 - z0, r, 3, (x0 + x1) / 2, (z0 + z1) / 2), y) for y in (-12, 2)]
        ring += [geo.xz(geo.rrect(w, h, gr, 3, cx, cz), 34), geo.xz(geo.rrect(w, h, gr, 3, cx, cz), 46)]
        geo.cut(shell, [dps8_case.lean(geo.loft("s", ring, None))], c)
        feet = [geo.box("f", (d, d, 9.5), (s * x, y, -9), c, 0) for s in (-1, 1) for x, y, d in ((91, 336, 17), (105, 119.5, 6.5))]
        kbd = geo.loft("f", [geo.xy(geo.rrect(404, 173, 3, 1, 0, 88), 2), geo.xy(geo.rrect(407, 176, 4, 1, 0, 88), 6),
                             geo.xy(geo.rrect(405, 173, 4, 1, 0, 88.5), lambda x, y: dps8_keys.deck(y) - 5),
                             geo.xy(geo.rrect(398, 162, 3, 1, 0, 92), lambda x, y: dps8_keys.deck(y))], c)  # fmt: skip
        u, mid = dps8_keys.U, dps8_keys.MID
        rows = [dps8_keys.lay(geo.box("f", ((b - a0) * u - 3, (q - p) * u - 3, 12), (((a0 + b) / 2 - mid) * u, (0.5 - (p + q) / 2) * u, -2.5), c, 0))
                for a0, b, p, q in ((0, 15.5, 0, 4), (0.5, 15, 4, 5), (2.25, 12.25, 5, 6), *((16 + i, 17 + i, 0, 5) for i in range(4)))]  # fmt: skip
        return [*place([shell, *feet], TERM), *place([kbd, *rows], KEYS)]

    room = ((-150, 112, 14), (150, 318, 170))
    return {
        "groups": {"terminal": fixed, "keyboard": keys, "cables": [*cables, *mains]},
        "panels": {
            "panel_hood": {"of": "terminal", "parts": back, "pivot": (0, 100, 100), "move": (0, 260, 0), "order": 1},
            "panel_keytop": {"of": "keyboard", "parts": lid, "pivot": (0, -200, 20), "move": (0, 0, 80), "order": 1},
        },
        "bays": {"terminal": tuple(plus(p, TERM) for p in room)},
        "glass": glass, "ground": paint(m["case"]), "far": far, "noao": (),
        "ao_size": {"terminal": (2048, 2048), "keyboard": (2048, 1024), "cables": (1024, 1024)},
        "planar": {"keyboard": ("key",)},
    }  # fmt: skip

