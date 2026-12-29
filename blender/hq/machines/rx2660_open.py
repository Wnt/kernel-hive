"""HP Integrity rx2660 taken apart, in the order of the component list on HP's own cover label. The closed model gives every outside part;
this file adds the inside. Sources, sizes and estimates: rx2660.sources.md, "Inside". Everything is drawn in the server's own frame and
then moved to its desk; the display, keyboard and mouse are hidden while the server is open, so its parts lie where they stood.
"""

try:
    import bmesh
except ImportError:  # the art is drawn outside Blender
    bmesh = None

import openable as op
import pipeline as pl

from machines import place
from machines import rx2660_board as board
from machines import rx2660_inart as inart
from machines import rx2660_layout as lay
from machines import rx2660_units as unit
from machines.dc5800_units import bx, dye
from machines.dl380g9_board import Kit
from machines.dl380g9_open import mid, zinc_plate

STEPS = ["Slide the top cover back and lift it off", "Lift off the air baffle", "Pull out the memory modules", "Lift off the processor cage and take out the processors", "Slide out the power supply and the blank beside it",
         "Pull out the DVD drive, the disks and the disk blanks", "Lift out the fans, then their boards", "Lift out the I/O assembly", "Unplug the cables, take out the disk backplane and the power supply bay", "Lift out the system board"]  # fmt: skip


def open_art(a):
    return {"interior": inart.artwork(a)}


def materials(m, a):
    m["inside"] = pl.material("rxinside", "#ffffff", 0.5, tex=f"{a}/rx_inside.png")
    m["shroud"] = pl.material("rxshroud", "#96928a", 0.4, 0.5)
    return m


def case(m, arts):
    """Studs that carry the system board, angles that carry the fan boards. Their shape is an estimate."""
    k = Kit(arts)
    for x, y in lay.KEYS:
        k.at(x, y - 2, 1).tube([(3.0, 0), (3.0, 5.2), (0.4, 5.2)], "steel", "z", 12)
    for x, y in lay.HOLES:
        k.at(x, y, 1).tube([(3.0, 0), (3.0, 5.2), (0.4, 5.2)], "steel", "z", 12)
    for x, y0, y1 in ((-207, -296, -180), (51, -296, -180), (101, -140, -40), (209, -140, -40)):
        bx(k, x, x + 1, y0, y1, 1, 18.4, "sheet")
        bx(k, x, x + 2.6, y0, y1, 17.6, 18.4, "sheet")
    return [k.make("bits_case", m["inside"])]


# dark sheets that stand behind openings of the closed model; the real inside takes their place
RAIL = (-10.0, 26.4)  # right end and top of the strip round the sockets, seen on the photos of the board
BACKING = ("perfb", "sockb", "ftopb")
CLOSER = {"psback": 16.6, "blankb": 4.0, "footb": 6.6}  # these move up to the sheet in front of them


def base(o):
    return o.name.split(".")[0]


def sort(units, keep):
    """Objects of the closed server by the part they leave with."""
    out = {n: [] for n in ("chassis", "mainboard", "dvd", "disk0", "disk1", "blanks", "psu", "blank", "bay", "io")}
    where = {"ports": "mainboard", "dvd": "dvd", "psu": "psu", "blank": "blank", "slots": "io"}
    for group, objs in units.items():
        for o in objs:
            if o not in keep:
                continue
            key = where.get(group, "chassis")
            if group == "drives":
                x = mid(o)[0]
                key = "disk0" if x < 84 else "disk1" if x < 101.5 else "blanks"
            elif base(o) in ("bayfloor", "baywall"):
                key = "bay"
            out[key].append(o)
    for o in [o for objs in out.values() for o in objs if base(o) in BACKING]:
        for objs in out.values():
            if o in objs:
                objs.remove(o)
        keep.remove(o)
        pl.bpy.data.objects.remove(o)
    lost = keep - {o for objs in out.values() for o in objs}
    assert not lost, sorted(o.name for o in lost)
    return out


