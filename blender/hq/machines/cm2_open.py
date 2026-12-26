"""The CM-2 that comes apart. Front left tower: two doors slide aside, a processor board and the sequencer come out, side cover, top grating,
the sheet and the filter of the base. Then the grille with the control panel comes off, and the front right tower rolls out on its casters and
turns, so that its backplanes and cables show. The doors on slides and the towers that part are seen in photos; the order and the other ways
are ESTIMATES (cm2.sources.md, "Inside")."""

import commodore as cbm
import geo
import pipeline as pl
from machines import cm2_board as boards
from machines import cm2_inside as ins
from machines import cm2_layout as lay
from machines import cm2_panel as panel
from machines import cm2_rear as rear
from machines import cm2_shape as shape
from openable import Part, hinge, move, turn

STEPS = (
    "Unlock the upper door and slide it aside",
    "Slide the lower door aside",
    "Draw out a processor board",
    "Draw out the sequencer board",
    "Take off a side cover",
    "Lift the grating off the top",
    "Take the perforated sheet off the base",
    "Draw out the air filter",
    "Take away the grille with the control panel",
    "Roll the front right tower out and turn it round",
    "Lift a set of chips off the processor board",
    "Draw out the fan tray and stand it up",
)
A, B, C, E = (-1, -1), (1, -1), (-1, 1), (1, 1)
OUT = 13  # slot of the board that is drawn out
WINDOW = (64.0, 63.0, 55.0)  # black border of a door at the sides, below and above: ESTIMATE


def smoked_door(m, cube):
    """Door of the opened tower: smoked glass with a black border on its back."""
    (x0, x1), (z0, z1) = lay.DOOR, lay.CUBES[cube]
    side, low, high = WINDOW
    y = (lay.FACE - lay.THICK, lay.FACE)
    d = m["door"]
    bars = [
        shape.slab("door", A, (x0, x0 + side), y, (z0, z1), d),
        shape.slab("door", A, (x1 - side, x1), y, (z0, z1), d),
        shape.slab("door", A, (x0 + side, x1 - side), y, (z0, z0 + low), d),
        shape.slab("door", A, (x0 + side, x1 - side), y, (z1 - high, z1), d),
    ]
    f = []
    for s in (-1, 1):
        q = -lay.FACE + 0.1 if s < 0 else -lay.FACE + lay.THICK - 0.1
        a, b = -x1 + side, -x0 - side
        f.append(([(a, q, z0 + low), (b, q, z0 + low), (b, q, z1 - high), (a, q, z1 - high)], (0, s, 0)))
    return [*bars, shape.quads("pane", f, m["smoked"])]


def open_base(m, rect):
    """Base of the front left tower: a tray whose front sheet comes off."""
    x0, x1, y1, z0, z1 = lay.BASE
    b = m["cm2_black"]
    box = lambda x, y, z: shape.slab("tray", A, x, y, z, b)  # noqa: E731
    tray = [
        box((x0, x1), (2, y1), (z0, z0 + 4)),
        box((x0, x1), (2, y1), (z1 + 4, z1 + 8)),
        box((x0, x0 + 4), (2, y1), (z0 + 4, z1 + 4)),
        box((x1 - 4, x1), (2, y1), (z0 + 4, z1 + 4)),
        box((x0 + 4, x1 - 4), (216, 220), (z0 + 4, z1 + 4)),
    ]
    f, n = [], 6
    for i in range(n):
        p, q = (x0 + 14 + (x1 - x0 - 28) * j / n for j in (i, i + 1))
        for s in (-1, 1):
            y = -y1 - 3.5 if s < 0 else -y1 - 0.1
            f.append(([(-q, y, z0 + 14), (-p, y, z0 + 14), (-p, y, z1 - 8), (-q, y, z1 - 8)], (0, s, 0), rect))
    sheet = [
        shape.slab("sheet", A, (x0 + 1, x1 - 1), (y1 + 0.2, y1 + 3.4), (z0, z1 + 6), b),
        shape.quads("base_sheet", f, m["print"]),
    ]
    for x in (60, 530):
        for y in (60, 580):
            tray.append(geo.cylinder("caster", 11, 0, z0 + 1, "z", m["cm2_void"], (-x, -y), 8))
    return tray, sheet


