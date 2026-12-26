"""The CM-5 taken apart: the rightmost device cabinet, the other two stay shut. Order and the way the covers move follow the Field Service
Guide (sliding front cover, louvred door on its magnetic latch, sliding louvred panels); how far things travel is chosen here.
The lamp boards do not move: the hall lights copies of the closed model's lamps in their places."""

import commodore as cbm
import geo
import openable as op
import pipeline as pl
from machines import cm5_boards as boards
from machines import cm5_inside as ins
from machines import cm5_lamps as lamps
from machines import cm5_layout as lay
from machines import cm5_power as power
from machines import cm5_shape as shape
from machines import place

STEPS = ["Swing out the louvred door over the power supplies", "Slide the front cover to the right", "Take off the narrow front panel", "Take off the clear covers of the front card cages",
         "Pull out a data router board and a control network board", "Slide away the two louvred panels at the rear and take off the skirt", "Pull out a processing node module", "Pull out a blower and a power supply",
         "Take off the end plate and the window of the lamp panel"]  # fmt: skip
I = lay.COUNT - 1
AT = lay.origin(I)
UP = (0, 0, 1)
DR_SLOT, CN_SLOT, PN_SLOT = 12, 11, 2


def lens_plate(m, i):
    """Dark lamps as one plate behind each lamp panel."""
    ox, oy, _ = lay.origin(i)
    x, (y0, y1) = lay.BOARD_X + 2 + ox, lay.BOARD_Y
    return shape.mesh(
        "lens", [[(x, y0 + oy, 524), (x, y1 + oy, 524), (x, y1 + oy, 1826), (x, y0 + oy, 1826)]], m["lens"]
    )


def neighbours(m, arts):
    out = []
    for i in range(I):
        obs = (
            shape.covers(m, i)
            + [o for v in shape.rear_louvres(m, i).values() for o in v]
            + power.bay(m, arts["print"])
            + shape.door(m)
        )
        out += place(obs, lay.origin(i))
        out += [lens_plate(m, i)]
    return out


def split(m):
    """The covers of the opened cabinet by name; its dark body goes away, the frame takes its place."""
    out = {}
    for o in shape.covers(m, I):
        n = o.name.split(".")[0]
        if n == "core":
            op.bpy.data.objects.remove(o)
        else:
            out.setdefault(n, []).append(o)
    return out


def clear_covers(m):
    return [
        shape.slab("sheet", 92, 534, 33, 36, z - 10, z + boards.SIZE[1] + 14, m["acryl"], 0)
        for z in ins.FRONT_Z.values()
    ]


