"""Front of the ICL TeamServer Hi above its lower half: the sliding door with bar and badge, and the panel it hides, with three drives,
key switch and two buttons. Door from the photos; the panel ESTIMATE but for its parts and their order (icl.sources.md)."""

import math

import geo
from geo import Vector

from machines import icl_case as case
from machines import icl_layout as lay
from machines.dim8100_live import tag
from machines.dl380g9_kit import block, disc, rect, sheet, turned
from machines.presario5000_live import drive_tray

X = lay.DOOR["x"]
RY = lay.RY


def bow(x):
    """Depth of the door's face."""
    return lay.DOOR["y1"] - lay.DOOR["bow"] * (1 - (x / X) ** 2)


def outline(d, y, n=22):
    """Lower edge from left to right, then the arched top back again, `d` in from the edge; y a depth or 'face' + offset."""
    xs = [(-X + d) + 2 * (X - d) * i / n for i in range(n + 1)]
    f = y if callable(y) else lambda x: y
    low = [Vector((x, f(x), lay.DOOR["z0"] + d)) for x in xs]
    return low + [Vector((x, f(x), lay.crest(x) - d)) for x in reversed(xs)]


def door(m, arts):
    """Hollow moulding, 2.4 mm walls; its pieces all carry the control `door_front`."""
    n = 22
    rings = [
        outline(2.6, lay.DOOR["y0"] - 7.4),
        outline(2.4, lay.DOOR["y0"]),
        outline(0.4, lay.DOOR["y0"]),
        outline(0, lay.DOOR["y0"] - 0.4),
    ]
    rings += [outline(i, lambda x, a=a: bow(x) + a) for i, a in reversed(geo.edge_arc(2.2, 4))]
    ob = case.grid("door", rings, m["cream"], True, 40)
    bm = geo.bmesh.new()
    bm.from_mesh(ob.data)
    faces = [(outline(2.2, bow), 1), (outline(2.6, lay.DOOR["y0"] - 7.4), -1)]
    for pts, turn in faces:
        vs = [bm.verts.new(p) for p in pts]
        for i in range(n):
            q = (vs[i], vs[i + 1], vs[2 * n - i], vs[2 * n + 1 - i])
            bm.faces.new(q[::turn])
    geo.bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    geo.bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    geo.shade(ob, math.radians(40))
    return tag("door_front", ob, *bar(m), *badge(m, arts))


def bar(m):
    """Bright half-round bar across the door, a dark line above and below, 2 mm longer than the door at the right."""
    z0, z1 = lay.DOOR["strip"]
    zm, h, n = (z0 + z1) / 2, (z1 - z0) / 2, 22
    ends = (-X + 0.4, X + 2.0)
    rows = []
    for i in range(n + 1):
        x = ends[0] + (ends[1] - ends[0]) * i / n
        y = bow(max(-X, min(X, x)))
        arc = [(math.cos(a), math.sin(a)) for a in (math.pi * k / 10 for k in range(11))]
        rows.append([Vector((x, y - 0.2 - 4.4 * s, zm - h * c)) for c, s in arc])
    ob = case.grid("bar", rows, m["bright"], False, 50)
    case.look(ob, (0, -1, 0))
    caps = [
        case.look(
            geo.face(
                "barend",
                r
                + [Vector((r[-1].x, r[-1].y + 6 * (i > 0), r[-1].z)), Vector((r[0].x, r[0].y + 6 * (i > 0), r[0].z))][
                    : 2 * i
                ],
                (2 * i - 1, 0, 0),
                m["bright"],
            ),
            (2 * i - 1, 0, 0),
        )
        for i, r in enumerate((rows[0], rows[-1]))
    ]
    lines = []
    for z in (z0 - 0.5, z1 + 0.5):
        net = [
            [Vector((x, bow(x) - 0.06, z + e)) for e in (-0.55, 0.55)]
            for x in (-X + 0.3 + (2 * X - 0.6) * i / n for i in range(n + 1))
        ]
        lines.append(case.look(case.grid("barline", net, m["dark"]), (0, -1, 0)))
    return [ob, *caps, *lines]


