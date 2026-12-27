"""HP ProLiant DL380 Gen9 taken apart, in the order of HP's maintenance and service guide. The closed model gives every outside part;
this file adds the inside: two Xeon E5 processors, two DDR4 modules, a Smart Array P440ar, six 146 GB disks, one 500 W supply.
Sources, sizes and estimates: dl380g9.sources.md, "Inside". Everything is drawn in the server's own frame and then moved to its desk.
"""

import openable as op
import pipeline as pl

from machines import dl380g9_board as board
from machines import dl380g9_inart as inart
from machines import dl380g9_units as unit
from machines import place
from machines.dc5800_units import bx, dye, pic, slab
from machines.dl380g9_case import L0, L1, LX, TOP
from machines.dl380g9_kit import F, SEAM

STEPS = ["Lift the latch and take off the top cover", "Swing up the two blue levers and lift out the fan cage", "Lift off the clear air baffle", "Release the six hard disks and pull them out", "Slide out the power supply and the filler beside it",
         "Turn the blue locks and lift out the PCIe riser cage", "Unplug the cables and take out the storage battery", "Slide out the media bay and lift out the disk backplane", "Take the controller, coolers, processors and memory off the board", "Loosen the blue thumbscrew and lift out the system board"]  # fmt: skip


def open_art(a):
    return {"inside": inart.artwork(a)}


def materials(m, a):
    m["inside"] = pl.material("dlinside", "#ffffff", 0.5, tex=f"{a}/dl_inside.png")
    m["inmetal"] = pl.material("dlinmetal", "#ffffff", 0.36, 0.55, tex=f"{a}/dl_inside.png")
    m["shade"] = pl.material("dlshade", "#1c1d1f", 0.55)
    m["clear"] = pl.material("dlclear", "#c9d2d6", 0.08)
    m["clear"].node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.24
    return m


def zinc_plate(objs, m, arts):
    """Faces of the inner atlas in its sheet colour take the same steel as the closed model's own sheets."""
    u, v = arts["inside"]["patch"]["sheet"]
    for o in objs:
        me = o.data
        if not o.name.startswith("bits_") or me.materials[0] != m["inside"]:
            continue
        uv = me.uv_layers["art"].data
        faces = [
            p for p in me.polygons if all(abs(uv[i].uv[0] - u) + abs(uv[i].uv[1] - v) < 1e-5 for i in p.loop_indices)
        ]
        if faces:
            me.materials.append(m["galv"])
            for p in faces:
                p.material_index = 1
    return objs


# --- what stays in the case -----------------------------------------------------------------------------


def case(m, arts):
    """Box over the supplies, walls of their bays, guides of the disk cage, marks on the floor."""
    g, k = m["galv"], board.Kit(arts)
    out = [slab("shelf", -215.4, -71, 140, 280, 42.2, 43.6, g), slab("shelff", -215.4, -71, 139, 140, 34, 43.6, g)]
    out += [slab("bayw", -72, -71, 152, 250, 1, 42.4, g), slab("bayw", -142.2, -141.2, 152, 250, 1, 42.4, g)]
    out.append(slab("shelfs", -72, -71, 139, 323, 42.4, 43.6, g))
    for x, y in ((-186, 262), (-186, 210), (-150, 200), (-150, 256), (-128, 300), (-186, 306)):  # domes with a rivet
        k.at(x, y, 43.6).tube([(7, 0), (6, 1.4), (3, 2.2), (2.8, 1.8, "steeld"), (0.4, 1.8)], "sheet", "z", 16)
    for y in (164, 236, 300):
        k.at(-134, y, 43.6).box(13, 13, 1.6, "sheet", taper=1.2)
        k.tube([(2.4, 1.6), (2.4, 1.64)], "dark", "z", 10)
    for x in (-184, -116):
        bx(k, x - 13, x + 13, 156, 160, 43.5, 43.64, "dark")
    for x, y in ((-178, 184), (-104, 290)):
        k.at(x, y, 43.6).tube([(3.4, 0), (3.4, 0.08)], "orange", "z", 14)
    # disk cage behind the front plate: sides, floor and roof with guide ribs
    for x in (59.0, 192.6):
        out.append(slab("cages", x - 0.5, x + 0.5, -240, -211, 5.0, 83, g))
    for z0, z1, r0, r1 in ((5.0, 5.6, 5.6, 9.5), (81.0, 81.8, 76.8, 81.0)):
        bx(k, 60.4, 191.4, F + 13, -225.4, z0, z1, "black")
        for i in range(9):
            x = 61.6 + 16.42 * i
            bx(k, x - 0.5, x + 0.5, F + 17, -225.4, r0, r1, "black")
    for x0, x1, y, z0, z1 in (
        (-70, -52, 325.6, 20.8, 82),
        (-114.4, -73.6, 310.4, 44.8, 83.2),
        (-215, -206.6, 315.4, 44, 84.6),
    ):
        bx(k, x0, x1, y, y + 0.8, z0, z1, "sheet")  # inner side of the rear's backing plates
    # behind the control panel: its small board and the lead to the system board, plain
    bx(k, 198, 214, F + 12, F + 40, 30, 70, "pcbg")
    bx(k, 200, 212, F + 40, F + 52, 44, 56, "sblack")
    for x, y in ((-160, -196), (-120, -186), (-30, -204), (120, -190), (182, -186)):
        k.at(x, y, 1).tube([(3.2, 0), (2.6, 1.0), (0.6, 1.2)], "steel", "z", 12)
    return [*out, k.make("bits_case", m["inside"])]


