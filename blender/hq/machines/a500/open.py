"""The Amiga 500 comes apart: case, shields, keyboard, disk drive and the revision 5 main board (inside.py).

Order and names of the parts follow the parts diagram of the service manual (top case 312505, keyboard 312502,
drive 312594, top shield 312504, expansion shield 327038, board 312510, insulation sheet 312589, bottom shield 312590).
SCALED     shields, drive and keyboard from photographs of an opened machine through solved cameras.
ESTIMATED  marked ESTIMATE below; sources: sources.md, "Inside".
"""

import bits
import geo
import openable as op
import pipeline as pl
from commodore import swatch
from machines.a500 import inside as a500_inside, model as a500
from machines.bbc import slim as bbc_slim
from machines.a500 import layout as lay
from machines.a500.case import on
from machines.a500.units import back_screws, drive, FD, key_board, keyboard, plugs, slab, upright, WIRES

ZB = lay.ZB
AT = a500.AT_BOX
FIELDS = [(-166, 16, 68, 14, 12, 12), (-162, -7, -9, -70, 11, 11)]  # holes: x range, y range, columns, rows


def open_art(a):
    from machines.a500 import inart as a500_inart

    return a500_inart.artwork(a)


def materials(a):
    return a500.materials(a) | {
        "board": pl.material("board", "#ffffff", 0.42, tex=f"{a}/a500_board.png"),
        "solder": pl.material("solder", "#ffffff", 0.38, tex=f"{a}/a500_solder.png"),
        "bits": pl.material("bits", "#ffffff", 0.46, tex=f"{a}/a500_inside.png"),
        "tin": pl.material("tin", "#c3c4c1", 0.38, 0.8),
        "sheet": pl.material("sheet", "#5d6162", 0.6),
        "press": pl.material("press", "#8d9290", 0.45, 0.7),
        "frame": pl.material("frame", "#1d1d21", 0.5),
    }


# --- sheet metal ---------------------------------------------------------------


def slope(y):
    """Height of the top shield: level behind, falling to the front from its crease at y = -3."""
    return 35.9 if y > -3 else 35.9 - (-3 - y) * (35.9 - 14.6) / 102.5


def top_shield(m):
    """One sheet with a crease, two fields of ventilation holes, a slot for the keyboard lead and a bay for the drive."""
    out = [
        (-216, 159.4),
        (-216, 67.6),
        (-192, 67.6),
        (-192, 49),
        (-200.4, 49),
        (-200.4, -3),
        (6, -3),
        (147, -3),
        (147, 23),
        (63.4, 23),
        (63.4, 130.5),
        (147, 130.5),
        (147, 159.4),
    ]
    ob = slab("sheet", list(reversed(out)), 35.9, 0.7, m["tin"])
    cuts = [
        geo.box("c", (36, 18, 9), (-48, 113, 32), None, 0),
        *(geo.cylinder("c", 2.1, 30, 40, "z", None, (x, 156), 14) for x in (-195, -7.8)),
    ]
    front = geo.loft(
        "sheet",
        [
            [geo.Vector((x, y, slope(y) + t)) for y, t in ((-3, 0), (-105.5, 0), (-105.5, 0.7), (-3, 0.7))]
            for x in (-200.4, 5.6)
        ],
        m["tin"],
    )
    notch = [
        geo.box("c", (13, 13, 40), (-39, -100, 0), None, 0),
        geo.box("c", (15, 7, 40), (-82, -103.6, 0), None, 0),
        geo.box("c", (16, 15, 40), (-201, -66, 0), None, 0),
    ]
    for f, tool in (((*FIELDS[0],), cuts), ((*FIELDS[1],), notch)):
        x0, x1, y0, y1, nx, ny = f
        for r in range(ny):
            for c in range(nx - r % 2):
                x = x0 + (c + 0.5 * (r % 2)) * (x1 - x0) / (nx - 1)
                y = y0 + r * (y1 - y0) / (ny - 1)
                tool.append(geo.cylinder("c", 2.5, slope(y) - 6, slope(y) + 6, "z", None, (x, y), 12))
    geo.cut(ob, cuts, m["tin"])
    geo.cut(front, notch, m["tin"])
    p = [ob, front]
    for a, b, z in (
        ((-216, 150), (-216, 67.6), 22),
        ((-216, 67.6), (-193, 67.6), 24),
        ((147, 23), (147, -3), 26),
        ((8, -3), (147, -3), 26),
        ((63.4, 130.5), (147, 130.5), 31),
    ):
        p.append(upright("fold", a, b, z, 36, m["tin"], 0.5))
    p.append(geo.box("lip", (150, 0.6, 3.4), (-120.6, -105.6, 11.4), m["tin"], 0))
    p.append(geo.box("lip", (36, 0.6, 3.4), (-13.0, -105.6, 11.4), m["tin"], 0))
    for x, y, a, b in ((-39, -99, 11, 11), (-196, -66, 9, 11), (-209, -99.5, 11, 11)):  # feet screwed to the board
        p.append(foot(m, x, y, a, b, ZB + 0.1))
    p.append(upright("leg", (-44.6, -93.4), (-33.4, -93.4), ZB, slope(-93) + 0.4, m["tin"]))
    p.append(upright("leg", (-192, -72), (-192, -60), ZB, slope(-66) + 0.4, m["tin"]))
    p.append(upright("leg", (-203.6, -105), (-203.6, -94), ZB, slope(-99) + 0.4, m["tin"]))
    p.append(geo.box("leg", (4, 11, 0.7), (-202, -99.5, slope(-99)), m["tin"], 0))
    return p


