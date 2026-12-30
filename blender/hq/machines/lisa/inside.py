"""Apple Lisa 2, openable: what comes off, in which order, and what each part is.

Order of steps 1-7 from the Lisa 2 Owner's Guide (1984), pages 70-71 and 91-92, and videos of the same
machine; the last four are ESTIMATED from the exploded drawing in the Illustrated Parts List.
Places are those of `lisa_case`: x right seen from the front, y back, z up.
"""

import json
import math

import geo
from machines.indy.boards import cheap_box, loose, swatch
from machines import place
from machines.bbc import slim
from machines.lisa import boards as bd, case, chassis as ch, inside_art as lisa_inside_art, rear
from openable import Part, closed, move

CPU = (0, -105, 0)
STEPS = (
    "Push the two pads under the front panel and pull the panel off",
    "Unplug the mouse, undo the two thumbscrews and take the back panel off",
    "Slide the power supply out",
    "Pull the card cage out",
    "Lift out the system I/O and processor boards",
    "Lift out the two memory boards",
    "Undo the thumbscrew and slide the disk drive out",
    "Lift the top cover off",
    "Take off the side panels",
    "Draw the picture tube out",
    "Lift out the video board",
)


def tube(m, arts, edge):
    """Clinton 12-inch tube with its band, yoke, anode lead and the maker's labels."""
    cx, cz = case.FX(507.5), case.FV(384.5)
    k = loose(arts)
    w, h = 252.0, 182.0
    n = 9

    def ring(w_, h_, r, y, curved=0.0):
        pts = case.dense(geo.xz(geo.rrect(w_, h_, r, 5, 0, 0), 0), 30)
        for p in pts:
            p.y = y + (geo.tube_y(p.x, p.z, 0, case.TUBE[1], case.TUBE[0]) - 7) * curved
        return pts

    # face plate edge, belly, funnel, neck: rounded rectangle turning into a circle
    table = [(w, h, 16, 7.2, 1), (w + 5, h + 5, 19, 12, 1), (w + 6, h + 6, 21, 40, 0.3), (w + 2, h + 2, 24, 58, 0), (w - 16, h - 12, 34, 78, 0), (206, 152, 46, 104, 0),
             (164, 126, 50, 130, 0), (118, 98, 44, 153, 0), (78, 70, 34, 170, 0), (56, 54, 26.9, 180, 0), (40, 40, 19.9, 190, 0), (30, 30, 14.9, 202, 0)]  # fmt: skip
    count = len(ring(w, h, 16, 0))
    loops = []
    for a, b, r, y, c in table:
        pts = ring(a, b, r, y, c)
        if len(pts) != count:  # `dense` puts fewer points on a short side: take them by angle from the first ring
            ref = ring(w, h, 16, 0)
            pts = [geo.Vector((p.x * a / w, y, p.z * b / h)) for p in ref]
            for p in pts:  # towards an ellipse as it narrows
                q = math.hypot(p.x / (a / 2), p.z / (b / 2))
                t = min(1.0, max(0.0, (240 - a) / 130))
                p.x, p.z = p.x * (1 - t + t / q), p.z * (1 - t + t / q)
        loops.append(pts)
    bulb = geo.loft("bulb", loops, m["bulb"], cap0=False)
    out = [bulb]
    # band of black rubber and steel round the belly, an ear at every corner
    band = [ring(w + 7.4, h + 7.4, 22, y) for y in (40, 41, 55, 56)]
    out.append(geo.loft("band", band, m["steel"], cap0=False, cap1=False))
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = sx * 127, sz * 92
            ear = geo.prism(
                "ear",
                [
                    (x - sx * 24, z + sz * 5),
                    (x + sx * 5, z + sz * 5),
                    (x + sx * 5, z - sz * 22),
                    (x, z - sz * 26),
                    (x - sx * 28, z),
                ][:: sx * sz],
                "y",
                44,
                45.6,
                m["steel"],
            )
            out.append(ear)
            k.at(x - sx * 0.6, 44, z - sz * 0.6, rx=90)
            k.tube([(5, 0), (5, 2.4), (3.4, 3.2)], "silver", n=6)
    # yoke: white former, red and taped windings, clamp; centring rings, clear neck, plug
    k.at(0, 178, 0, rx=-90)
    k.tube(
        [
            (29, 0),
            (40, 2),
            (40, 5),
            (30, 6, "wwire"),
            (30, 8),
            (31, 9, "winding"),
            (28, 24),
            (28, 24.4, "tape"),
            (27, 34),
            (29, 35, "wwire"),
            (29, 38),
            (22, 48),
            (16, 49, "wwire"),
            (15, 49.4),
        ],
        "wwire",
        n=28,
    )
    k.tube([(14.2, 24), (14.2, 98, "clear"), (13, 101)], "clear", n=20)
    k.tube([(17, 54), (18, 55), (18, 58), (17, 59)], "wwire", n=20)
    k.tube([(17, 61), (18, 61.4), (18, 64), (15, 65)], "silver", n=20)
    k.box(9, 6, 8, "silver", 20, 0, 58)
    k.tube([(10, 78), (10, 97, "silver")], "gold", n=14)
    k.tube([(16, 99), (16.6, 100), (16.6, 110), (8, 114)], "wwire", n=20)
    for i in range(n):
        a = 2 * math.pi * i / n
        k.box(5, 5, 7, "green", 36 * math.cos(a), 36 * math.sin(a), 1)
    # anode: red rubber ring drawn on the glass, grey cup, lead to the flyback
    k.at(8, 129, 67, rx=-38)
    k.tube([(28, -0.8), (28, 0.4), (21, 1.0)], "winding", n=28)
    k.tube([(20, 1.2), (18, 3, "clear"), (7, 6), (6, 11), (3.6, 13)], "clear", n=24)
    k.at()
    V = geo.Vector
    lead = [
        V(p)
        for p in (
            (8, 136, 77),
            (2, 145, 86),
            (-18, 140, 86),
            (-42, 134, 84),
            (-52, 158, 74),
            (-44, 188, 62),
            (-20, 214, 52),
        )
    ]
    out.append(swatch(geo.tube("lead", bd.smooth(lead), 2.6, m["print"], 8, 1), arts["rwire"]))
    for i, col in enumerate(("rwire", "ywire", "gwire", "bwire")):
        pts = [
            V((6 + i * 2, 288, 6)),
            V((22, 280, 16 + i)),
            V((34 + i * 3, 250, 14)),
            V((52 + i * 3, 224, -6)),
            V((66 + i * 4, 214, -30)),
        ]
        out.append(swatch(geo.tube("lead", bd.smooth(pts), 1.1, m["print"], 5, 1), arts[col]))
    out.append(k.make("bits", m["print"]))

    def patch(name, wd, ht, x, t, side="top"):
        """Label on the funnel: found by a ray from outside onto the bulb."""
        deps = geo.bpy.context.evaluated_depsgraph_get()
        obj = bulb.evaluated_get(deps)

        def at(u, v):
            if side == "top":
                ok, hit, nrm, _ = obj.ray_cast(V((x - u * wd, t - v * ht, 160)), V((0, 0, -1)))
            else:
                ok, hit, nrm, _ = obj.ray_cast(V((180, t - v * ht, x + u * wd)), V((-1, 0, 0)))
            return tuple(hit + nrm * 0.35) if ok else (x, t, 100)

        return geo.wrap_decal(
            "label",
            at,
            m["marks"] if name == "danger" else m["print"],
            arts["mark_danger" if name == "danger" else name],
            6,
            6,
        )

    out += [
        patch("tube_label", 64, 36, -6, 78),
        patch("danger", 32, 32, 66, 80),
        patch("tube_number", 20, 12.7, -66, 84),
    ]
    for p in out:
        geo.move(p, (cx, 0, cz))
        case.lean(p)
    return [*out, *edge]