def badge(m, arts):
    """Dark plate at the photographed place and size; what stood on it in 1994 is an ESTIMATE."""
    x, z, w, h = lay.BADGE
    y = bow(x)
    a = math.degrees(math.atan2(bow(x + w / 2) - bow(x - w / 2), w))
    pl = geo.loft(
        "badgeplate",
        [geo.xz(geo.rrect(w - 2 * i, h - 2 * i, 0.9, 2), q) for i, q in ((0, 0.6), (0, -0.5), (0.3, -0.8))],
        m["navy"],
        False,
        True,
    )
    pic = geo.decal("d_badge", w - 1.0, h - 1.0, (0, -0.86, 0), (1, 0, 0), (0, 0, 1), m["print"], arts["badge"][0])
    return [geo.move(o, (x, y, z), (0, 0, a)) for o in (pl, pic)]


# --- the panel behind the door


def drive_panel(m, arts):
    """Upper front moulding with the openings for three half-height drives, key switch and buttons."""
    k = m["body"]
    z0, half = lay.SEAM + 0.5, lay.W / 2
    ob = case.shell("upperfront", z0, 760, k, True)
    geo.cut(
        ob, [geo.prism("c", [(-lay.RX, z0 - 5), (lay.RX, z0 - 5), (lay.RX, 770), (-lay.RX, 770)], "y", -5, 20, None)]
    )
    top = lambda x, y, d=0.0: (x, y, case.foot_z(x) + d)  # noqa: E731
    geo.cut(
        ob,
        [
            geo.hull(
                "c",
                [top(-half - 5, -5), top(half + 5, -5), top(half + 5, 25), top(-half - 5, 25)],
                [(-half - 5, -5, 800), (half + 5, -5, 800), (half + 5, 25, 800), (-half - 5, 25, 800)],
                None,
            )
        ],
    )
    r, o = lay.RX, 0.6
    edge = [(-r, z0), (r, z0), (r, case.foot_z(r) + 1), (-r, case.foot_z(-r) + 1)]
    (kx, kz), (ax, az), (bx, bz) = lay.KEY, lay.BUTTON1, lay.BUTTON2
    b0, b1 = lay.BX - lay.BW / 2, lay.BX + lay.BW / 2
    holes = [
        rect(b0, b1, lay.BAYS[2], lay.BAYS[0] + lay.BH),
        disc(kx, kz, 11.2, 28),
        disc(ax, az, 5.8, 20),
        disc(bx, bz, 5.8, 20),
    ]
    face = sheet("panelface", edge, holes, RY, RY + 2.5, m["face"], rim=False)
    sides = []
    for s in (-1, 1):  # sides of the recess
        x = s * r
        sides.append(
            case.look(
                geo.face("panelside", [(x, o, z0), (x, RY, z0), top(x, RY, 1), top(x, o, 1)], (-s, 0, 0), k), (-s, 0, 0)
            )
        )
    gap = block("fill_gap", -r, r, RY + 0.4, RY + 1.4, z0 - 3, z0 + 3, m["void"])  # behind the joint to the lower front
    return [
        ob,
        face,
        *sides,
        gap,
        *key_switch(m, arts, kx, kz),
        *tag("button_service", *button(m, ax, az)),
        *tag("button_reset", *button(m, bx, bz)),
    ]


def key_switch(m, arts, x, z):
    """Lock with three positions; ICL's signs for off, standby and normal round it. The key itself is out."""
    y = RY
    out = [turned("lockring", [(14.5, y - 0.1), (14.5, y - 1.2), (13.7, y - 1.8), (10.4, y - 1.8), (9.9, y - 0.6), (9.9, y + 4)], m["zinc"], x, z, 32, False, False),
           turned("lockcore", [(9.8, y + 0.6), (9.2, y + 0.2)], m["steel2"], x, z, 32, False, True)]  # fmt: skip
    a = math.radians(48)  # turned to normal
    slot = [
        (x + u * math.cos(a) - v * math.sin(a), z + u * math.sin(a) + v * math.cos(a))
        for u, v in ((-1.1, -5), (1.1, -5), (1.1, 5), (-1.1, 5))
    ]
    out.append(geo.face("keyhole", [(p, y + 0.12, q) for p, q in slot], (0, -1, 0), m["void"]))
    for name, deg in (("off", 138), ("standby", 90), ("normal", 42)):
        t = math.radians(deg)
        out.append(
            geo.decal(
                "d_key",
                7.4,
                7.4,
                (x + 22.5 * math.cos(t), y - 0.12, z + 22.5 * math.sin(t)),
                (1, 0, 0),
                (0, 0, 1),
                m["decal"],
                arts[f"key_{name}"][0],
            )
        )
    return out