def foot(m, x, y, a, b, z):
    o = geo.box("foot", (a, b, 0.7), (x, y, z), m["tin"], 0)
    return o


def fixings(k, spots, z):
    for x, y in spots:
        k.at(x, y, z).tube([(3.4, 0), (3.4, 0.5), (2.7, 0.9), (2.7, 1.9), (2.2, 2.5)], "solder", "z", 14)
        for w, d in ((3.2, 0.7), (0.7, 3.2)):
            k.box(w, d, 0.06, "black", z=2.5)


def bracket(m):
    """Shield over the expansion edge connector: a comb of eleven teeth, two feet."""
    top = [(-214, -66), (-203, -66), (-203, 57), (-214, 57)]
    ob = slab("comb", top, 21.6, 0.7, m["tin"])
    geo.cut(ob, [geo.box("c", (5, 1.6, 6), (-212.4, -57 + i * 11.4, 19), None, 0) for i in range(11)], m["tin"])
    p = [
        ob,
        upright("wall", (-203.6, -66), (-203.6, 57), 12.4, 22, m["tin"]),
        upright("lip", (-213.4, -66), (-213.4, 57), 19.2, 21.8, m["tin"]),
    ]
    for y in (-66, 56.6):
        p.append(foot(m, -196.5, y, 10, 10, ZB + 0.9))
        p.append(upright("leg", (-201.6, y - 5), (-201.6, y + 5), ZB + 0.9, 13.2, m["tin"]))
        p.append(geo.box("leg", (2.6, 10, 0.7), (-202.4, y, 12.4), m["tin"], 0))
    return p