def cover_label(m, arts):
    k = board.Kit(arts)
    pic(k, "service", (0, 40, TOP - 1.07), (-1, 0, 0), (0, 1, 0), 392, 176)
    bx(
        k, LX - 14, LX + 14, F + L0 - 1.4, F + L1 + 1.4, TOP - 14.8, TOP - 1.02, "sheet"
    )  # hollow of the latch from below
    return [k.make("bits_label", m["inside"])]


# --- the closed model's parts ----------------------------------------------------------------------------


BOARD = ("ushell", "ufloor", "tongue", "pin", "rjshell", "jhole", "d_wires", "jlamp", "dshell", "dface")
BLANK = ("bface", "bstep", "bbar", "bhood", "bwall", "bwell", "bnose", "bvent", "bvb", "blip")
CASE = ("floor", "lipt", "lipb", "side", "sidem", "ledge", "stud", "d_rivet", "d_dimple", "ringed", "rib", "d_press", "seam", "rating", "ftop", "fside", "notch", "divider", "jamb", "sill", "sffwall", "sffside", "d_serial",
        "koplate", "korim", "kolip", "konick", "d_PS1", "d_PS2", "sffedge", "edgeb", "shelf", "gapb", "bayl", "iopanel", "film", "flex", "flexp", "lobeb", "lobe", "hanger", "hangerf", "hanger2", "ioback", "blank2", "stripb", "d_spring",
        "blank6", "bfold", *BLANK)  # fmt: skip


def base(o):
    return o.name.split(".")[0]


def mid(o):
    v = [p.co for p in o.data.vertices]
    return [(min(p[i] for p in v) + max(p[i] for p in v)) / 2 for i in range(3)]


def sort(objs):
    """Objects of the closed server by the part they leave with; None is left out."""
    out = {
        n: [] for n in ("chassis", "board", "media", "dvd", "riser", "psu", "blank", *(f"drive{i}" for i in range(6)))
    }
    for o in objs:
        n, (x, y, z) = base(o), mid(o)
        key = "chassis"
        if n == "psbody":
            continue
        if n in CASE:
            pass
        elif y > 300:
            if z < 46 and x < -141.8 and n not in CASE:
                key = "psu"
            elif z < 46 and x < -72:
                key = "blank"
            elif z < 20 and n in BOARD:
                key = "board"
            elif x > 50 and z > 17 and n in ("slotc", "lozenge", "groove", "sfold", "bar", "barf", "barb", "clip", "comb", "cagel", "bracket", "hookrim", "pin", "slab", "hexb", "emboss", "screw", "d_cross", "cager") or n.startswith("d_slot"):  # fmt: skip
                key = "riser"
        elif y < -300:
            if x < -77.4 and n in ("dvd", "eject", "lamp", "pinhole", "d_optical", "d_mdisc") and 60 < z < 80:
                key = "dvd"
            elif x < -77.4 and abs(x) < 216 and not n.startswith("ear"):
                key = "media"
            elif 60 < x < 160 and n in ("cframe", "cshade", "d_weave", "clever", "glint", "ctop", "clabel", "d_ring", "dsign", "dring", "cring", "cfoot", "cbutton", "cgap"):  # fmt: skip
                key = f"drive{round((x - 69.8) / 16.42)}"
        out[key].append(o)
    return out


