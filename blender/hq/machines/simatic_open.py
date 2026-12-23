"""SIMATIC IPC427C taken apart. The closed model gives the case, the port panel, the sockets' shells and the battery;
this file sorts them into real parts and puts the real boards, disk, screws and leads in place of its simplified inside.
Order of the steps: Siemens' operating instructions, pages 63 (cover), 64 (memory), 73 and 77 (rear panel, disk) and 79 (battery).
The manual stops there: that the port panel comes off next, and the boards after it, is read from how the sheets and screws
overlap in its photos. Sources, sizes and estimates: simatic.sources.md, "Inside".
"""

import openable as op
import pipeline as pl

from machines import place
from machines import simatic_boards as bd
from machines import simatic_inart as inart
from machines import simatic_layout as lay

U = (-131.0, -66.5, 8.41)  # the closed model's UNIT

STEPS = ["Undo the cover screws", "Lift off the cover", "Take out the backup battery", "Take off the rear panel", "Slide out the hard disk",
         "Tilt out the memory module", "Take off the port panel", "Unplug and lift out the power supply", "Lift the main board off the heat sink"]  # fmt: skip


def open_art(a):
    return inart.artwork(a)


def desk(x, y, z):
    return x + U[0], y + U[1], z + U[2]


def sort_system(objs):
    """Which real part each object of the closed box belongs to."""
    out = {n: [] for n in ("chassis", "front", "jacks", "psu", "board")}
    for o in objs:
        n = o.name.split(".")[0]
        if n in ("boards", "shade", "rail", "post"):  # the simplified inside
            continue
        ys = [v.co.y - U[1] for v in o.data.vertices]
        zs = [v.co.z - U[2] for v in o.data.vertices]
        at_front = max(ys) < 2.0 and min(zs) > 0
        if n in ("jack", "jack_in"):
            to = "jacks"
        elif n.startswith(("header", "cup", "pole", "insert", "rocker", "switch")):
            to = "psu"
        elif n.startswith(("usb_", "jack_", "dvi_", "dshell", "dface", "dpin", "pin")):
            to = "board"
        elif n in ("front", "boss", "rivet", "lamp", "d_earth") or at_front:
            to = "front"
        elif n in (
            "side",
            "heatsink",
            "torx",
            "torx_in",
            "washer",
            "bore",
            "rating",
            "d_hot",
            "dimple",
        ) or n.startswith("clamp"):
            to = "chassis"
        else:
            raise ValueError(f"no part for {o.name}")
        out[to].append(o)
    return out


def heat_sink_inside(m, arts):
    """Posts and pads on the inner side of the extrusion. ESTIMATE: no photo shows it bare."""
    k, web, under = bd.Kit(arts), 18.0, lay.ZM - bd.TH
    for q in lay.SPACERS + lay.SPRINGS:
        k.at(*lay.mm(*q), web).tube(
            [(3.0, 0), (3.0, under - web), (1.6, under - web, "dark"), (1.6, under - web)], "alu", n=12
        )
    for name in ("cpu", "gmch"):
        (px, py), size, h = lay.BELOW[name]
        x, y = lay.mm(px, py)
        w = size + (4 if name == "cpu" else 0)
        k.at().box(w, w, under - h - 0.6 - web, "alu", x, y, web, taper=0.2)
        k.box(w - 4, w - 4, 0.6, "greypad", x, y, under - h - 0.6)
    for q in lay.EDGE_SCREWS:  # tabs of the side sheet that carry the edge of the board
        x, y = lay.mm(*q)
        k.at().box(260.6 - x + 3.6, 9, 1.2, "bracketzinc", (260.6 + x - 3.6) / 2, y, under - 1.2, floor=True)
        k.at(x, y, under - 3.2).tube([(2.4, 0), (2.4, 2)], "bracketzinc", n=10)
    for x in (12, 71):
        for y in (12, 120):
            k.at(x, y, 3.0).tube(
                [(2.6, 0), (2.6, lay.ZP - bd.TH - 3.0), (1.2, lay.ZP - bd.TH - 3.0, "dark")], "leg", n=8
            )
    return k.make("bits_posts", m["inside"])


def split_panel(objs, names):
    a = [o for o in objs if o.name.split(".")[0] in names]
    return a, [o for o in objs if o not in a]


def bare(objs):
    """The closed model paints the inner side of the extrusion dark, as seen through slots; here it is plain aluminium."""
    for o in objs:
        if o.name.startswith("heatsink"):
            for f in o.data.polygons:
                f.material_index = 0