def supply(m, arts, seen):
    """Power supply: a folded tray that carries the board, its front and rear plates."""
    z, k = m["zinc"], loose(arts)
    x0, x1, y0, y1 = -219.6, -157.0, 183.0, 369.0
    zb, zt = 20.0, 273.0
    inlet = geo.box("s", (20, 20, 24), (rear.U(403.4), y1, rear.V(221.8) - 12), None, 0)
    back = cheap_box((70, 1.2, 282 - 13.6), (-186.4, y1 - 0.6, 13.6), z)
    cut = [inlet]
    for top, rows in ((264, 30), (228, 58), (166, 46)):  # three groups of upright slots
        cut += [geo.box("s", (4.4, 12, rows), (-164 - i * 6.6, y1, top - rows), None, 0) for i in range(6)]
    cut += [geo.cylinder("s", 5.4, y1 - 6, y1 + 6, "y", None, (rear.U(435.7), rear.V(v)), 16) for v in (58.0, 78.4)]
    geo.cut(back, cut, z)
    front = cheap_box((x1 - x0, 1.2, zt - zb), ((x0 + x1) / 2, y0 + 12, zb), z)
    geo.cut(
        front,
        [
            geo.box("s", (12, 8, 92), (-213.4, y0 + 12, 123), None, 0),
            *[
                geo.cylinder("s", 2.0, y0, y0 + 20, "y", None, (-198 + i * 5.4 + (j % 2) * 2.7, 34 + j * 4.7), 6)
                for i in range(7)
                for j in range(14)
            ],
        ],
        z,
    )
    out = [back, front, cheap_box((1.2, y1 - y0 - 12, zt - zb), (x0 + 0.6, (y0 + 12 + y1) / 2, zb), z)]
    out += [cheap_box((9, y1 - y0 - 13, 1.2), (x0 + 5, (y0 + 12 + y1) / 2, q), z) for q in (zb, zt - 1.2)]
    # tab at the foot with the captive screw
    out.append(cheap_box((54, 6, 1.2), (-188, y1 + 3, 15), z))
    k.at(-165, y1 + 5, 16)
    k.tube([(5.4, 0), (6.4, 0.6), (6.4, 9), (5.4, 10)], "silver", n=22)
    k.box(9, 1.2, 0.1, "chip", z=10)
    k.at()
    ch.screws(
        k,
        [(-161, y1, q, "y") for q in (92, 74)]
        + [(-172, y1, 78, "y"), (-172, y1, 34, "y"), (-161, y1, 268, "y"), (-215, y1, 262, "y")],
        2.8,
    )
    # board: front edge forward, parts towards the cards
    out += bd.stand(bd.supply(m, arts), (-216.4, y0, 271), (0, 90, 90))
    lf = (-1, 0, 0)

    def label(name, w, x, zc, y, right):
        r = arts[name]
        h = w * (r[3] - r[1]) / (r[2] - r[0]) * lisa_inside_art.SIZE[1] / lisa_inside_art.SIZE[0]
        return geo.decal("label", w, h, (x, y, zc), right, (0, 0, 1), m["print"], r)

    out.append(label("supply_rear", 47, -188, 112, y1 + 0.15, lf))
    out.append(label("supply_rating", 24, -203.4, 57, y1 + 0.15, lf))
    out.append(label("supply_model", 40, -184, 180, y0 + 11.2, (1, 0, 0)))
    out.append(k.make("bits", m["print"]))
    # the closed machine's own inlet and picture knobs
    return [*out, *[o for o in seen if not o.name.startswith(("inletplate", "d_power"))]]


