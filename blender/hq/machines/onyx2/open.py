"""Onyx2 rack taken apart: the closed model's covers and panels sorted into parts, with the inside of boards.py behind them.

Order and directions follow SGI's service manual 108-0155-003: covers and the plastic at the front come off first, the supply and the
fans leave through the front, every board through the rear. What is SCALED and what is ESTIMATED: sources.md, "Inside"."""


import openable as op
import pipeline as pl

from machines import place
from machines.onyx2 import inart as onyx2_inart, model as onyx2
from machines.onyx2 import boards as brd
from machines.onyx2.front import F, WIN
from machines.onyx2.rear import CX, CZ, GX, IO, XTOWN, Y
from machines.onyx2.shape import bow, slab

STEPS = ["Open the front doors", "Take off the front covers", "Take off the side panels and the top", "Pull out the drives and the module's controller", "Pull out the power supplies and the fan trays",
         "Unplug the cable between the two modules", "Slide out the graphics boards", "Slide out the node board and the input and output boards", "Take a processor and a memory module off the node board"]  # fmt: skip
Y0 = onyx2.AT[1]
# plain colours of the closed model -> patches of the inside atlas, which keeps every part at a few draws
FOLD = {"black": "carrier", "edge": "zincdark", "white": "white", "gold": "goldpin", "brass": "goldpin", "red": "red", "amber": "copper", "alu": "alu", "steel": "zinc", "cord": "carrier", "dark": "carrier", "lcd": "red", "steelpaint": "bus"}


def open_art(a):
    return {"onyx2_inside": onyx2_inart.artwork(a)}


def hollow(p):
    """Leave out what only closes the view into the modules."""
    keep = []
    for o in p["frame"]:
        n = o.name.split(".")[0]
        z = [v.co.z for v in o.data.vertices]
        if (n == "bay" and max(z) - min(z) > 120) or (n == "vent_sheet" and min(z) < 1500):
            op.bpy.data.objects.remove(o)
        else:
            keep.append(o)
    return keep