def bottom_shield(m):
    out = [
        (-212, -104.5),
        (5, -104.5),
        (5, -7.4),
        (149, -7.4),
        (149, 146.0),
        (-215.4, 146.0),
        (-215.4, 67),
        (-203, 63),
        (-203, -73),
        (-212, -73),
    ]
    p = [slab("sheet", out, 5.3, 0.6, m["tin"])]
    p.append(
        geo.prism("bend", [(145.9, 5.3), (146.3, 5.3), (148.0, 7.5), (148.0, 8.1)], "x", -215.4, 149, m["tin"])
    )  # clears the fillet of the case
    wall = upright("wall", (149, 148.4), (-215.4, 148.4), 7.5, 35.3, m["tin"], 0.6)
    holes = [
        geo.box("c", (a500_inside.SPAN[n][1] + 11, 6, 23), (x, 149, 5.6), None, 0) for _, x, n, _ in a500_inside.CONN
    ]
    holes += [geo.box("c", (17.4, 6, 23), (x, 149, 5.7), None, 0) for x in (59.2, -206)]
    holes += [geo.box("c", (16, 6, 23), (x, 149, 5.7), None, 0) for x in (68.5, 50.0)]
    holes += [geo.box("c", (20.6, 6, 26.5), (-138.8, 149, 5.8), None, 0)]
    for h in holes:
        geo.cut(wall, [h], m["tin"])
    ledge = slab("ledge", [(-215.4, 147.8), (149, 147.8), (149, 159.6), (-215.4, 159.6)], 35.26, 0.6, m["tin"])
    geo.cut(ledge, [geo.cylinder("c", 2.1, 30, 40, "z", None, (x, 156), 14) for x in (-195, -7.8)], m["tin"])
    p += [wall, ledge]
    p.append(upright("wall", (-215.4, 148.4), (-215.4, 74), 5.3, (35, 21), m["tin"]))
    p.append(upright("wall", (149, -7.4), (149, 128), 5.3, 17.2, m["tin"]))
    p.append(upright("wall", (149, 131), (149, 148.4), 5.3, 35, m["tin"]))
    p.append(upright("wall", (8, -7.4), (149, -7.4), 5.3, 22, m["tin"]))
    p.append(upright("lip", (-150, -104.5), (5, -104.5), 5.3, 7.5, m["tin"]))
    for x, y in (
        (-196, 56.6),
        (-196, -66),
        (-209, -99.5),
        (-39, -99),
        (119, 124),
        (120, 29.5),
    ):  # pads the board rests on
        p.append(geo.box("pad", (9, 9, 1.8), (x, y, 5.9), m["tin"], 0))
    return p


def insulation(m):
    """Plain sheet between board and shield. ESTIMATE: colour and exact outline, only the parts diagram shows it."""
    out = [(-190, -103), (3, -103), (3, -5), (146, -5), (146, 132), (-190, 132)]
    ob = slab("insul", out, 6.7, 0.4, m["sheet"])
    geo.cut(
        ob,
        [geo.box("c", (13, 13, 4), (x, y, 5), None, 0) for x, y in ((-39, -99), (119, 124), (120, 29.5))],
        m["sheet"],
    )
    return [ob]


# --- case ---------------------------------------------------------------------

FRONT = ((209.8, 10.3), (-7.2, 10.7), (-212, 10.3))
BACK = (182, -7.8, -195)


def base_inside(m):
    """Bosses, clip posts, the frame round the memory bay, drive posts, rear corner block."""
    c, p = m["case"], []
    for x, d in FRONT:
        o = geo.cylinder("boss", 6.8, 3.6, 8.6, "z", c, (x, d - 165), 20, 0.4)
        geo.cut(o, [geo.cylinder("h", 1.9, 0, 12, "z", None, (x, d - 165), 12)], m["void"])
        p.append(o)
    for x in (122.2, 50, -52, -124):
        p.append(geo.box("clip", (10, 2.2, 4.8), (x, 13.5 - 165, 3.8), c, 0.3, 1))
        p.append(geo.box("clip", (10, 9, 1.5), (x, 17.5 - 165, 7.0), c, 0.3, 1))
    for x in (-207.3, -150.2, -113, -76.9, -37.3, 31.8, 71.3, 106.3, 143.8, 202.2):
        p.append(geo.prism("rib", [(-161.5, 4), (-150, 4), (-161.5, 8.6)], "x", x - 0.8, x + 0.8, c))
    for s in (-1, 1):  # gussets inside both flanks
        for y, z in ((-120, 9), (-85, 17), (-45, 27), (75, 24)):
            if s > 0 or y < -100:
                p.append(
                    geo.prism(
                        "rib",
                        [(s * 219, 4), (s * 206, 4), (s * (221 + 0.33 * z), z)]
                        if s < 0
                        else [(206, 4), (219, 4), (221 + 0.33 * z, z)],
                        "y",
                        y - 0.8,
                        y + 0.8,
                        c,
                    )
                )
    a, b, e, f = 4.4, 189.4, -116.6, -13.2  # memory bay frame
    for s, at in (
        ((b - a - 3, 2.6, 9.8), ((a + b + 3) / 2, f, 4)),
        ((b - a, 2.6, 8), ((a + b) / 2, e, 4)),
        ((2.6, f - e, 8), (b, (e + f) / 2, 4)),
    ):
        p.append(geo.box("rail", s, at, c, 0.4, 1))
    for x, y in ((-198.5, -100), (-196, -66), (-196, 56.6)):  # short bosses under the board's left edge
        if x < -197:
            p.append(geo.cylinder("boss", 3.4, 4, 5.1, "z", c, (x, y), 14))
    o = geo.cylinder("post", 5.2, 3.6, 19.2, "z", c, (186.0, 123.4), 18, 0.4)
    geo.cut(o, [geo.cylinder("h", 1.6, 10, 30, "z", None, (186.0, 123.4), 12)], m["void"])
    p.append(o)
    o = geo.box("fork", (17, 2.6, 25), (199, 21.6, 4), c, 0.4, 1)  # notched plate under the front of the drive
    geo.cut(o, [geo.box("c", (7, 8, 14), (199, 21.6, 19), None, 0)], c)
    p += [o, geo.box("rib", (2, 9, 12), (199, 16.4, 4), c, 0.3, 1)]
    p.append(geo.box("block", (70, 13.5, 8.4), (188, 144.4, 26.4), c, 0.8, 2))  # closes the corner beside the board
    return p