def insides(a, arts, kit):
    m = bd.materials(a, case.materials(a))
    ink = arts["inside"]
    system = kit["system"]
    i = next(i for i, o in enumerate(system) if o.name.startswith("inletplate"))
    fixed, seen = system[:i], system[i:]
    sides = [o for o in fixed if o.name.startswith("side")]
    edge = [o for o in fixed if o.name.startswith("tube_edge")]
    base = [o for o in fixed if o not in sides and o not in edge]
    for o in [*seen, *kit["panel_ports"], *edge]:  # mine are built in the cabinet's frame
        geo.move(o, tuple(-c for c in CPU))
    left = min(sides, key=lambda o: o.data.vertices[0].co.x)
    out = {
        "chassis": [*ch.chassis(m, ink), *ch.loose_ends(m, ink)],
        "power_supply": supply(m, ink, seen),
        "card_cage": [
            *ch.cage(m, ink, kit["panel_ports"]),
            *bd.stand(bd.mother(m, ink), (224, 263, 21.5), (0, 0, 180)),
        ],
        "io_board": bd.stand(bd.io(m, ink), (138.2, 346, 266), (-90, 0, 180)),
        "cpu_board": bd.stand(bd.cpu(m, ink), (-137.3, 325, 266), (90, 0, 0)),
        "memory_2": bd.stand(bd.memory(m, ink), (-137.3, 302, 191), (90, 0, 0)),
        "memory_1": bd.stand(bd.memory(m, ink), (-137.3, 276, 191), (90, 0, 0)),
        "disk_drive": ch.drive(m, ink),
        "video_board": bd.stand(bd.video(m, ink), (-35.6, 259, 284), (90, 0, 0)),
        "picture_tube": tube(m, ink, edge),
    }
    place([o for obs in out.values() for o in obs], CPU)
    return out | {
        "base": base,
        "cable_keyboard": kit["cables"],  # stays plugged in
        "mouse": kit["panel_mouse"],
        "cable_mouse": kit["panel_mouse_lead"],
        "front_panel": kit["panel_front"],
        "back_panel": kit["panel_back"],
        "top_cover": kit["panel_cover"],
        "side_left": [left],
        "side_right": [o for o in sides if o is not left],
        "screen": kit["screen"],
    }