def rail(objs):
    """Cuts the lower left part out of the rear wall and its legend: the strip round the sockets is fixed to the system board."""
    out = []
    for o in [o for o in objs if base(o) in ("rearwall", "d_band1")]:
        twin = o.copy()
        twin.data = o.data.copy()
        pl.bpy.context.collection.objects.link(twin)
        cut(twin, [((RAIL[0], 0, 0), (1, 0, 0)), ((0, 0, RAIL[1]), (0, 0, 1))])
        side = o.copy()
        side.data = o.data.copy()
        pl.bpy.context.collection.objects.link(side)
        cut(side, [((RAIL[0], 0, 0), (-1, 0, 0))])
        cut(o, [((RAIL[0], 0, 0), (1, 0, 0)), ((0, 0, RAIL[1]), (0, 0, -1))])
        out.append(twin)
        objs += [side]
    band = [o for o in objs if base(o) == "d_band2"]
    for o in band:
        objs.remove(o)
    for o in [o for o in objs if not o.data.polygons]:
        objs.remove(o)
        pl.bpy.data.objects.remove(o)
    return out + band


def cut(o, planes):
    """Keeps what lies behind every plane (point, normal) and closes the cut faces."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    for at, n in planes:
        got = bmesh.ops.bisect_plane(
            bm, geom=[*bm.verts, *bm.edges, *bm.faces], plane_co=at, plane_no=n, clear_outer=True
        )
        edges = [e for e in got["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        if edges and not base(o).startswith("d_"):
            bmesh.ops.holes_fill(bm, edges=edges)
    bm.to_mesh(o.data)
    bm.free()


def open_kit(a, arts):
    from machines import rx2660 as server

    at = server.UNIT
    shut = server.build(a, arts)
    units = shut["units"]
    old = op.closed(shut, "system")
    m = materials({q.name.split(".")[0].removeprefix("rx"): q for q in pl.bpy.data.materials}, a)
    arts = arts | {"xt": arts["interior"], "inside": arts["interior"]}
    for objs in old.values():
        place(objs, tuple(-v for v in at))
        for o in objs:
            o.data.transform(o.matrix_basis)
            o.matrix_basis.identity()
    was = sort(units, set(old["system"]))
    for o in (o for objs in was.values() for o in objs if base(o) in CLOSER):
        c = mid(o)
        for v in o.data.vertices:
            v.co = (c[0] + (v.co.x - c[0]) * 0.95, v.co.y + CLOSER[base(o)], v.co.z)
    was["mainboard"] += rail(was["chassis"])
    for o in was["chassis"]:  # the closed model needs the disk cage only as a dark hollow
        if base(o) in ("cagewall", "cagefloor", "cageroof"):
            o.data.materials[0] = m["galv"] if base(o) != "cagewall" else m["black"]
    parts = []

    def go(step, p0, p1, *v):
        return op.move(step, v, span=(p0, p1))

    def swing(step, p0, p1, p, axis, deg):
        return op.hinge(step, tuple(p[i] + at[i] for i in range(3)), axis, deg, span=(p0, p1))

    def out(step, x, y, z, up=110.0, p0=0.0, p1=1.0):
        """Up out of the case, across, down on the table: x, y, z are the whole way."""
        d = p1 - p0
        return [
            go(step, p0, p0 + 0.32 * d, 0, 0, up),
            go(step, p0 + 0.3 * d, p0 + 0.76 * d, x, y, 0),
            go(step, p0 + 0.74 * d, p1, 0, 0, z - up),
        ]

    def add(pid, name, new, motions, note="", have=(), rear=False, dark=False, **kw):
        new = zinc_plate(new, m, arts)
        for o in have:
            if dark and base(o) and o.data.materials[0] == m["dark"]:
                dye(o, arts, m, "dark")
        if rear:  # its sheet metal shows in the rear wall: one steel through the whole part
            for o in new:
                for i, q in enumerate(o.data.materials):
                    if q == m["galv"]:
                        o.data.materials[i] = m["galvrear"]
        parts.append(op.Part(pid, name, place([*have, *new], at), motions, note=note, **kw))

    add(
        "chassis",
        "Chassis",
        case(m, arts),
        [],
        "Two rack units high. The cage at the front right takes eight small disks.",
        was["chassis"],
        ao=(1024, 1024),
    )
    add(
        "panel_cover",
        "Top cover",
        [],
        [
            go(1, 0, 0.15, 0, 20, 0),
            go(1, 0.15, 0.45, 0, 0, 330),
            swing(1, 0.42, 0.68, (0, 0, 86), (0, 1, 0), -96),
            go(1, 0.62, 0.82, 209, 0, 0),
            go(1, 0.8, 1, 0, 0, -193.4),
        ],
        "The latch pushes it back. HP's label on it shows where every part sits.",
        old["panel_cover"],
        ao=(1024, 1024),
    )
    add(
        "baffle",
        "Air baffle",
        unit.baffle(m, arts),
        out(2, -515, 410, -55.4, 90),
        "Leads the air of the fans through the processor coolers.",
    )
    add(
        "ram",
        "Memory modules",
        board.memory(m, arts),
        [go(3, 0, 0.8, 0, 0, 90), go(3, 0.75, 1, 0, 26, 0)],
        "DDR2 memory with error correction, in pairs. The board has eight sockets.",
        parent="mainboard",
    )
    add(
        "cage_cpu",
        "Processor cage",
        board.cage(m, arts),
        out(4, -615, -213, -8, 150, 0, 0.5),
        "Guides the two processor modules down on their sockets.",
        ao=(512, 512),
    )
    for i, n in enumerate((1, 0)):
        add(
            f"cpu_{n}",
            f"Itanium 2 processor {n}",
            board.processor(m, arts, i),
            out(4, -520, 235, -7.8, 150, 0.35 + 0.1 * i, 0.9 + 0.1 * i),
            "Copper cooler, processor and its power converter come out as one module.",
            ao=(512, 512),
        )
    add(
        "psu",
        "Power supply",
        unit.supply(m, arts),
        [
            go(5, 0, 0.35, 0, 222, 0),
            go(5, 0.35, 0.7, -780, 0, 0),
            go(5, 0.68, 0.9, 0, -462, 0),
            go(5, 0.88, 1, 0, 0, -27.6),
        ],
        "Can be changed while the server runs, if a second one is fitted.",
        was["psu"],
        rear=True,
        ao=(512, 512),
    )
    add(
        "psu_blank",
        "Power supply blank",
        [],
        [
            go(5, 0.3, 0.45, 0, 30, 0),
            go(5, 0.43, 0.56, 0, 0, 90),
            go(5, 0.55, 0.85, -567, -250, 0),
            go(5, 0.85, 1, 0, 0, -117.4),
        ],
        "Closes the empty bay, so that the air takes the right way.",
        was["blank"],
        dark=True,
    )
    add(
        "drive_optical",
        "DVD drive",
        unit.optical(m, arts),
        [
            go(6, 0, 0.15, 0, -170, 0),
            go(6, 0.13, 0.2, 0, 0, 60),
            go(6, 0.2, 0.36, -470, 0, 0),
            go(6, 0.35, 0.48, 0, 370, 0),
            go(6, 0.48, 0.55, 0, 0, -63.6),
        ],
        "A slim drive, as in a laptop computer.",
        was["dvd"],
        dark=True,
        ao=(256, 256),
    )
    for i, dx in enumerate((-1021.0, -953.0)):
        x = lay.BP_X[i]
        add(
            f"drive_{i + 1}",
            f"Hard disk {i + 1}",
            unit.disk(m, arts, i),
            [
                go(6, 0.3 + 0.1 * i, 0.45 + 0.08 * i, 0, -165, 0),
                go(6, 0.45 + 0.15 * i, 0.53 + 0.14 * i, 0, 0, 110),
                swing(6, 0.52 + 0.14 * i, 0.6 + 0.13 * i, (x, 0, 42), (0, 1, 0), -90),
                go(6, 0.58 + 0.12 * i, 0.8 + 0.07 * i, dx, 0, 0),
                go(6, 0.8 + 0.06 * i, 0.87 + 0.06 * i, 0, 165, 0),
                go(6, 0.87 + 0.06 * i, 0.94 + 0.06 * i, 0, 0, -144.6),
            ],
            "2.5 inch SAS disk, 72 GB. It can be changed while the server runs.",
            was[f"disk{i}"],
            dark=True,
            ao=(256, 256),
        )
    add(
        "drive_blanks",
        "Disk blanks",
        unit.blanks(m, arts),
        [
            go(6, 0.1, 0.25, 0, -140, 0),
            go(6, 0.25, 0.33, 0, 0, 100),
            go(6, 0.33, 0.55, -910, 0, 0),
            go(6, 0.55, 0.62, 0, 140, 0),
            go(6, 0.62, 0.7, 0, 0, -104.4),
        ],
        "Fill the six unused bays.",
        was["blanks"],
        dark=True,
    )
    # its display socket stands under the front strip: up a little, back, and only then out
    fb = [
        go(7, 0.33, 0.35, 0, 4, 0),
        go(7, 0.35, 0.42, 0, 0, 36),
        go(7, 0.42, 0.48, 0, 22, 0),
        *out(7, -782, 564, -46.4, 114, 0.48, 1),
    ]
    add(
        "fans_front",
        "Front fans",
        unit.fans(m, arts, lay.FANS, "bits_fans1"),
        out(7, -782, 430, -20.2, 130, 0, 0.7),
        "Eight of the twelve fans. Each can be changed while the server runs.",
    )
    add(
        "board_fans_front",
        "Front fan board",
        unit.fan_board(m, arts, lay.FAN_BOARD, lay.FANS, "fb1", True),
        fb,
        "Also carries the display socket at the front.",
        ao=(256, 256),
    )
    add(
        "fans_io",
        "I/O fans",
        unit.fans(m, arts, lay.FANS2, "bits_fans2"),
        [go(7, 0.1, 0.25, -16, 0, 0), *out(7, -804, 370, -20.2, 130, 0.1, 0.75)],
        "Four more fans, for the expansion cards.",
    )
    add(
        "board_fans_io",
        "I/O fan board",
        unit.fan_board(m, arts, lay.FAN_BOARD2, lay.FANS2, "fb2"),
        [go(7, 0.45, 0.55, -16, 0, 0), *out(7, -804, 473, -18.2, 130, 0.4, 1)],
        "The two disk cables run below it.",
        ao=(256, 256),
    )
    io = [*unit.io_board(m, arts), *unit.io_cage(m, arts)]
    add(
        "io_assembly",
        "I/O assembly",
        io,
        [
            go(8, 0, 0.25, 0, 0, 75),
            go(8, 0.25, 0.45, -45, 0, 55),
            go(8, 0.43, 0.75, -382, 104, 0),
            swing(8, 0.6, 0.8, (92, 0, 47), (0, 1, 0), -90),
            go(8, 0.8, 1, 0, 0, -153.6),
        ],
        "Three PCI-X slots, all empty here. It comes out in one piece to change a card.",
        was["io"],
        rear=True,
        ao=(512, 512),
    )
    add(
        "cable_sas",
        "Disk cables",
        unit.cable_sas(m, arts),
        out(9, -446, -172, -1.2, 130, 0.22, 0.75),
        "Two SAS cables, four disks on each.",
    )
    add(
        "cable_power",
        "Disk power cable",
        unit.cable_power(m, arts),
        out(9, -535, 50, -21, 130, 0, 0.5),
        "Feeds the disks from the front corner of the system board.",
    )
    add(
        "backplane",
        "Disk backplane",
        unit.backplane(m, arts),
        [go(9, 0.45, 0.5, 0, 14, 0), *out(9, -585, 156, -4.8, 130, 0.5, 1)],
        "The disks plug straight into its eight sockets.",
        ao=(256, 256),
    )
    add(
        "power_bay",
        "Power supply bay",
        unit.power_board(m, arts),
        out(9, -666, -195, -20.9, 130, 0.2, 0.9),
        "Joins both supplies to the system board.",
        was["bay"],
        rear=True,
        ao=(256, 256),
    )
    add(
        "mainboard",
        "System board",
        board.board(m, arts),
        [go(10, 0, 0.25, 0, -24, 0), go(10, 0.25, 1, 0, 0, 130)],
        "It carries the sockets of the rear and the management processor, which works even when the server is off.",
        was["mainboard"],
        dark=True,
        ao=(1152, 1152),
    )
    return {
        "parts": parts,
        "steps": STEPS,
        "replaces": ["system"],
        "at": (0, 0, 0),
        "motions": [op.move(1, (0, -80, 0), (0, 0.4))],
    }