def lid_inside(m):
    """ESTIMATE: no photograph of the underside; posts stand where the six screws of the case need them."""
    c, p = m["case"], []
    for x, d in FRONT:
        o = geo.cylinder("post", 4.2, 9.2, 15.6, "z", c, (x, d - 165), 16)
        geo.cut(o, [geo.cylinder("h", 1.4, 5, 14, "z", None, (x, d - 165), 10)], m["void"])
        p.append(o)
    for x in BACK:
        p.append(geo.cylinder("post", 4.0, 36.9, 38.6, "z", c, (x, 156), 14))
    return p


def screw_set(uv, rects, spots, mat, length=11.0, big=False):
    """Threads for the heads of the closed model: spots = (x, y, z of the head's upper face)."""
    k = bits.Kit(uv, rects)
    for x, y, z in spots:
        k.at(x, y, z)
        r = 1.5 if not big else 1.7
        prof = [(r * 0.75, 0)]
        for i in range(int(length / 1.3)):
            prof += [(r * 0.72, i * 1.3 + 0.3), (r, i * 1.3 + 0.75)]
        k.tube([*prof, (r * 0.7, length - 0.6), (0.2, length + 0.6)], "solder", "z", 8)
    return k.make("bits_thread", mat)


# --- keyboard --------------------------------------------------------------------

KS = (12.4, 173.0)  # frame along the slope


def named(obs, *names):
    return [o for o in obs if o.name.split(".")[0] in names]


def light_rim(obs, seam, mat):
    """The parting gap is painted dark in the closed model; on the opened bottom half that edge is plain plastic."""
    for o in obs:
        uv = o.data.uv_layers.get("art")
        if o.name.split(".")[0] != "b" or not uv:
            continue
        o.data.materials.append(mat)
        for f in o.data.polygons:
            q = uv.data[f.loop_start].uv
            if abs(q[0] - seam[0]) + abs(q[1] - seam[1]) < 1e-4 and o.data.materials[f.material_index].name.startswith(
                "flat"
            ):
                f.material_index = len(o.data.materials) - 1


def middle(o):
    v = [c.co for c in o.data.vertices]
    return [(min(p[i] for p in v) + max(p[i] for p in v)) / 2 for i in range(3)]


def sort_base(obs):
    """The closed model's low half, split into (case, front, rear, drive screws, eject button, connectors)."""
    sets = {n: [] for n in ("case", "front", "rear", "drive", "eject", "conn")}
    for o in obs:
        n, (_, y, z) = o.name.split(".")[0], middle(o)
        if n in ("screw", "cross") and z < 40:
            sets["rear" if z > 20 else "front" if y < -140 else "drive"].append(o)
        elif n == "eject":
            sets["eject"].append(o)
        elif y > 143 and n not in ("b", "rim", "foot") and not n.startswith(("d_", "p_")):
            sets["conn"].append(o)
        else:
            sets["case"].append(o)
    return sets