# id: name, note, motions (step, by, span), side of its AO map, parent
INFO = {
    "base": ("Base and feet", "The floor of the cabinet. The feet at the front leave room to push the keyboard underneath.", [], 1024, None),
    "chassis": ("Chassis", "Folded zinc-plated steel. The box in the middle wall makes room for the neck of the tube.", [], 1536, None),
    "mouse": ("Mouse", "One button; its plug latches into the port plate, so it comes off first.", [(2, (0, 34, 0), (0, 0.2)), (2, (340, 0, 0), (0.2, 0.6))], 512, None),
    "cable_mouse": ("Mouse lead", "It plugs in at the rear, and latches there.", [], None, "mouse"),
    "cable_keyboard": ("Keyboard cord", "A coiled cord with a plug like that of headphones; the socket is in the front of the computer.", [], None, None),
    "front_panel": ("Front panel", "Two pads underneath release it: no tools.", [(1, (0, -330, 0)), (1, (-450, 0, -60), (0.6, 1))], 1024, None),
    "back_panel": ("Back panel", "Covers the card cage. Behind it are the boards and the power supply.", [(2, (0, 170, 0), (0.4, 0.6)), (2, (560, 0, 0), (0.6, 1))], 1024, None),
    "power_supply": ("Power supply", "Datapower, Apple part 699-0189: 5, 12, 35, -5 and -12 volts.", [(3, (0, 250, 0), (0, 0.6)), (3, (-190, 0, 0), (0.6, 1))], 1536, None),
    "card_cage": ("Card cage", "Processor, memory and I/O boards stand on the motherboard; the whole cage slides out.", [(4, (0, 255, 0))], 1024, None),
    "io_board": ("System I/O board", "Serial and parallel ports, keyboard, mouse, disk and the clock with its batteries.", [(5, (0, 0, 290), (0, 0.6)), (5, (-300, 0, 0), (0.6, 1))], 1024, "card_cage"),
    "cpu_board": ("Processor board", "Motorola 68000 at 5 MHz, with memory management built from ordinary logic chips.", [(5, (0, 0, 290), (0.3, 1))], 1024, "card_cage"),
    "memory_1": ("Memory board 1", "512 KB in 72 chips; the extra eight hold parity.", [(6, (0, 0, 270), (0.3, 1))], 1024, "card_cage"),
    "memory_2": ("Memory board 2", "The same board as the first. Two of them make 1 MB.", [(6, (0, 0, 270), (0, 0.6)), (6, (300, 0, 0), (0.6, 1))], 1024, "card_cage"),
    "disk_drive": ("Disk drive and its cage", "Sony 3.5-inch drive, 400 KB a disk. It replaced the two Twiggy drives of the first Lisa.", [(7, (0, -300, 0), (0, 0.7)), (7, (160, 0, 0), (0.7, 1))], 1024, None),
    "top_cover": ("Top cover", "It slopes down towards the front. The slots at the rear let warm air out.", [(8, (0, 0, 430))], 1024, None),
    "side_left": ("Left side panel", "Plastic over the steel chassis. The slots along the top let warm air out.", [(9, (-190, 0, 0))], 1024, None),
    "side_right": ("Right side panel", "Plastic over the steel chassis. The slots along the top let warm air out.", [(9, (190, 0, 0))], 1024, None),
    "picture_tube": ("Picture tube", "Clinton 12-inch monochrome, 720 by 364 dots.", [(10, (0, -330, 0))], 1024, None),
    "screen": ("Screen", "The picture on the tube. Its dots are taller than they are wide.", [], None, "picture_tube"),
    "video_board": ("Video board", "Deflection and high voltage for the tube, with six trimmers along its upper edge.", [(11, (0, 0, 270))], 1024, None),
}  # fmt: skip


def open_art(a):
    return lisa_inside_art.artwork(a)


def open_kit(a, arts):
    from machines.lisa import model as lisa

    objs = insides(a, arts, closed(lisa.build(a, arts), "system", "mouse", "cables"))
    made = []
    for name, (label, note, moves, size, parent) in INFO.items():
        made.append(
            Part(
                name,
                label,
                objs.pop(name),
                [move(*q) for q in moves],
                parent,
                ao=(size, size) if size else None,
                note=note,
            )
        )
    if objs:
        raise ValueError(f"parts without a row in INFO: {json.dumps(list(objs))}")
    for p in made:
        if p.id not in ("memory_2", "screen"):
            slim.trim(p)
    part = {p.id: p for p in made}
    slim.twin(part["memory_2"], part["memory_1"], (0, 26, 0))
    slim.sheet(made, "lisa_decals", a)
    return {"parts": made, "steps": STEPS, "at": (0, 0, 0), "replaces": ["system", "mouse", "cables"]}