def tower(m, t, rect):
    """A tower that stays shut."""
    out = []
    for cube in (0, 1):
        out += [*shape.frame(m, t, cube, hollow=True), shape.door(m, t, cube), shape.cover(m, t, cube)]
    return out + shape.base(m, t, rect) + shape.band(m, t, rect) + shape.grating(m, t)


def rolling(m, rect):
    """Shell of the front right tower: open to the middle of the machine, room for the supplies in its base."""
    x0, x1, y1, z0, z1 = lay.BASE
    out = []
    for cube in (0, 1):
        out += [*shape.frame(m, B, cube, hollow=True, back=False), shape.door(m, B, cube), shape.cover(m, B, cube)]
    out += shape.band(m, B, rect, back=False)
    for o in shape.base(m, B, rect):
        if o.name.split(".")[0] == "base":
            geo.bpy.data.objects.remove(o)
        else:
            out.append(o)
    out.append(shape.slab("tray", B, (x0, x1), (150, y1), (z0, z1 + 8), m["cm2_black"]))
    out.append(shape.slab("tray", B, (x0, x1), (4, 150), (z0, z0 + 4), m["cm2_black"]))
    out.append(shape.slab("tray", B, (x0, x1), (4, 150), (z1 + 5, z1 + 8), m["cm2_black"]))
    out.append(shape.slab("tray", B, (x1 - 4, x1), (4, 150), (z0 + 4, z1 + 5), m["cm2_black"]))
    out.append(shape.slab("tray", B, (x0, x0 + 4), (4, 150), (z0 + 4, z1 + 5), m["cm2_black"]))
    return out


CHIPS = (
    ("chip_fpu", "Floating point chip", (-628, 1512), "A Weitek 3132 under a gold lid. One serves 32 of the simple processors."),
    ("chip_link", "Floating point interface chip", (-580, 1512), "It passes numbers between the memory and the floating point chip."),
    ("chip_cm", "Processor chip", (-532, 1512), "A custom chip of Thinking Machines with sixteen processors and a router that links it to the others."),
    ("memory_card", "Memory card", (-436, 1512), "Memory for the processors, on a card that stands on the board."),
)  # fmt: skip


def face_front(step, slot, to):
    """Draw a board out, turn its parts to the front, then shift it by to[1] in height and until its rear edge stands at x = to[0]."""
    x = ins.slot_x(slot)
    way = [move(step, (0, -640, 0), (0, 0.35)), hinge(step, (x, -248, 0), (0, 0, 1), -90, (0.35, 0.62))]
    if to[1]:
        way.append(move(step, (0, 0, to[1]), (0.62, 0.82)))
    return [*way, move(step, (to[0] - x, 0, 0), (0.82 if to[1] else 0.62, 1))]


def lift(at, to, high):
    """Lift a part of the board `high` off it and up over its top edge; in the frame at rest, +x being out of its component side."""
    x, y, z = ins.slot_x(OUT), ins.FRONT + at[1], ins.MID - at[0]
    way = [move(11, (high, 0, 0), (0, 0.35)), move(11, (25 - high, to[0] - y, to[1] - z), (0.35, 0.8))]
    if to[0] == CHIPS[-1][2][0]:  # the card lies down with its chips to the viewer
        way.append(turn(11, (x + 8, y, z), ((0, 0, 1), 90), ((1, 0, 0), 90), span=(0.8, 1)))
    return way