def open_kit(a, arts):
    c = op.closed(a500.build(a, arts), "system", "keys")
    for obs in c.values():
        for o in obs:
            geo.move(o, (0, -AT[1], 0))
    m, uv, rects = materials(a), arts["in_uv"], arts["in"]
    m["plate"], m["flat"] = (next(x for o in c["system"] for x in o.data.materials if x.name.startswith("flat")),) * 2
    lamps = named(c["system"], *a500.LAMPS)  # they stay with the top case, whose slots they fill
    c["system"] = [o for o in c["system"] if o not in lamps]
    c["panel_lid"] += lamps
    s = sort_base(c["system"])
    light_rim(
        s["case"],
        arts["swatch"]["seam"],
        next(x for o in s["case"] for x in o.data.materials if x.name.startswith("case")),
    )
    b = m["bits"]
    chips, sock = a500_inside.chips(uv, rects, b)
    chips["ic_agnus"] = a500_inside.agnus(uv, rects, sock, b)
    a500_inside.small(sock)
    backs = bits.Kit(uv, rects)
    a500_inside.connector_backs(backs)
    fix = bits.Kit(uv, rects)
    fixings(fix, ((-39, -99), (-209, -99.5)), ZB + 0.8)
    fix2 = bits.Kit(uv, rects)
    fixings(fix2, ((-196.5, -66), (-196.5, 56.6)), ZB + 1.6)
    kb = bits.Kit(uv, rects)
    back_screws(kb)
    plug = plugs(uv, rects, b)
    parts = {
        "base": [*s["case"], *base_inside(m)],
        "screws_front": [*s["front"], screw_set(uv, rects, [(x, d - 165, 4.2) for x, d in FRONT], b, 9)],
        "screws_rear": [*s["rear"], screw_set(uv, rects, [(x, 160.6, 32) for x in BACK], b, 6)],
        "screws_drive": [*s["drive"], screw_set(uv, rects, [(120.3, 125, 2.6), (120.7, 28.4, 2.6)], b, 18, True)],
        "panel_lid": [*c["panel_lid"], *lid_inside(m)],
        "panel_trapdoor": c["panel_trapdoor"], "panel_expansion": c["panel_expansion"],
        "keyboard": [*keyboard(m, named(c["keys"], "keyplate")), kb.make("bits_kbscrews", b), *named(c["keys"], "caps", "caps_front")],
        "keyboard_controller": [key_board(uv, rects, b)],
        "shield_top": [*top_shield(m), fix.make("bits_fix", b)],
        "shield_expansion": [*bracket(m), fix2.make("bits_fix", b)],
        "floppy_drive": [*drive(m, uv, rects), *s["eject"]],
        "mainboard": [a500_inside.board(m), sock.make("bits_small", b), *chips.pop("ic_logic")],
        "connectors": [*s["conn"], backs.make("bits_backs", b)],
        "insulation": insulation(m), "shield_bottom": bottom_shield(m), **chips, **plug,
    }  # fmt: skip
    for obs in parts.values():
        for o in obs:  # a part's node takes its id: no object may hold that name already
            if not o.name.startswith(("bits", "caps")):
                o.name = "x_" + o.name
        swatch(obs, arts["swatch"], m["flat"])
    made = [part(i, obs) for i, obs in parts.items()]
    bbc_slim.sheet(made, "a500_decals", a)
    return {
        "parts": made,
        "steps": lay.STEPS,
        "replaces": ["system", "keys"],
        "cables": cables(),
        "at": AT,
        "motions": [op.move(1, (0, 0, RISE), (0, 0.3)), op.move(2, (0, 0, -RISE), (0.7, 1)), op.move(4, (0, 170, 0), (0, 0.9))],  # back, so that the keyboard has room on the table
    }


RISE = 80.0