def button(m, x, z):
    """Round push button in its hole."""
    y = RY
    cap = turned(
        "cap", [(5.2, y + 5), (5.2, y - 0.6), (4.6, y - 1.2), (3.4, y - 1.0)], m["bezel"], x, z, 20, False, True
    )
    return [cap]


def bezel(name, m, z, holes, mat="bezel"):
    """Front of a half-height drive, 146 x 41 mm, standing 1.5 mm out of the panel."""
    y, w, h = RY - 1.5, 146.4, 41.0
    x = lay.BX
    o = [
        geo.xz(geo.rrect(w - 2 * i, h - 2 * i, max(1.2 - i, 0.3), 2, x, z + lay.BH / 2), q)
        for i, q in ((0, y + 9), (0, y + 0.6), (0.6, y))
    ]
    rim = geo.loft(name, o, m[mat], False, False)
    face = sheet(name, geo.rrect(w - 1.2, h - 1.2, 0.6, 2, x, z + lay.BH / 2), holes, y, y + 3.0, m[mat], rim=False)
    return [rim, face]


def cd_rom(m, z):
    """Tray drive: door of the tray, lamp, eject button, headphone jack and volume wheel."""
    x, y = lay.BX, RY - 1.5
    d = (x - 66.5, x + 66.5, z + 15.6, z + 36.0)
    lamp, ej, jack, wheel = (
        rect(x + 25, x + 30, z + 7.4, z + 9.6),
        rect(x + 46, x + 62, z + 5.2, z + 11.0, 0.8, 2),
        disc(x - 60, z + 8.2, 3.1, 18),
        rect(x - 48, x - 36, z + 6.2, z + 10.2),
    )
    still = bezel("cdface", m, z, [rect(*d, 0.6, 1), lamp, ej, jack, wheel])
    front = sheet(
        "cddoor",
        rect(d[0] + 0.5, d[1] - 0.5, d[2] + 0.5, d[3] - 0.5, 0.6, 1),
        [],
        y - 0.5,
        y + 3.0,
        m["bezel"],
        back=True,
    )
    moving, box = drive_tray({**m, "tray": m["tray"], "well": m["well"]}, y + 3.0, d[2], y + 3.0)
    for ob in (*moving, *box):
        geo.move(ob, (x, 0, 0))
    still += box
    still += tag("lamp_cd", block("lens", x + 25.1, x + 29.9, y + 0.2, y + 3, z + 7.5, z + 9.5, m["lampoff"], 0.2))
    still += tag("button_cd", block("eject", x + 46.3, x + 61.7, y - 0.8, y + 4, z + 5.5, z + 10.7, m["bezel"], 0.5, 2))
    still.append(
        turned(
            "jack",
            [(3.0, y + 0.2), (3.0, y - 0.3), (1.8, y - 0.3), (1.8, y + 6)],
            m["black"],
            x - 60,
            z + 8.2,
            18,
            False,
            False,
        )
    )
    still.append(block("fill_jack", x - 63, x - 57, y + 6, y + 6.5, z + 5, z + 11, m["void"]))
    still.append(geo.cylinder("volume", 8, x - 47.6, x - 36.4, "x", m["black"], (y + 7.4, z + 8.2), 26, 0.3))
    return tag("tray_cd", front, *moving) + still