def build(a, arts, m):
    x = pl.material("cm2_inside", "#ffffff", 0.5, tex=f"{a}/cm2_inside.png", shine=f"{a}/cm2_inside_shine.png")
    xb = pl.material("cm2_boards", "#ffffff", 0.5, tex=f"{a}/cm2_board.png", shine=f"{a}/cm2_board_shine.png")
    smoked = pl.material("cm2_smoked", "#220f11", 0.32)
    smoked.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.93
    smoked.blend_method = "BLEND"
    m["smoked"] = smoked
    uv, rects = arts["print"]["flat"], arts["print"]["xt"]
    perf = rects["perf"]
    w, h, mid = lay.CONTROL
    gaps = ((2, mid - h / 2, mid + h / 2), (1, lay.STOP[2] - lay.STOP[1] / 2, lay.STOP[2] + lay.STOP[1] / 2))
    control, lenses = panel.control(m, rects)
    tray, sheet = open_base(m, perf)
    left = [o for cube in (0, 1) for o in shape.frame(m, A, cube, hollow=True)]
    left += [*shape.band(m, A, perf), *tray, shape.cover(m, A, 0)]
    spine = shape.cross(m) + shape.channel_fins(m, 1) + shape.cap(m, 1) + shape.flank(m, -1) + shape.flank(m, 1)
    forward, right, about = 560, 480, (385, -375, 0)
    roll = [
        move(10, (0, -forward, 0), (0, 0.35)),
        move(10, (right, 0, 0), (0.35, 0.6)),
        hinge(10, about, (0, 0, 1), 160, (0.6, 1)),
    ]
    place, uc_place = (ins.stand(ins.kit(arts), n, 1).m for n in (OUT, ins.UC))
    # both boards end with their parts to the viewer, one over the other before the doors that were slid aside
    shown = -985 - 201
    board_way = face_front(3, OUT, (shown + 402, 0))
    uc_way = face_front(4, ins.UC, (shown + 402, -668))
    chips = boards.loose(arts, xb, place)
    chip_part = [
        Part(n, name, [chips[n]], lift(boards.lifted()[n], at, 120 - 25 * i), parent="board", note=note)
        for i, (n, name, at, note) in enumerate(CHIPS)
    ]
    fan_way = [
        move(12, (0, -640, 0), (0, 0.4)),
        move(12, (-690, 0, 0), (0.4, 0.65)),
        move(12, (0, 0, -56), (0.65, 0.75)),
        hinge(12, (-297, -622, 66), (1, 0, 0), 50, (0.75, 1)),
    ]
    side = "Smoked acrylic with a black border on its back. In front of the lamps it is clear enough to let them shine through."
    parts = [
        Part("frame", "Front left tower", left, ao=(1024, 1024), mates=("rear", "spine"), note="One of four towers of two cubes; a full machine has 65,536 processors, 8,192 in each cube."),
        Part("rear", "Rear towers", tower(m, C, perf) + tower(m, E, perf), ao=(2048, 2048), mates=("frame", "spine"), note="Their doors look to the rear, with lamps behind them as at the front."),
        Part("spine", "Channels between the towers", spine, ao=(1024, 1024), mates=("frame", "rear"), note="The four towers stand a hand's breadth apart; dark fins and sheets close the gaps."),
        Part("panel_door_upper", "Upper door", [*smoked_door(m, 1), ins.slide(arts, x, 1, True)], [move(1, (-575, 0, 0))], note=side),
        Part("panel_door_lower", "Lower door", [*smoked_door(m, 0), ins.slide(arts, x, 0, True)], [move(2, (-575, 0, 0))], note="It hangs on a telescopic slide and has a lock of its own."),
        Part("cage_upper", "Upper card cage", [ins.cage(arts, x, 1), ins.rack(arts, xb, 1, (OUT,)), ins.slide(arts, x, 1, False)], ao=(1024, 1024), mates=("frame",), note="Sixteen processor boards in two groups of eight, with room for the sequencer and two input and output boards between them."),
        Part("cage_lower", "Lower card cage", [ins.cage(arts, x, 0), ins.rack(arts, xb, 0), ins.slide(arts, x, 0, False)], ao=(1024, 1024), mates=("frame",), note="Each board has a row of 32 red lamps on its front edge, one for each processor chip."),
        Part("board", "Processor board", [boards.processor(arts, xb, place)], board_way, note="32 chips with 16 processors each, their memory on 16 standing cards, and 16 floating point chips with gold lids."),
        Part("board_uc", "Sequencer board", [boards.sequencer(arts, xb, uc_place)], uc_way, note="It sends the same instructions to all the processors of its section. The packs and memory cards at its front follow photos, the rest is an estimate."),
        *chip_part,
        Part("panel_cover", "Side cover", [shape.cover(m, A, 1)], [move(5, (-330, 0, 0))], note="The side covers are plain: only the front and the rear have lamps."),
        Part("panel_top", "Top grating", shape.grating(m, A), [move(6, (0, 0, 260))], note="Air that the fans in the base blow up past the boards leaves here."),
        Part("panel_base", "Perforated sheet", sheet, [move(7, (0, -640, 0))], note="Cool air comes in through the holes."),
        Part("filter", "Air filter", [ins.air_filter(arts, x)], [move(8, (0, -420, 0))], note="Drawn after the maker's cross section."),
        Part("fans", "Fans", [rear.fans(arts, x)], fan_way, note="After the maker's cross section: they blow the air up through both cubes. Their number across is an estimate."),
        Part("panel_grille", "Channel grille", shape.channel_fins(m, -1, gaps) + shape.cap(m, -1), [move(9, (0, -470, 0))], note="Upright fins in the channel between the towers."),
        Part("control", "Control panel", control + [*lenses.values()], parent="panel_grille", note="A switch with a red lamp for the power of each tower, marked with the Greek letters alpha to delta."),
        Part("stop", "STOP button", panel.stop(m, rects), parent="panel_grille", note="A black button in a square well of its plate, under the control panel."),
        Part("tower_right", "Front right tower", rolling(m, perf), roll, ao=(1024, 1024), note="Each tower stands on casters on a base of its own."),
        Part("tops_right", "Grating of the right tower", shape.grating(m, B), parent="tower_right", note="Square cells, as on every tower."),
        Part("uprights", "Rack uprights", [rear.rails(arts, x)], parent="tower_right", note="Where two towers meet, the frame is open."),
        Part("backplane_upper", "Upper backplane", [rear.backplane(arts, x, 1)], parent="tower_right", note="The rear of the card cage: every board plugs in from the other side."),
        Part("backplane_lower", "Lower backplane", [rear.backplane(arts, x, 0)], parent="tower_right", note="Each cube has a backplane of its own."),
        Part("cables_round", "Round cables", [rear.round_cables(arts, x)], parent="tower_right", note="The processor chips are joined as a hypercube; cables carry its links from backplane to backplane."),
        Part("cables_flat", "Flat cables", [rear.ribbons(arts, x)], parent="tower_right", note="They join the upper and the lower backplane, too."),
        Part("straps", "Woven cables", [rear.woven(arts, x)], parent="tower_right", note="Seen in a photo: woven leads of many thin wires with wide black plugs, some of them running over the distribution box."),
        Part("power_box", "Power distribution box", [rear.power_box(arts, x)], parent="tower_right", note="With a breaker for every branch."),
        Part("supplies", "Power supplies", [rear.supplies(arts, x)], parent="tower_right", note="Two pairs in the rear of each base, after the maker's cross section. Terminals and bus bars are an estimate."),
    ]  # fmt: skip
    for p in parts:
        cbm.swatch(p.objs, uv, m["print"])
    return {
        "parts": parts,
        "steps": STEPS,
        "replaces": ["case", "fins", "tops", "panel", "clear"],
        "at": (0, 0, 0),
    }