NAMES = {
    "base": ("Bottom case", "Moulded plastic; the opening at the front right is the memory bay."),
    "screws_front": ("Front case screws", "They hold the two halves of the case together at the front."), "screws_rear": ("Rear case screws", "They hold the two halves of the case together at the back."), "screws_drive": ("Disk drive screws", "Two long screws hold the drive from below, through the main board."),
    "panel_lid": ("Top case", "The upper half of the case, with the opening for the keyboard and the cooling slots."), "panel_trapdoor": ("Memory bay door", "A 512 KB memory card plugs in behind this door without opening the case."),
    "panel_expansion": ("Expansion port cover", "Hard disks and accelerators connect here, straight to the processor bus."),
    "keyboard": ("Keyboard", "The whole computer is built under its keyboard."), 
    "keyboard_controller": ("Keyboard controller board", "A small computer of its own: its chip reads the keys and sends them to the Amiga over a serial line."),
    "shield_top": ("Top shield", "Tinned steel keeps radio interference inside."), "shield_expansion": ("Expansion port shield", "Metal round the expansion port on the left side. It keeps radio noise in."),
    "floppy_drive": ("3.5 inch disk drive", "Stores 880 KB on one disk; the Amiga has no other built-in storage."),
    "mainboard": ("Main board", "Revision 5; B52/ROCK LOBSTER, etched into its corner, is the name the designers gave it."),
    "connectors": ("Rear connectors", "Mouse and joystick, sound, disk drive, serial, parallel, power and video."),
    "insulation": ("Insulation sheet", "Keeps the solder joints of the board off the metal shield."), "shield_bottom": ("Bottom shield", "Sheet metal under the board. With the top shield it keeps radio noise in."),
    "ic_cpu": ("68000 processor", "Runs at 7.16 MHz in this American model."), "ic_agnus": ("Fat Agnus", "Shares out the memory and holds the blitter, which moves picture blocks without the processor."),
    "ic_denise": ("Denise", "Makes the picture, sprites and up to 4096 colours."), "ic_paula": ("Paula", "Plays four channels of sampled sound and reads the disk."),
    "ic_gary": ("Gary", "Glue logic: decides which chip answers each address."), "ic_cia": ("Two 8520 interface chips", "Timers and the ports for keyboard, printer and drive control."),
    "ic_rom": ("Kickstart ROM", "Holds the core of the operating system, 256 KB."), "ram": ("Memory chips", "Sixteen chips make the 512 KB of memory."),
    "cable_drive": ("Disk drive plugs", "One plug carries the data of the disk drive, the other its power."), "cable_keyboard": ("Keyboard lead plug", "Joins the keyboard, which has a processor of its own, to the main board."),
}  # fmt: skip
AO = {
    "base": (1024, 1024),
    "panel_lid": (1024, 1024),
    "keyboard": (1024, 1024),
    "shield_top": (512, 512),
    "shield_bottom": (512, 512),
    "floppy_drive": (512, 512),
    "mainboard": (1024, 1024),
}
MATES = {
    "mainboard": ("ic_cpu", "ic_agnus", "ic_denise", "ic_paula", "ic_gary", "ic_cia", "ic_rom", "ram", "connectors")
}
PARENT = {
    "keyboard_controller": "keyboard",
    "cable_keyboard": "keyboard",
    "cable_drive": "floppy_drive",
    **dict.fromkeys(
        (
            "connectors",
            "insulation",
            "shield_bottom",
            "ic_cpu",
            "ic_agnus",
            "ic_denise",
            "ic_paula",
            "ic_gary",
            "ic_cia",
            "ic_rom",
            "ram",
        ),
        "mainboard",
    ),
}
TILT, TIP = ((0, 160, 35.3), (1, 0, 0)), ((0, 160, 35.4), (1, 0, 0))
MOVES = {
    # heads come down out of the lifted machine, travel to the front under it and lie down in one row when it is lowered
    "screws_front": [op.move(1, (0, 0, -60), (0.3, 0.65)), op.move(1, (0, -45, 0), (0.65, 1)), op.move(1, (0, 0, -20), (0.65, 1)), op.move(2, (0, 0, RISE), (0.7, 1))],
    "screws_rear": [op.move(1, (0, 0, -80), (0.3, 0.6)), op.move(1, (0, -375, 0), (0.6, 1)), op.move(1, (0, 0, -29), (0.6, 1)), op.move(2, (0, 0, RISE), (0.7, 1))],
    "screws_drive": [op.move(1, (0, 0, -78), (0.3, 0.6)), op.move(1, (-265, -324, 0), (0.6, 1)), op.move(2, (0, 0, RISE), (0.7, 1))],
    "panel_trapdoor": [op.move(2, (0, 0, -40), (0, 0.3)), op.move(2, (-500, 0, -40), (0.25, 0.75)), op.move(2, (0, 0, RISE), (0.7, 1))],
    "panel_expansion": [op.move(2, (-48, 0, 0), (0, 0.4))],
    "panel_lid": [op.move(3, (0, 0, 230), (0, 0.6)), op.move(3, (0, 250, 0), (0.45, 1))],
    "keyboard": [op.move(4, (0, 0, 130), (0.3, 0.6)), op.move(4, (0, -335, 0), (0.55, 0.9)), op.move(4, (0, 0, -132), (0.75, 1)), op.hinge(4, (0, -146, 6), (1, 0, 0), -15.2, (0.75, 1))],
    "cable_keyboard": [op.move(4, (0, 0, 32), (0, 0.3)), op.move(4, (60, -34, 24), (0.6, 0.9))],
    "shield_top": [op.move(5, (0, 0, 110), (0, 0.5)), op.move(5, (-420, 0, 0), (0.45, 1))],
    "shield_expansion": [op.move(5, (0, 0, 50), (0.35, 0.6)), op.move(5, (-90, 0, -30), (0.6, 1))],
    "cable_drive": [op.move(6, (0, 0, 28), (0, 0.3)), op.move(6, (22, -20, -14), (0.4, 0.8))],
    "floppy_drive": [op.move(6, (0, 0, 110), (0.3, 0.65)), op.move(6, (265, 0, 0), (0.55, 0.9)), op.move(6, (0, 0, -90), (0.8, 1))],
    # its connectors stand in the rear wall: front edge up, forward, then out
    "mainboard": [op.hinge(7, *TILT, -9, (0, 0.3)), op.move(7, (0, -16, 0), (0.25, 0.5)), op.hinge(7, *TILT, 9, (0.65, 1)), op.move(7, (0, 16, 150), (0.5, 1))],
    "shield_bottom": [op.hinge(8, *TIP, 9, (0, 0.3)), op.move(8, (0, 16, 0), (0.25, 0.5)), op.hinge(8, *TIP, -9, (0.65, 1)), op.move(8, (0, -16, -92), (0.5, 1))],
    "insulation": [op.move(8, (0, 0, -40), (0.6, 1))],
    **{i: [op.move(9, (0, 0, 46), (j * 0.08, 0.5 + j * 0.08))] for j, i in enumerate(("ic_denise", "ic_cpu", "ic_rom", "ic_agnus", "ic_paula", "ic_cia", "ic_gary"))},
}  # fmt: skip