def tape(m, z):
    """Quarter-inch cartridge drive: wide mouth, eject button and lamp under it."""
    x, y = lay.BX, RY - 1.5
    mouth = rect(x - 53, x + 53, z + 15.8, z + 34.4, 0.8, 1)
    lamp, ej = rect(x - 40, x - 35, z + 7.0, z + 9.2), rect(x - 62, x - 46, z + 5.0, z + 11.2, 0.6, 1)
    out = bezel("tapeface", m, z, [mouth, lamp, ej])
    well = geo.box("fill_mouth", (109, 60, 21.4), (x, y + 32.6, z + 14.4), m["well"], 0)
    geo.cut(well, [geo.box("c", (106.4, 60, 19), (x, y + 30, z + 15.6), None, 0)], m["well"])
    out.append(well)
    out.append(
        block("fill_head", x + 18, x + 34, y + 44, y + 56, z + 16, z + 32, m["steel2"], 0.8, 1)
    )  # head and drive roller at the back
    out.append(geo.cylinder("fill_roller", 6, z + 17, z + 31, "z", m["rubber"], (x - 6, y + 52), 16, 0))
    out += tag("lamp_tape", block("lens", x - 39.9, x - 35.1, y + 0.2, y + 3, z + 7.1, z + 9.1, m["lampoff"], 0.2))
    out += tag("button_tape", block("eject", x - 61.7, x - 46.3, y - 0.8, y + 4, z + 5.3, z + 10.9, m["bezel"], 0.5, 2))
    return out


def floppy(m, z):
    """3.5 inch diskette drive in a half-height frame: slot with a sprung flap, eject button, lamp."""
    x, y = lay.BX, RY - 1.5
    slot = [
        (x - 47, z + 20.0),
        (x + 47, z + 20.0),
        (x + 47, z + 25.4),
        (x + 12, z + 25.4),
        (x + 12, z + 27.4),
        (x - 12, z + 27.4),
        (x - 12, z + 25.4),
        (x - 47, z + 25.4),
    ]
    lamp, ej = rect(x - 43, x - 38, z + 10.8, z + 13.0), rect(x + 32, x + 44, z + 9.4, z + 14.6, 0.5, 1)
    out = bezel("fdface", m, z, [slot, lamp, ej])
    box = geo.box("fill_slot", (97, 60, 12.0), (x, y + 33.0, z + 18.2), m["well"], 0)
    geo.cut(box, [geo.box("c", (94.6, 60, 9.8), (x, y + 30, z + 19.4), None, 0)], m["well"])
    out.append(box)
    for s in (-1, 1):
        out.append(block("fill_rail", x + s * 45.4, x + s * 47.2, y + 6, y + 55, z + 19.5, z + 20.4, m["wheel"]))
    ear = [
        (x - 46.6, z + 20.3),
        (x + 46.6, z + 20.3),
        (x + 46.6, z + 25.1),
        (x + 11.7, z + 25.1),
        (x + 11.7, z + 26.6),
        (x - 11.7, z + 26.6),
        (x - 11.7, z + 25.1),
        (x - 46.6, z + 25.1),
    ]
    out += tag("flap_fd0", geo.prism("fdflap", ear, "y", y + 2.2, y + 3.0, m["black"]))
    out += tag("lamp_fd0", block("lens", x - 42.9, x - 38.1, y + 0.2, y + 3, z + 10.9, z + 12.9, m["amberoff"], 0.2))
    out += tag("button_fd0", block("eject", x + 32.3, x + 43.7, y - 2.0, y + 5, z + 9.7, z + 14.3, m["bezel"], 0.5, 2))
    return out


def drives(m):
    """Exchangeable media 1 to 3, from the top."""
    a, b, c = lay.BAYS
    return cd_rom(m, a), tape(m, b), floppy(m, c)


def far(m):
    n = 8
    a, b = outline(1.0, lay.DOOR["y0"], n), outline(1.0, bow, n)
    ob = geo.loft("f", [a, b], m["cream"], False, False)
    bm = geo.bmesh.new()
    bm.from_mesh(ob.data)
    vs = [bm.verts.new(p) for p in b]
    for i in range(n):
        bm.faces.new((vs[i], vs[i + 1], vs[2 * n - i], vs[2 * n + 1 - i]))
    geo.bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    geo.bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    geo.shade(ob, math.radians(40))
    z0, z1 = lay.DOOR["strip"]
    zm, h = (z0 + z1) / 2, (z1 - z0) / 2
    rows = [
        [Vector((x, bow(min(x, X)) - q, zm + e * h)) for q, e in ((0, -1), (3.6, -0.6), (4.4, 0), (3.6, 0.6), (0, 1))]
        for x in (-X + 2 * X * i / n for i in range(n + 1))
    ]
    return [ob, case.look(case.grid("f", rows, m["cream"]), (0, -1, 0))]