# --- the whole ------------------------------------------------------------------------------------------


def open_kit(a, arts):
    from machines import dl380g9 as server

    at = server.AT_UNIT
    old = op.closed(server.build(a, arts), "system")
    m = materials({q.name.split(".")[0]: q for q in pl.bpy.data.materials}, a)
    arts = arts | {"xt": arts["inside"]}
    for objs in old.values():
        place(objs, tuple(-v for v in at))
        for o in objs:
            o.data.transform(o.matrix_basis)
            o.matrix_basis.identity()
    was = sort(old["system"])
    parts = []

    def go(step, p0, p1, *v):
        return op.move(step, v, span=(p0, p1))

    def swing(step, p0, p1, p, axis, deg):
        return op.hinge(step, tuple(p[i] + at[i] for i in range(3)), axis, deg, span=(p0, p1))

    def add(pid, name, new, motions, note="", have=(), **kw):
        new = zinc_plate(new, m, arts)
        if pid in ("psu", "riser"):  # their sheet metal shows in the rear wall: one steel through the whole part
            for o in new:
                for i, q in enumerate(o.data.materials):
                    if q == m["galv"]:
                        o.data.materials[i] = m["galvrear"]
        parts.append(op.Part(pid, name, place([*have, *new], at), motions, note=note, **kw))

    add("chassis", "Chassis", case(m, arts), [], "Two rack units high: 87 mm.", was["chassis"], ao=(1024, 1024))
    add(
        "panel_cover",
        "Top cover",
        cover_label(m, arts),
        [
            go(1, 0, 0.15, 0, 14, 0),
            go(1, 0.15, 0.4, 0, 0, 330),
            swing(1, 0.32, 0.6, (0, 0, TOP), (0, 1, 0), 180),
            swing(1, 0.56, 0.84, (0, SEAM, TOP), (1, 0, 0), 80),
            go(1, 0.72, 1, 0, 445, -463),  # the two turns together also carry it 155 mm back and 143 mm up
        ],
        "The latch pushes it back by about 14 mm. The service label is on its inner side.",
        old["panel_cover"],
        ao=(1024, 1024),
    )
    cage = [go(2, 0, 0.3, 0, 0, 125), go(2, 0.28, 0.65, -480, 386, 0), go(2, 0.62, 0.8, 0, 0, -142)]
    add(
        "fan_cage",
        "Fan cage",
        unit.fan_cage(m, arts),
        cage,
        "Holds six fans side by side across the server.",
        ao=(512, 512),
    )
    # no shade map: the packer lays faces of the six fans over each other, whatever their order
    add("fans", "Hot-plug fans", unit.fans(m, arts), [*cage, go(2, 0.8, 1, 0, 0, 90)], "Any one of the six can be changed while the server runs.")  # fmt: skip
    add("baffle", "Air baffle", unit.baffle(m, arts), [go(3, 0, 0.35, 0, 0, 100), go(3, 0.33, 0.75, -480, 100, 0), go(3, 0.75, 1, 0, 0, -143)], "Clear plastic that leads the air through the coolers. The letters name the memory slots.")  # fmt: skip
    for key in (
        "media",
        "dvd",
        *(f"drive{i}" for i in range(6)),
    ):  # plain dark hollows join the inner atlas: fewer draws
        for o in was[key]:
            if o.data.materials[0].name.split(".")[0] == "dark":
                dye(o, arts, m, "dark")
    for i in range(6):
        add(
            f"drive_{i + 1}",
            f"Hard disk {i + 1}",
            unit.disk(m, arts, i),
            [
                go(4, 0.25 - 0.05 * i, 0.5 - 0.05 * i, 0, -172, 0),
                go(4, 0.5, 0.8, 13.6 * i - 743, 0, 0),
                go(4, 0.8, 1, 0, 180, -5),
            ],
            "146 GB SAS disk, 15,000 turns a minute.",
            was[f"drive{i}"],
            ao=(256, 256),
        )
    add("psu", "Power supply", unit.supply(m, arts), [go(5, 0, 0.35, 0, 210, 0), go(5, 0.35, 0.65, -653, 0, 0), go(5, 0.62, 0.8, 0, -210, 0)], "500 watts. A second one can take over if this one fails.", was["psu"], ao=(512, 512))  # fmt: skip
    add("psu_blank", "Power supply filler", [], [go(5, 0.45, 0.55, 0, 40, 0), go(5, 0.55, 0.9, -860, 0, 0), go(5, 0.86, 1, 0, -100, -2)], "Keeps the air from escaping through the empty bay.", was["blank"])  # fmt: skip
    add("riser", "PCIe riser cage", unit.riser(m, arts), [go(6, 0, 0.4, 0, 0, 130), go(6, 0.4, 0.75, 219, -40, 0), go(6, 0.75, 1, 0, 0, -136)], "Lays three expansion cards flat over the system board. All three slots are empty here.", was["riser"], ao=(512, 512))  # fmt: skip
    add("cable_backplane", "Disk cables", unit.cable_backplane(m, arts), [go(7, 0.36, 0.52, 0, 0, 160), go(7, 0.52, 0.7, 261, -60, 0), go(7, 0.7, 0.82, 0, 0, -163)], "Two SAS cables to the controller and one power lead.")  # fmt: skip
    add("cable_media", "Front panel cables", unit.cable_media(m, arts), [go(7, 0, 0.16, 0, 0, 115), go(7, 0.16, 0.38, -900, -75, 0), go(7, 0.38, 0.5, 0, 0, -121)], "For the DVD drive, the display and the USB sockets.")  # fmt: skip
    add("battery_storage", "Smart Storage Battery", unit.storage_battery(m, arts), [go(7, 0.62, 0.76, 0, 0, 110), go(7, 0.76, 0.9, 40, -285, 0), go(7, 0.9, 1, 0, 0, -111)], "Feeds the disk controller long enough to save its memory when the power fails.")  # fmt: skip
    slide = [go(8, 0, 0.3, 0, -176, 0), go(8, 0.3, 0.55, -205, 0, 0), go(8, 0.52, 0.75, 0, 200, -2)]
    add("media_bay", "Universal media bay", unit.media_box(m, arts), slide, "DVD drive, two USB sockets and a display socket.", was["media"], ao=(512, 512))  # fmt: skip
    add("drive_optical", "DVD drive", unit.optical(m, arts), [*slide, go(8, 0.75, 1, 0, -145, 0)], "A slim drive, as in a laptop computer.", was["dvd"], ao=(256, 256))  # fmt: skip
    add("backplane", "Disk backplane", unit.backplane(m, arts), [go(8, 0, 0.15, 0, 6, 0), go(8, 0.1, 0.4, 0, 0, 118), go(8, 0.4, 0.75, 230, -116, 0), go(8, 0.75, 1, 0, 0, -122)], "The disks plug straight into its eight sockets.", ao=(512, 512))  # fmt: skip
    add("mainboard", "System board", board.board(m, arts), [go(10, 0, 0.25, 0, -14, 0), go(10, 0.25, 1, 0, 0, 130)], "Room for two processors and 24 memory modules.", was["board"], ao=(1152, 1152))  # fmt: skip
    add("card_raid", "Smart Array P440ar", board.controller(m, arts), [go(9, 0, 0.5, 0, 0, 70)], "Disk controller on a plug of its own, so that all expansion slots stay free.", parent="mainboard", ao=(512, 512))  # fmt: skip
    for i in range(2):
        add(f"heatsink_cpu_{i + 1}", f"Processor cooler {i + 1}", board.cooler(m, arts, i), [go(9, 0.1 + 0.1 * i, 0.6 + 0.1 * i, 0, 0, 108)], "No fan of its own: the fan cage blows through it.", parent="mainboard", ao=(256, 256))  # fmt: skip
        add(f"ic_cpu_{i + 1}", f"Xeon E5 processor {i + 1}", board.processor(m, arts, i), [go(9, 0.35 + 0.1 * i, 0.85 + 0.1 * i, 0, 0, 52)], "Each processor has 12 of the memory slots.", parent="mainboard")  # fmt: skip
    add("ram", "Memory modules", board.memory(m, arts), [go(9, 0.3, 0.9, 0, 0, 90)], "DDR4, one module for each processor in this server.", parent="mainboard")  # fmt: skip
    return {
        "parts": parts,
        "steps": STEPS,
        "replaces": ["system"],
        "at": (0, 0, 0),
        "motions": [op.move(1, (0, -80, 0), (0, 0.4))],
    }  # room behind for the supply