def part(i, obs):
    name, note = NAMES[i]
    return op.Part(
        i,
        name,
        obs,
        MOVES.get(i, []),
        PARENT.get(i),
        AO.get(i),
        MATES.get(i, ()),
        ("key",) if i == "keyboard" else (),
        note,
    )


def cables():
    """Loose leads: 34-way ribbon and power of the drive, the keyboard lead."""
    fx, fy, n, _ = lay.HEADERS["FLOPPY"]
    px, py, _, _ = lay.HEADERS["POWER"]
    qx, qy, kn, _ = lay.HEADERS["KB"]
    x0, z0 = FD[0], FD[4]
    q = on(174, 172.8, -10.6)
    return [
        {"wires": ["#8f959d"] * 33 + ["#9c4a48"], "r": 0.62, "a": op.end("cable_drive", (fx + (n - 1) * 1.27, fy - 1.0, ZB + 9.9), (0.55, 0.25, 0.42), (1.27, 0, 0)),
         "b": op.end("floppy_drive", (x0 - 8.2, 53, z0 + 9.0), (-0.95, 0.1, 0.1), (0, 1.27, 0))},
        {"wires": ["#c0302a", "#1c1c1e", "#1c1c1e", "#7a4a2a"], "r": 0.75, "a": op.end("cable_drive", (px + 3.81, py, ZB + 13), (0.75, -0.55, 0.35), (2.54, 0, 0)),
         "b": op.end("floppy_drive", (x0 - 6.6, 87.6, z0 + 8), (-1, 0, 0.05), (0, -2.54, 0))},
        {"wires": WIRES, "r": 0.62, "a": op.end("cable_keyboard", (qx + (kn - 1) * 1.27 + 6.4, qy - 5.4, ZB + 32), (0.35, -0.94, 0.0), (2.54, 0, 0)),
         "b": op.end("keyboard_controller", q, (-1, 0.3, 0.02), (2.2, 0, 0))},
    ]  # fmt: skip


__all__ = ["open_art", "open_kit"]