def build(a, arts, m):
    art, flat = arts["inside"], arts["print"]["flat"]
    x = pl.material("inside", "#ffffff", 0.5, tex=f"{a}/cm5_inside.png", shine=f"{a}/cm5_inside_shine.png")
    m["acryl"] = pl.material("cm_acryl", "#aebcc2", 0.06)
    m["acryl"].node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.14
    m["acryl"].blend_method = "BLEND"
    parts, c = [], split(m)
    louvres = shape.rear_louvres(m, I)
    mv = op.move

    def kit():
        return ins.Kit(art["patch"], art["xt"])

    def turn(step, at, deg, s=0, e=1):
        return op.hinge(step, (at[0] + AT[0], at[1] + AT[1], at[2]), UP, deg, span=(s, e))

    def add(pid, name, note, objs, motions=(), world=(), **kw):
        obs = [*place(objs, AT), *world]
        cbm.swatch(obs, flat, m["print"])
        parts.append(op.Part(pid, name, obs, list(motions), note=note, **kw))

    def filled(name, fill, *args, **kw):
        k = kit()
        fill(k, *args, **kw)
        return k.make("bits_" + name, x)

    add("neighbours", "Device cabinet and network cabinet", "Every cabinet stands a step behind the one on its left, so that all the lamp panels can be seen from the front.",
        [], world=neighbours(m, arts), ao=(1024, 1024))  # fmt: skip
    joints = [
        shape.slab("joint", 552, 1716, 28.5, 30.5, z - 10, z + 10, m["dark"], 0) for z in (393, 1993)
    ]  # behind the gaps
    rest = [
        o
        for n in ("cap", "kick", "window_cap", "window_kick", "well", "plinth", "roof", "corner", "corner_shelf")
        for o in c[n]
    ]
    add("frame", "Frame", "Three bays: front boards and power supplies share the left one, processing nodes fill the other two.",
        [*rest, *joints, filled("frame", ins.frame)], ao=(1024, 1024))  # fmt: skip
    door_at = (0, lay.DOOR[1], 0)
    add(
        "door_power",
        "Louvred door",
        "A magnetic latch holds it. Behind it are the power supplies and the circuit breakers.",
        shape.door(m),
        [turn(1, door_at, 90)],
    )
    add(
        "cover_front",
        "Front cover",
        "It goes round the corner and slides sideways in one piece.",
        c["cover"],
        [mv(2, (640, 0, 0))],
        ao=(512, 512),
    )
    add("panel_left", "Narrow front panel", "Behind it are the upper levels of the two networks that join the processing nodes.", c["left_panel"],
        [turn(3, (40, 0, 0), -5, 0, 0.15), mv(3, (110, -10, 0), (0.15, 0.3)), mv(3, (0, -80, 0), (0.3, 0.45)), turn(3, (40, 0, 0), 5, 0.45, 0.6), mv(3, (1076, 0, 0), (0.45, 1))], ao=(256, 512))  # fmt: skip
    add("covers_clear", "Clear covers", "They keep the cooling air on its way between the boards.", clear_covers(m),
        [mv(4, (0, -190, 0), (0, 0.3)), mv(4, (1160, 0, 0), (0.3, 1))])  # fmt: skip
    for n, name, note in (
        (
            "dr9",
            "Upper data router boards",
            "Sixteen router boards and a buffer board. The data network carries messages from node to node.",
        ),
        (
            "cn10",
            "Control network boards",
            "This network joins all nodes in common work, such as sums over the whole machine.",
        ),
        (
            "dr8",
            "Lower data router boards",
            "A second set of router boards. Cables join these boards to the network cabinet.",
        ),
    ):
        add("boards_" + n, name, note, [filled(n, ins.front_cage, n, {"dr9": DR_SLOT, "cn10": CN_SLOT}.get(n))])

    def forward(n, s, e):
        """Out of its slot, then turned to show its parts beside the open bay."""
        q, sx = e - s, ins.slot(n)
        mid = ins.FRONT_Y + boards.SIZE[0] / 2
        return [
            mv(5, (0, -470, 0), (s, s + 0.45 * q)),
            turn(5, (sx, mid, 0), -90, s + 0.45 * q, s + 0.75 * q),
            mv(5, (790 - sx, 0, 0), (s + 0.6 * q, e)),
        ]

    add("board_dr", "Data router board", "Gold lids cover its two largest chips. A red lamp sits at the front edge.",
        [filled("dr", ins.board, ins.slot(DR_SLOT), ins.FRONT_Y, ins.FRONT_Z["dr9"], "dr", full=True)], forward(DR_SLOT, 0, 0.7))  # fmt: skip
    add("board_cn", "Control network board", "Rows of socketed chips and two long connectors to the backplane.",
        [filled("cn", ins.board, ins.slot(CN_SLOT), ins.FRONT_Y, ins.FRONT_Z["cn10"], "cn", full=True)], forward(CN_SLOT, 0.3, 1))  # fmt: skip
    for k, (n, name, way) in enumerate(
        (("louvre_b", "Outer louvred panel", 610), ("louvre_a", "Inner louvred panel", 1166))
    ):
        s = 0.35 * k
        add(n, name, "The cooling air leaves through these slats.", louvres[n] + c["rear_back"][2 - k : 3 - k],
            [mv(6, (0, 46 + 44 * k, 0), (s, s + 0.15)), mv(6, (way, 0, 0), (s + 0.15, s + 0.65))])  # fmt: skip
    add(
        "panel_skirt",
        "Rear skirt",
        "It covers the blowers.",
        c["rear_kick"],
        [mv(6, (0, 150, 0), (0.6, 0.75)), mv(6, (1166, 0, 0), (0.72, 1))],
    )
    for col, word in ((0, "inner"), (1, "outer")):
        k = kit()
        for row in range(4):
            ins.node_cage(k, col, row, PN_SLOT if (col, row) == (1, 1) else None)
        add(
            f"nodes_{word}",
            f"Processing nodes, {word} column",
            "Four backplanes, one above the other, each with eight modules of two boards.",
            [k.make("bits_nodes_" + word, x)],
        )
    sx, z = ins.pn_slots(1)[0][PN_SLOT], ins.PN_Z[1]
    add("module_pn", "Processing node module", "Each node is a computer of its own, with a SPARC processor, memory and a door to both networks.",
        [filled("pn", ins.node_module, sx, z, full=True)],
        [mv(7, (0, 520, 0), (0, 0.6)), turn(7, (sx, ins.REAR_Y - boards.SIZE[0] / 2, 0), -72, 0.55, 1)])  # fmt: skip
    add(
        "plenum",
        "Backplanes from the front",
        "The nodes plug in from the other side. The front cover closes this space, through which the air goes up.",
        [filled("plenum", ins.plenum)],
    )
    add(
        "blower_inner",
        "Inner blower",
        "Two blowers draw cool air from under the floor.",
        [filled("blower_a", ins.blower, 0)],
    )
    add(
        "blower_outer",
        "Outer blower",
        "It stands under the four backplanes of its column.",
        [filled("blower_b", ins.blower, 1)],
        [mv(8, (0, 430, 0), (0, 0.7))],
    )
    pull = 4
    bay = (
        power.frame(m)
        + power.breakers(m)
        + [o for n, zz in enumerate(power.SUPPLIES) for o in power.pair(m, arts["print"], zz, 1 if n == pull else None)]
    )
    add(
        "supplies",
        "Power supplies and breakers",
        "Eight pairs of supplies, a pair for every backplane, and a column of circuit breakers.",
        bay,
    )
    k = kit()
    zz = power.SUPPLIES[pull]
    k.block(power.SUPPLY_X[1] + 2, power.SUPPLY_X[0] - 1, power.Y - 250, power.Y + 4, zz - 64, zz + 64, "grey")
    add(
        "supply_out",
        "Power supply",
        "Every supply has its own fan.",
        [*power.pair(m, arts["print"], zz, 0), k.make("bits_supply", x)],
        [mv(8, (0, 330, 0), (0.3, 1))],
    )
    add(
        "panel_end",
        "End plate",
        "Only the last cabinet of a row has one.",
        c["tower"],
        [mv(9, (420, 0, 0), (0, 0.6))],
        ao=(256, 512),
    )
    leds = geo.join(
        [o for i in range(lay.COUNT) for o in lamps.sheets(m["clear"], arts["mask"], i)[: -1 if i == I else None]],
        "sheets",
    )
    add("lamp_panel", "Lamp panels", "Four boards with 512 red lamps each on every cabinet. A switch chooses patterns for display or shows the work of the nodes.",
        [], world=[lens_plate(m, I), leds])  # fmt: skip
    pane = lamps.sheets(m["clear"], arts["mask"], I)
    for o in pane[:-1]:
        op.bpy.data.objects.remove(o)
    add(
        "window",
        "Window of the lamp panel",
        "Dark clear plastic in front of the lamps.",
        [],
        [mv(9, (300, 0, 0), (0.4, 1))],
        world=pane[-1:],
    )
    tops = louvres["louvre_top"] + c["rear_back"][:1]
    parts[1].objs += place(tops, AT)
    return {
        "parts": parts,
        "steps": STEPS,
        "replaces": ["cabinets", "louvres", "power", "leds", "clear"],
        "at": (0, 0, 0),
    }