def open_kit(a, arts):
    import bpy

    from machines import simatic  # simatic.py imports this file at its end

    c = op.closed(simatic.build(a, arts), "system")
    m = {"inside": pl.material("inside", "#ffffff", 0.55, tex=f"{a}/si_inside.png")}
    s = sort_system(c["system"])
    bare(s["chassis"])
    mv, hg = op.move, op.hinge
    parts = []

    def add(pid, name, objs, motions, note="", **kw):
        parts.append(op.Part(pid, name, objs, motions, note=note, **kw))

    def new(*objs):
        return place(list(objs), U)

    cell, holder = split_panel(c["panel_battery"], ("batt_cell", "batt_lead"))
    screws_rear, rear = split_panel(c["panel_rear"], ("torx", "torx_in", "washer"))

    add("chassis", "Heat sink and side walls", [*s["chassis"], *new(heat_sink_inside(m, arts))], [],
        "One aluminium extrusion with thirteen fins. It cools the processor without a fan.", ao=(1024, 1024))  # fmt: skip
    add("panel_cover", "Cover", c["panel_cover"], [mv(2, (0, 0, 92), (0, 0.6)), mv(2, (0, 178, 8), (0.4, 1)), hg(2, desk(131, 244, 138), (1, 0, 0), 62, (0.4, 1))],
        "Painted sheet with the plan of the ports printed on it.", ao=(512, 512))  # fmt: skip
    add(
        "screws_cover",
        "Cover screws",
        c["panel_cover_screws"],
        [mv(1, (0, 0, 32))],
        "Six Torx T8 screws.",
        parent="panel_cover",
    )
    # the cell comes out in its holder, slides out of it along its own axis, and only then is the cover put aside
    add("panel_battery", "Battery cover", holder, [mv(3, (0, -45, 0), (0, 0.35)), mv(3, (78, -10, 0), (0.75, 1))], note="One screw holds it. The backup battery comes out together with it.")
    add("battery", "Backup battery", cell, [mv(3, (0, -45, 0), (0, 0.35)), mv(3, (80, 0, 0), (0.35, 0.6)), mv(3, (0, 31, 0), (0.6, 0.8))],
        "A lithium cell that keeps the settings and the clock for at least five years.")  # fmt: skip
    add(
        "panel_rear",
        "Rear panel",
        rear,
        [mv(4, (0, 120, 0), (0.3, 0.6)), mv(4, (0, 10, 62), (0.6, 1))],
        "Four screws hold it.",
        ao=(512, 512),
    )
    add("screws_rear", "Rear panel screws", screws_rear, [mv(4, (0, 28, 0), (0, 0.3))], parent="panel_rear", note="Four screws. With the rear panel off, the hard disk can be reached.")
    x, z = 262 - 35.5, 39.0
    add("panel_cf", "Memory card door", c["panel_cf"], [hg(4, desk(x, 133, z), (0, 1, 0), 180, (0, 0.3))],
        "Turns half a revolution to free the slot for a CompactFlash card.", parent="panel_rear")  # fmt: skip
    add(
        "drive_tray",
        "Disk holder",
        new(bd.tray(m, arts)),
        [mv(5, (0, 122, 0), (0, 0.4)), mv(5, (125, 0, 0), (0.4, 0.7)), mv(5, (0, -110, 0), (0.7, 1))],
        note="It carries the disk and comes out of the bay together with it.",
    )
    add("drive_disk", "Hard disk", new(bd.disk(m, arts)), [mv(5, (0, 0, 42), (0.7, 1))], "2.5-inch, 80 GB or more. Siemens advises a new one every three years.",
        parent="drive_tray")  # fmt: skip
    hx, hy = lay.mm(1010, 745)
    add("ram_1", "Memory module", new(bd.module(m, arts)),
        [hg(6, desk(hx, hy, lay.ZM + 3.6), (1, 0, 0), -26, (0, 0.35)), mv(6, (0, -18, 34), (0.35, 0.6)), mv(6, (0, 0, 26), (0.6, 1)),
         hg(6, desk(hx, hy, lay.ZM + 3.6), (1, 0, 0), 26, (0.6, 1))],
        "1 GB of DDR3. A soft pad under it leads its heat away.", parent="mainboard")  # fmt: skip
    add(
        "panel_front",
        "Port panel",
        s["front"],
        [mv(7, (0, -150, 0), (0.25, 1))],
        "Front and top frame are one folded sheet of steel.",
        ao=(1024, 1024),
    )
    add(
        "screws_ports",
        "Socket screws",
        s["jacks"],
        [mv(7, (0, -30, 0), (0, 0.25))],
        "Hexagon posts of the DVI and serial sockets.",
        parent="panel_front",
    )
    add("psu", "Power supply", [*s["psu"], *new(bd.supply(m, arts))], [mv(8, (0, 0, 78), (0.2, 0.6)), mv(8, (-132, 0, 0), (0.6, 0.85)), mv(8, (0, 0, -60), (0.85, 1))],
        "Turns 24 volts from the cabinet into 3.4, 5.1 and 12 volts, up to 60 watts.", ao=(512, 512))  # fmt: skip
    add(
        "cable_power",
        "Power leads",
        new(bd.supply_lead(m, arts)),
        [mv(8, (-7, 0, 0), (0, 0.1)), mv(8, (0, 0, 15), (0.1, 0.2))],
        "Twelve leads in one plug.",
        parent="psu",
    )
    pivot = desk(169, 128 + 40, lay.ZM + 92)
    add("mainboard", "Main board", [*s["board"], *new(bd.main_board(m, arts))], [mv(9, (0, 40, 92), (0.3, 1)), hg(9, pivot, (1, 0, 0), 24, (0.6, 1))],
        "Processor and chipset are on its underside, pressed against the heat sink.", ao=(1024, 1024))  # fmt: skip
    add("screws_board", "Board screws and spacers", new(bd.board_screws(m, arts)), [mv(9, (0, 0, 26), (0, 0.3))],
        "Two are sprung, so that they press the processor to the heat sink evenly.", parent="mainboard")  # fmt: skip
    used = {o for p in parts for o in p.objs}
    for o in [
        o for o in bpy.data.objects if o not in used
    ]:  # what is left of the simplified inside would shade the bake
        print("[hq] left out", o.name)
        bpy.data.objects.remove(o)
    return {"parts": parts, "steps": STEPS, "replaces": ["system"], "at": (0, 0, 0)}