def open_kit(a, arts):
    m = onyx2.materials(a)
    art = arts["onyx2_inside"]
    m["inside"] = pl.material("inside", "#ffffff", 0.5, tex=f"{a}/onyx2_inside.png", shine=f"{a}/onyx2_inside_shine.png")
    patch = {k: art["xt"]["patch"][v] for k, v in FOLD.items()}
    p = onyx2.groups(m, arts)
    parts = []

    def add(pid, name, obs, motions=(), note="", **kw):
        obs = list(obs)
        place(obs, onyx2.AT)
        onyx2.cbm.swatch(obs, patch, m["inside"])
        parts.append(op.Part(pid, name, obs, list(motions), note=note, **kw))

    def go(step, by, s=0, e=1):
        return op.move(step, by, span=(s, e))

    def turn(step, x, y, z, axis, deg, s=0, e=1):
        return op.hinge(step, (x, y + Y0, z), axis, deg, span=(s, e))

    UP = (0, 0, 1)
    big, mid = (1024, 1024), (512, 512)
    zinc = m["zinc"]
    frame = hollow(p)
    frame += [slab("bay_wall", -262, -226, 154, 156, 1190, 1600, zinc), slab("bay_wall", 134, 238, 154, 156, 1282, 1600, zinc), slab("bay_wall", 220, 238, 154, 156, 1190, 1282, zinc), slab("bay_wall", -226, 134, 154, 156, 1592, 1600, zinc)]
    frame += [slab("bay_wall", -262, -226, 154, 156, 256, 602, zinc), slab("bay_wall", 134, 238, 154, 156, 346, 602, zinc), slab("bay_wall", 220, 238, 154, 156, 256, 346, zinc), slab("bay_wall", 145, 238, 154, 156, 602, 746, zinc), slab("bay_floor", -224, 222, 156, 420, 602, 604, zinc), slab("bay_floor", -224, 222, 156, 420, 744, 746, zinc), slab("bay_back", -224, 222, 418, 420, 604, 744, zinc)]
    rest = [o for k in p if k.startswith(("node_", "slot_blank", "slot_rm", "slot_ge", "slot_dg", "slot_ktown")) and k not in ("node_4", "slot_ge", "slot_rm", "slot_dg", "slot_ktown") for o in p[k]]
    add("chassis", "Rack", [*frame, *p["gfx_module"], *p["cpu_module"], *p["pdu"], *p["cords"], *rest], ao=(2048, 2048),
        note="Two modules stand in it: graphics above, processors and disks below. A larger Onyx2 was several racks joined together.")
    add("midplane_1", "Midplane of the graphics module", brd.midplane(m, art, "gfx"), note="All graphics boards plug into it from the rear. It has room for two complete graphics pipes.", ao=mid)
    add("midplane_2", "Midplane of the compute module", brd.midplane(m, art, "cpu"), note="It joins the node boards, the input and output boards and the disks.", ao=mid)
    add("logic_mmsc", "Logic unit of the rack controller", p["mmsc_unit"], note="It gathers the messages of both modules for the display at the front.")

    # 1 doors
    add("panel_door", "Curved door", p["door"], [turn(1, 374, 127, 0, UP, 95)], "It covers the cable channel at the right side of the rack.", ao=big)
    # 2 front covers: straight off their catches, then to both sides of the rack
    left, right = -1060.0, 1080.0
    add("panel_graphics", "Cover of the graphics module", p["gfx_cover"], [go(2, (0, -420, 0), 0, 0.35), go(2, (left, 0, 0), 0.35, 0.75), go(2, (0, 0, -1212), 0.75, 1)], "Behind it are a power supply and nine fans.", ao=big)
    add("panel_graphics_door", "Dark door in the cover", p["gfx_door"], [turn(1, WIN[0] + 4, F - 6 + bow(162), 0, UP, -86, 0.2, 1), turn(2, WIN[0] + 4, F - 6 + bow(162), 0, UP, 86, 0.1, 0.35)],
        "The controller of the graphics module is behind it.", parent="panel_graphics")  # fmt: skip
    add("display", "Display of the rack controller", p["console"], [go(2, (-16, -60, 0), 0, 0.05), go(2, (0, -860, 0), 0.05, 0.4), go(2, (right + 16, 0, 0), 0.4, 0.8), go(2, (0, 0, -640), 0.8, 1)], "It shows the state of the whole rack and switches the modules on and off.", ao=big)
    add("panel_disk_bay", "Door of the disk bay", p["disk_door"], [go(2, (0, -760, 0), 0.1, 0.45), go(2, (right, 0, 0), 0.45, 0.85), go(2, (0, 0, -888), 0.85, 1)], "The space behind it could take a box of extra disks. Here it is empty.")
    add("baffle_front", "Air intake", p["baffle"], [go(2, (0, -560, 0), 0.1, 0.45), go(2, (right, 0, 0), 0.45, 0.85), go(2, (0, 0, -754), 0.85, 1)], "Air for the graphics module enters between its slats.")
    add("panel_compute", "Cover of the compute module", p["cpu_cover"], [go(2, (0, -780, 0), 0, 0.4), go(2, (left, 0, 0), 0.4, 0.85), go(2, (0, 0, -202), 0.85, 1)], "Behind it are the second power supply and its fans.", ao=big)
    add("panel_compute_door", "Dark door of the drives", p["cpu_door"], [go(1, (0, -14, 0), 0, 0.15), turn(1, -285, F - 18 + bow(285), 0, UP, -86, 0.15, 1), turn(2, -285, F - 18 + bow(285), 0, UP, 86, 0.25, 0.5), go(2, (0, -1066, 0), 0, 0.4), go(2, (left, 0, 0), 0.4, 0.85), go(2, (0, 0, -198), 0.9, 1)],
        "The CD-ROM drive, the controller and five disks are behind it.")  # fmt: skip
    add("panel_connectors", "Cover of the link sockets", p["connector_cover"], [go(2, (0, -330, 0), 0.2, 0.45), go(2, (460, 0, 0), 0.45, 0.8), go(2, (0, 0, -196), 0.85, 1)], "Large systems were built by joining modules here with thick cables.", ao=mid)
    add("panel_foot", "Cable cover", p["foot_cover"], [go(2, (-16, -60, 0), 0, 0.05), go(2, (0, -1010, 0), 0.05, 0.5), go(2, (0, 0, -42), 0.6, 1)], "Cables run out of the rack behind it.", ao=mid)
    # 3 sides and top
    add("panel_side_left", "Left side panel", p["side_left"], [go(3, (-420, 0, 0), 0, 0.6)], "Plain sheet, hooked onto the frame.", ao=mid)
    add("panel_side_right", "Right side panel", p["side_right"], [go(3, (420, 0, 0), 0, 0.6)], "The power strip and the logic unit of the rack controller are behind it.", ao=mid)
    add("panel_top", "Top", p["cap"], [go(3, (0, 0, 340), 0.3, 1)], "The warm air leaves through its slats.", ao=big)
    # 4 drives
    d = F + 38 + 64
    add("cdrom", "CD-ROM drive", [*p["cdrom"], *brd.box(m, art, -221, -181, d + 6, d + 206, 617, 737)], [go(4, (0, -420, 0), 0, 0.6)], "IRIX was installed from it.")
    add("msc", "Module controller", [*p["msc"], *brd.box(m, art, -174, -120, d - 4, d + 100, 618, 736, "carrier")], [go(4, (0, -330, 0), 0.1, 0.7)], "The key switch turns the module on. The controller watches the voltages, the fans and the temperature.")
    for i in range(5):
        x = -88 + 51.5 * i
        add(f"drive_{i + 1}", "System disk" if i == 0 else f"Disk {i + 1}", [*p[f"disk_{i + 1}"], *brd.drive(m, art, x, d)], [go(4, (0, -290 - 60 * (4 - i), 0), 0.15 + 0.08 * i, 0.68 + 0.08 * i)],
            "A 3.5 inch SCSI disk on a sled that can be changed while the machine runs." if i == 0 else "The rack reads its disks through the midplane, so no cable has to be unplugged.")  # fmt: skip
    # 5 supplies and fans
    add("psu", "Power supply of the compute module", brd.supply(m, art, 350, 244), [go(5, (0, -760, 0), 0, 0.7)], "It turns the mains into the voltages of the midplane.", ao=mid)
    add("fan_1", "Fan tray of the compute module", brd.tray(m, art, 262, 78), [go(5, (0, -900, 0), 0.15, 0.85), go(5, (0, 0, -225), 0.8, 1)], "Nine fans blow upwards through the supply and the boards.", ao=mid)
    add("psu_2", "Power supply of the graphics module", brd.supply(m, art, 1284, 300), [go(5, (0, -620, 0), 0.1, 0.8)], "The graphics boards have a supply of their own.", ao=mid)
    add("fan_2", "Fan tray of the graphics module", brd.tray(m, art, 1216, 62), [go(5, (0, -760, 0), 0.25, 1)], "The same tray as below. The air goes up past the boards and leaves through the top.", ao=mid)
    # 6 cable
    add("cable_link", "Crosstown cable", p["crosstown"], [go(6, (0, 260, 0), 0, 0.4), go(6, (640, 0, 0), 0.4, 1)], "Every picture travels from the processors to the graphics boards through this cable.")

    # 7, 8 boards: straight out of the rear, then to their places in a row, component side to the visitor
    def out(step, x, to, back, s, e, up=0.0):
        q = e - s
        r = [go(step, (0, 330, 0), s, s + 0.35 * q), go(step, (to - x, back - 330, 0), s + 0.35 * q, s + 0.72 * q), turn(step, x, Y - 115, 0, UP, -90, s + 0.68 * q, e)]
        return r + ([go(step, (0, 0, up), s + 0.6 * q, e)] if up else [])

    def board(pid, name, art_name, objs, x, z, step, to, back, s, e, note, up=0.0, **kw):
        add(pid, name, [*objs, *brd.make(brd.board(art, art_name, x, z), art_name, m)], out(step, x, to, back, s, e, up), note, **kw)

    for pid, name, key, px, to, s, note in (
        ("card_ge", "Geometry engine board", "ge", 137, 560, 0.45, "It places and lights the corners of every triangle."),
        ("card_rm", "Raster manager board", "rm", 172, 190, 0.3, "It fills the triangles with colour and texture. A pipe can have up to four of them, this one has one."),
        ("card_dg", "Display generator board", "dg", 344, -180, 0.15, "It turns the finished picture into the signals of up to two screens."),
        ("card_ktown", "KTOWN board", "ktown", 429, -550, 0.0, "The cable from the compute module ends here."),
    ):  # fmt: skip
        board(pid, name, key, p[f"slot_{key}"], GX(px) - 4, brd.GFX_Z + 1, 7, to, 640, s, s + 0.55, note, ao=mid)
    kx = brd.NODE_X
    kz = brd.NODE_Z
    node = brd.board(art, "node", kx, kz)
    add("card_node", "Node board", [*p["node_4"], *brd.make(node, "node", m), *(o for i in range(1, 4) for o in brd.dimm(m, art, i)), *brd.himm(m, art, 1)], out(8, kx, 440, 640, 0, 0.6), ao=mid,
        note="Processors and memory share one board. The module has room for four of them, and the hub chip under the large heat sink lets every processor use the memory of all.")  # fmt: skip
    add("ic_cpu", "Processor module", brd.himm(m, art, 0), [go(9, (-170, 0, 0), 0, 0.6), go(9, (0, 0, -20), 0.6, 1)], "An R10000 or R12000 processor with its cache, face down under the heat sink.", parent="card_node")
    add("ram_1", "Memory module", brd.dimm(m, art, 0), [go(9, (-150, 0, 0), 0.2, 0.8), go(9, (0, 0, 60), 0.6, 1)], "Modules are always added in pairs.", parent="card_node")
    board("card_io6", "Base input and output board", "io6", p["io6g"], IO[0] - 3, IO[2], 8, 40, 640, 0.2, 0.8, "Network, serial lines, disks, sound, keyboard and mouse come in here.")
    board("card_xtown", "Crosstown board", "xtown", p["xtown"], CX(XTOWN[0]) - 3, CZ(560), 8, -330, 640, 0.4, 1, "The other end of the cable to the graphics module.")
    return {"parts": parts, "steps": STEPS, "replaces": ["system", "doors"], "at": (0, 0, 0), "cables": []}



