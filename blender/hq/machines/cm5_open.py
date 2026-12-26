"""The CM-5 taken apart: the rightmost device cabinet, the other two stay shut. Order and the way the covers move follow the Field Service
Guide (sliding front cover, louvred door on its magnetic latch, sliding louvred panels); how far things travel is chosen here.
The lamp boards do not move: the hall lights copies of the closed model's lamps in their places."""

import commodore as cbm
import geo
import openable as op
import pipeline as pl
from machines import cm5_boards as boards
from machines import cm5_inpower as inpower
from machines import cm5_inside as ins
from machines import cm5_lamps as lamps
from machines import cm5_layout as lay
from machines import cm5_power as power
from machines import cm5_shape as shape
from machines import place
from machines.cm5_inkit import Kit

STEPS = ["Swing out the louvred door over the power supplies", "Slide the front cover to the right", "Take off the narrow front panel and the clear covers of the card cages",
         "Pull out four boards of the networks and turn them to show their parts", "Take off the end plate and the window of the lamp panel", "Slide away the two louvred panels at the rear and take off the skirt",
         "Pull out a processing node module and a control network module", "Part the two nodes of the module and lift out memory and processors", "Pull out a blower, a power supply and a pair of circuit breakers"]  # fmt: skip
I = lay.COUNT - 1
AT = lay.origin(I)
UP = (0, 0, 1)
PN_SLOT, PN_COL, PN_ROW = 2, 1, 1
SUPPLY_OUT, BREAKER_OUT = 4, 5
# the boards that stand in front of the machine in step 4: part, cage, slot, kind, x of the middle, name, note
SHOWN = (
    ("board_dr", "dr9", 12, "dr", 620, "Data router board", "Its two large chips with gold lids pass the messages of the nodes on. A red lamp sits at the front edge."),
    ("board_cn", "cn10", 5, "cn", 810, "Control network board", "The control network joins all nodes in common work, such as sums over the whole machine."),
    ("board_clkbuf", "cn10", 6, "clk", 1000, "Clock buffer board", "It sends the clock on to the other boards. Lamps, a switch and rows of labelled chips in brown sockets."),
    ("board_clkdn", "cn10", 11, "dn", 1190, "Clock and diagnostic network board", "Through the diagnostic network the machine finds a faulty chip without help from the nodes."),
)  # fmt: skip
SHOW_Y, SHOW_Z = -330, 1150  # middle of those boards in depth, and their lower edges
NODE_Y, NODE_X, NODE_Z = 1080, (1990, 2320), 1300  # the parted module behind the machine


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


def pn(k, x, z, fill):
    """Draw in the frame of a node board whose slot is at x."""
    old = k.stand(x, ins.REAR_Y, z, False)
    fill()
    k.m = old


def node_boards(kit, x, sx, z):
    """The module and what is lifted out of its second board: part, name, note, mesh, shift from the board's place in step 8."""
    out = []

    def add(pid, name, note, d, fill, shift):
        k = kit()
        pn(k, sx + d, z, lambda: fill(k))
        out.append((pid, name, note, k.make("bits_" + pid, x), shift))

    def whole(k):
        k.board("pn", 2, levers=0)

    def bare(k):
        k.board("pn", 2, levers=0, skip=("simms", "sparc", "vector", "ni", "router"))

    v = boards.SIZES["pn"][1]
    a, b = ins.HALF, -ins.HALF
    side = NODE_X[1] - NODE_X[0]
    k = kit()
    ins.module_levers(k, sx, z)
    out.append(("module_levers", "Levers of the module", "One pair at the top and one at the bottom hold both boards.", k.make("bits_module_levers", x), (0, 0, 0)))  # fmt: skip
    add("module_pn", "Processing node module", "Two boards, each a computer of its own: a SPARC processor, four vector units, 32 megabytes of memory and a door to the networks.", a, whole, (0, 0, 0))  # fmt: skip
    add("node_board_b", "Second node of the module", "The same board with its memory and its large chips lifted out of their sockets.", b, bare, (side, 0, 0))  # fmt: skip
    for i, u in enumerate(boards.SIMMS):

        def rows(k, u=u):
            for q in boards.SIMM_V:
                k.simm(u, v - q, 2.4)

        add(f"node_memory_{i + 1}", f"Memory modules, row {i + 1}", "Nine chips on each: eight modules hold 32 megabytes and the check bits that find and mend errors.", b, rows, ("simm", i))  # fmt: skip

    def sparc(k):
        for u, q, s, n in boards.SPARC:
            k.p_sparc(u, v - q, s, n, seat=False)

    add("node_sparc", "SPARC processor", "It runs the program of the node and hands the heavy arithmetic to the vector units.", b, sparc, (side - 78, 45, -392))  # fmt: skip
    for i, (u, q) in enumerate(boards.VECTOR):
        add(f"node_vector_{i + 1}", f"Vector units {2 * i} and {2 * i + 1}", "Two units share a chip. Each has a quarter of the memory of the node to itself.", b, lambda k, u=u, q=q: k.p_vector(u, v - q, seat=False), (side + 4, 45, (-384, -236)[i]))  # fmt: skip
    add("node_ni", "Network interface", "Every message of the node passes through this chip.", b, lambda k: k.p_ni(boards.NET["ni"][0], v - boards.NET["ni"][1], seat=False), (side - 64, 45, -347))  # fmt: skip
    add("node_router", "Data router chip", "The same chip as on the router boards: the first step of the network.", b, lambda k: k.p_router(boards.NET["dr"][0], v - boards.NET["dr"][1], seat=False), (side - 8, 45, -364))  # fmt: skip
    return out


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
        return Kit(art)

    def turn(step, at, deg, s=0, e=1):
        return op.hinge(step, (at[0] + AT[0], at[1] + AT[1], 0), UP, deg, span=(s, e))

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
    rest = [o for n in ("cap", "kick", "window_cap", "window_kick", "well", "plinth", "roof", "corner", "corner_shelf") for o in c[n]]  # fmt: skip
    rest += louvres["louvre_top"] + c["rear_back"][:1]
    add("frame", "Frame", "Three bays: front boards and power supplies share the left one, processing nodes fill the other two.",
        [*rest, *joints, filled("frame", ins.frame)], ao=(1024, 1024))  # fmt: skip

    # front
    add("door_power", "Louvred door", "A magnetic latch holds it. Behind it are the power supplies and the circuit breakers.",
        shape.door(m), [turn(1, (0, lay.DOOR[1]), 90)])  # fmt: skip
    add("cover_front", "Front cover", "It goes round the corner and slides sideways in one piece.", c["cover"], [mv(2, (1100, 0, 0))], ao=(512, 512))  # fmt: skip
    add("panel_left", "Narrow front panel", "Behind it are the upper levels of the two networks that join the processing nodes.", c["left_panel"],
        [turn(3, (40, 0), -5, 0, 0.12), mv(3, (110, -10, 0), (0.12, 0.24)), mv(3, (0, -100, 0), (0.24, 0.36)), turn(3, (40, 0), 5, 0.36, 0.45), mv(3, (1590, 0, 0), (0.45, 0.8))], ao=(256, 512))  # fmt: skip
    add("covers_clear", "Clear covers", "They keep the cooling air on its way between the boards.", ins.clear_covers(m),
        [mv(3, (0, -190, 0), (0.7, 0.82)), mv(3, (2180, 0, 0), (0.82, 1))])  # fmt: skip
    for n, name, note in (
        ("dr9", "Upper data router boards", "Sixteen router boards and a buffer board. The data network carries messages from node to node."),
        ("cn10", "Control network boards", "Boards of the control network, a clock buffer and a green board of the diagnostic network."),
        ("dr8", "Lower data router boards", "A second set of router boards. Cables join these boards to the network cabinet."),
    ):  # fmt: skip
        gone = [q[2] for q in SHOWN if q[1] == n]
        add("boards_" + n, name, note, [filled(n, ins.front_cage, n, gone)])
    add("cables_front", "Cables of the networks", "They run beside the card cages, the large bundle held by a white spiral.", [filled("cables_front", ins.channel)])  # fmt: skip
    mid = ins.FRONT_Y + boards.FRONT[0] / 2
    for i, (pid, cage, n, kind, to, name, note) in enumerate(reversed(SHOWN)):  # one after another, the rightmost first
        s, z = 0.25 * i, ins.FRONT_Z[cage]
        sx = ins.slot(n)
        add(pid, name, note, [filled(pid, ins.front_board, n, z, kind, 2)],
            [mv(4, (0, SHOW_Y - mid, 0), (s, s + 0.1)), turn(4, (sx, mid), -90, s + 0.1, s + 0.16), mv(4, (to - sx, 0, SHOW_Z - z), (s + 0.16, s + 0.25))])  # fmt: skip

    # end and rear
    add("panel_end", "End plate", "Only the last cabinet of a row has one.", c["tower"], [mv(5, (420, 0, 0), (0, 0.6))], ao=(256, 512))  # fmt: skip
    leds = geo.join([o for i in range(lay.COUNT) for o in lamps.sheets(m["clear"], arts["mask"], i)[: -1 if i == I else None]], "sheets")  # fmt: skip
    add("lamp_panel", "Lamp panels", "Four boards with 512 red lamps each on every cabinet. A switch chooses patterns for display or shows the work of the nodes.",
        [], world=[lens_plate(m, I), leds])  # fmt: skip
    pane = lamps.sheets(m["clear"], arts["mask"], I)
    for o in pane[:-1]:
        op.bpy.data.objects.remove(o)
    add("window", "Window of the lamp panel", "Dark clear plastic in front of the lamps.", [], [mv(5, (300, 0, 0), (0.4, 1))], world=pane[-1:])  # fmt: skip
    for k, (n, name) in enumerate((("louvre_b", "Outer louvred panel"), ("louvre_a", "Inner louvred panel"))):
        s = 0.3 * k
        add(n, name, "The cooling air leaves through these slats.", louvres[n] + c["rear_back"][2 - k : 3 - k],
            [mv(6, (0, 46 + 44 * k, 0), (s, s + 0.15)), mv(6, (1166, 0, 0), (s + 0.15, s + 0.65))])  # fmt: skip
    add("panel_skirt", "Rear skirt", "It covers the blowers.", c["rear_kick"], [mv(6, (0, 150, 0), (0.6, 0.75)), mv(6, (1166, 0, 0), (0.72, 1))])  # fmt: skip
    for col, word in ((0, "inner"), (1, "outer")):
        k = kit()
        for row in range(4):
            here = (col, row) == (PN_COL, PN_ROW)
            ins.node_cage(k, col, row, PN_SLOT if here else None, here)
        add(f"nodes_{word}", f"Processing nodes, {word} column", "Four backplanes, one above the other, each with eight modules of two nodes.", [k.make("bits_nodes_" + word, x)])  # fmt: skip
    slots, small = ins.pn_slots(PN_COL)
    sx, z = slots[PN_SLOT], ins.PN_Z[PN_ROW]
    mid = ins.REAR_Y - boards.SIZES["pn"][0] / 2
    for pid, name, note, ob, shift in node_boards(kit, x, sx, z):
        go = [mv(7, (0, NODE_Y - mid, 0), (0, 0.25)), turn(7, (sx, mid), -90, 0.25, 0.42), mv(7, (NODE_X[0] - sx, 0, NODE_Z - z), (0.42, 0.6))]  # fmt: skip
        if shift[0] == "simm":
            # a row of memory stands across the board: a quarter turn more and the side with five chips looks to the rear. The pivot is
            # the middle of the row as the first turn left it
            u, to, side = boards.SIMMS[shift[1]], 2497 - 34 * shift[1], NODE_X[1] - NODE_X[0]
            pivot = (ins.REAR_Y - u + AT[1], ins.HALF + 11 - sx - AT[0], 0)
            go += [mv(8, (side, 0, 0), (0, 0.4)), mv(8, (0, 80, 0), (0.4, 0.55)), mv(8, (to - NODE_X[1] - 140 + u, 0, 0), (0.55, 0.7)), op.hinge(8, pivot, UP, -90, span=(0.7, 0.8)), mv(8, (0, 0, -367), (0.8, 1))]  # fmt: skip
        elif any(shift):
            dx, dy, dz = shift
            side = NODE_X[1] - NODE_X[0]
            go += [mv(8, (side, 0, 0), (0, 0.4))]
            if dz:
                go += [mv(8, (0, dy, 0), (0.45, 0.6))]
                if pid == "node_ni":  # first, and round the vector units
                    go += [mv(8, (dx - side, 0, 0), (0.6, 0.68)), mv(8, (0, 0, dz), (0.68, 0.8))]
                else:
                    go += [mv(8, (dx - side, 0, dz), (0.8, 1))]
        add(pid, name, note, [ob], go)
    k = kit()
    ins.rear_board(k, small[1], z, "cnh", 2)
    add("node_cn", "Control network module of a node backplane", "Half as high as a node board, it stands in the middle of the eight modules.", [k.make("bits_node_cn", x)],
        [mv(7, (0, NODE_Y - mid, 0), (0.5, 0.65)), turn(7, (small[1], mid), -90, 0.65, 0.77), mv(7, (0, 0, 1020 - z), (0.77, 0.88)), mv(7, (NODE_X[0] - small[1], 0, 0), (0.88, 1))])  # fmt: skip
    add("plenum", "Backplanes from the front", "The nodes plug in from the other side. The front cover closes this space, through which the air goes up.", [filled("plenum", ins.plenum)])  # fmt: skip
    add("blower_inner", "Inner blower", "Two blowers draw cool air from under the floor.", [filled("blower_a", inpower.blower, 0)])  # fmt: skip
    add("blower_outer", "Outer blower", "It stands under the four backplanes of its column.", [filled("blower_b", inpower.blower, 1)], [mv(9, (0, 330, 0), (0, 0.7))])  # fmt: skip

    # power
    k = kit()
    for n, zz in enumerate(power.SUPPLIES):
        if n != SUPPLY_OUT:
            inpower.supply(k, zz)
        inpower.supply(k, zz, False)
    inpower.breakers(k, BREAKER_OUT)
    inpower.back(k, power.SUPPLIES[SUPPLY_OUT], power.BREAKERS[BREAKER_OUT])
    bay = power.frame(m)
    op.bpy.data.objects.remove(bay.pop(0))  # its back has no openings
    add("supplies", "Power supplies and breakers", "Eight pairs of supplies, a pair for every backplane, and a column of circuit breakers.", [*bay, k.make("bits_supplies", x)])  # fmt: skip
    add(
        "cables_power",
        "Leads of the power bay",
        "They join the breakers to the supplies.",
        [filled("cables_power", inpower.bay_wires)],
    )
    zz, k = power.SUPPLIES[SUPPLY_OUT], kit()
    inpower.supply(k, zz, True, True)
    mid, w = inpower.FACE - inpower.DEPTH / 2, sum(inpower.FIVE) / 2
    add("supply_out", "Power supply", "Every supply has its own fan. Copper bars at its back carry the current to a backplane.", [k.make("bits_supply", x)],
        [mv(9, (0, 410, 0), (0.4, 0.6)), turn(9, (w, mid), 155, 0.6, 0.8), mv(9, (-300 - w, 0, 1180 - zz), (0.8, 1))])  # fmt: skip
    zz, k = power.BREAKERS[BREAKER_OUT], kit()
    inpower.breaker(k, 147, zz, power.Y + 31, True)
    add("breaker_out", "Pair of circuit breakers", "Each guards one power supply.", [k.make("bits_breaker", x)],
        [mv(9, (0, 330, 0), (0, 0.18)), turn(9, (147, power.Y), 150, 0.18, 0.32), mv(9, (-300 - 147, 0, 1450 - zz), (0.32, 0.55))])  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["cabinets", "louvres", "power", "leds", "clear"], "at": (0, 0, 0)}  # fmt: skip
