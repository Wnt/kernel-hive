"""How the exhibit comes apart: the two wings of the cabinet turn out like the covers of a book, the right wing loses its sheets, three
cards leave the core, the tape unit's glass door opens and a reel comes off. The console stays closed: no picture shows its inside.
The outside is that of the closed model; the insides are in elea9003_inside.py. Sources: elea9003.sources.md, "Inside"."""

import geo
import openable as op
import pipeline as pl
from machines import elea9003_cabinet as cabinet
from machines import elea9003_inside as inn
from machines import elea9003_inside_layout as lay
from machines import elea9003_layout as out
from machines import elea9003_tape as tape
from machines import place

try:
    import bpy
except ImportError:
    bpy = None

STEPS = (
    "Turn out the left wing",
    "Turn out the right wing",
    "Take the sheets off the right wing",
    "Slide three cards out of the core",
    "Turn one card to see its parts",
    "Open the glass door of the tape unit",
    "Take the upper reel off its hub",
)
SWING = 75  # degrees; the brochure's plan goes on to 90
CORE_AT = -cabinet.CORE + lay.RECESS  # x of the frames in the core
WING_AT = cabinet.CORE + 1 + lay.RECESS  # and in the wings, left or right of the middle


def world(x, y, z):
    return tuple(a + b for a, b in zip((x, y, z), out.SHIFT, strict=True))


def middle(ob):
    """Middle of its box, from the vertices: the object's own box is stale after a change to the mesh."""
    v = [v.co for v in ob.data.vertices]
    return geo.Vector([(min(c[i] for c in v) + max(c[i] for c in v)) / 2 for i in range(3)])


def sort(objs, test):
    """(those that pass, the others)"""
    yes = [o for o in objs if test(o)]
    return yes, [o for o in objs if o not in yes]


def base(ob):
    return ob.name.split(".")[0]


def hooks(k):
    """The two white hooks at the free end of a wing, and what they grip (brochure sheet 32)."""
    for z in (1395, 430):
        inn.bar(k, 54, 66, -lay.RECESS - 30, -lay.RECESS + 6, z, z + 8, "hook")
        inn.bar(k, 33, 66, -lay.RECESS + 2, -lay.RECESS + 8, z - 12, z + 8, "hook")  # its arm, on the end post
        inn.bar(k, 54, 66, -lay.RECESS - 30, -lay.RECESS - 23, z - 14, z, "hook")


def open_kit(a, arts, build):
    kit = build(a, arts, "elea9003_panel_s")
    got = op.closed({**kit, "glass": None}, "console", "caps", "typewriter", "tape", "cabinet")
    mat = pl.material("el_inside", "#ffffff", 0.92, tex=f"{a}/elea9003_inside.png")
    left, right = lay.Module("r"), lay.Module("l")  # the core's module is the same as the right wing's
    y0, y1 = cabinet.Y0, cabinet.Y1
    spots = {
        "left": (world(-WING_AT, y0, 0), 90),
        "core": (world(CORE_AT, y1, 0), -90),
        "right": (world(WING_AT, y1, 0), -90),
    }
    w_core, w_wing = cabinet.CORE * 2 - lay.RECESS, out.WING - lay.RECESS

    def make(name, body, *draw):
        return [inn.make(name, arts, mat, *spots[body], *draw)]

    skip = lay.GAP | {(*lay.BLOCK, "all")} | {(c, r, n) for c, r, n, _ in lay.PULLED.values()}
    base_core = lay.GAP
    core = make(
        "core_frame", "core", lambda k: inn.rails(k, right, False, w_core), lambda k: inn.bay(k, right, w_core, "fb", 1)
    )
    core_cards = make(
        "core_cards",
        "core",
        lambda k: inn.cards(k, right, skip, 3),
        lambda k: inn.back(k, right, base_core),
        lambda k: inn.grey_block(k, right),
        numbers,
    )
    core_wires = make(
        "core_wires",
        "core",
        lambda k: inn.wiring(k, right, base_core, 5, True),
        lambda k: inn.terminal_strip(k, right),
        lambda k: inn.lacing(k, right),
    )

    def rest(name):
        c, r, n, _ = lay.PULLED[name]
        return lay.slot(right.column(c)[1], n), lay.opening(r)[0] + 0.5

    def one(name, kind):
        return make(name, "core", lambda k: inn.card(k, *rest(name), kind))

    P, move, hinge = op.Part, op.move, op.hinge
    pin = {s: world(q * (cabinet.CORE + 1), y1, 900) for s, q in (("left", -1), ("right", 1))}
    sheets, wing_r = sort(got["panel_wing_right"], lambda o: base(o) in ("wing", "edge"))
    ends, wing_r = sort(wing_r, lambda o: base(o) in ("wing_end", "tongue") and middle(o).y < world(0, y0 + 100, 0)[1])

    def away(name):  # out of the core's left side
        return (-lay.PULLED[name][3], 0, 0)

    u, _ = rest("card_shown")
    turn_at = world(CORE_AT + 4 + lay.CARD[1] / 2, y1 - u, 1200)
    # the tape unit: its front looks along +x of the exhibit
    rx, ry, rz = world(*tape.at(0, tape.DECK - 25, tape.REELS[0][1]))

    def on_reel(o):
        c = middle(o)
        return abs(c.z - rz) < 6 and abs(c.y - ry) < 6

    knob, unit = sort(got["tape"], lambda o: base(o) in ("hub", "hubknob") and on_reel(o))
    reel, unit = sort(unit, lambda o: base(o) in ("flange", "pack", "reelface") and on_reel(o))
    leader, unit = sort(unit, lambda o: base(o) == "ribbon" and middle(o).z > 1100)
    aside = tape.at(-10, 0, 0)[1] - tape.at(0, 0, 0)[1]
    for v in leader[0].data.vertices:  # the tape ends at the edge of the head cover, so that it can leave with its reel
        if v.co.z < 1180:  # and clear of the roller it runs over
            v.co.z = max(v.co.z + 5, 1127)
            v.co.y += aside
    pane = place(tape.placed([tape.pane(bpy.data.materials["el_clear"])]), out.SHIFT)
    console = [
        o
        for n in ("console", "caps", "panel_face", "panel_caps_face", "panel_keys", "panel_caps_keys", "panel_lower")
        for o in got[n]
    ]
    parts = [
        P("console", "Console", console, ao=(1024, 1024), note="The operator's panel and desk keyboard. Its own frames of cards open to the rear, where the cabinet stands against it."),
        P("typewriter", "Teleprinter", got["typewriter"], ao=(512, 512), note="Made by Olivetti, most likely a T2: the type is not proven."),
        P("core", "Fixed middle cabinet", got["cabinet"], ao=(1024, 1024), note="It carries the post of the overhead cable duct. Olivetti called the three bodies together a terna."),
        P("core_frame", "Frame and hinge bay of the middle cabinet", core, parent="core", note="The metal round the two columns of card frames, with the bay where a wing is hinged."),
        P("core_cards", "Cards of the middle cabinet", core_cards, parent="core", note="Rows of 23 cards in a green and a yellow frame. One yellow frame is missing, and a grey block stands in the first green row, as in the machine at Bibbiena."),
        P("core_wiring", "Wiring side of the middle cabinet", core_wires, parent="core", note="Each blue connector belongs to one card. The voltages come down the row of screw terminals in the middle."),
        P("panel_wing_left", "Left wing", got["panel_wing_left"], [hinge(1, pin["left"], (0, 0, 1), -SWING)], ao=(1024, 1024), note="It turns on the rear corner of the middle cabinet, like the cover of a book."),
        P("wing_left_cards", "Cards of the left wing", make("left", "left", lambda k: inn.rails(k, left, True, w_wing), lambda k: inn.bay(k, left, w_wing, "f", 2), lambda k: inn.cards(k, left, set(), 8), lambda k: inn.back(k, left, set()), hooks), parent="panel_wing_left", note="Seven rows of 23 cards in each column."),
        P("panel_wing_right", "Right wing", wing_r, [hinge(2, pin["right"], (0, 0, 1), SWING)], ao=(1024, 1024), note="It turns on the other rear corner of the middle cabinet."),
        P("wing_right_cards", "Cards of the right wing", make("right", "right", lambda k: inn.rails(k, right, True, w_wing), lambda k: inn.bay(k, right, w_wing, "fb", 2), lambda k: inn.cards(k, right, set(), 12), lambda k: inn.back(k, right, set()), hooks_l), parent="panel_wing_right", note="Seven rows of 23 cards in each column. That the cards face this way is an estimate."),
        P("wing_right_wiring", "Wiring side of the right wing", make("right_wires", "right", lambda k: inn.wiring(k, right, set(), 9, False), lambda k: inn.terminal_strip(k, right), lambda k: inn.lacing(k, right)), parent="panel_wing_right", note="Behind the outer sheet the connectors of all cards are joined by hand."),
        P("panel_sheet", "Outer sheet of the right wing", sheets, [move(3, (90, 0, 0), (0, 0.2)), move(3, (0, -1330, 0), (0.2, 1))], "panel_wing_right", ao=(512, 512), note="Aluminium, anodised silver."),
        P("panel_end", "End sheet of the right wing", ends, [move(3, (0, -360, 0), (0.1, 1))], "panel_wing_right", note="Closes the end of the wing."),
        P("card_shown", "Card with two equal circuits", make("shown", "core", lambda k: inn.shown(k, *rest("card_shown"))), [move(4, away("card_shown")), hinge(5, turn_at, (0, 0, 1), 72)],
          note="Transistors, resistors, capacitors and diodes on a brown laminate, the same circuit twice side by side."),
        P("card_two", "Second card", one("card_two", "o"), [move(4, away("card_two"), (0.15, 0.9))], note="One of the cards of the middle cabinet."),
        P("card_three", "Third card", one("card_three", "b"), [move(4, away("card_three"), (0.3, 1))], note="One of the cards of the middle cabinet."),
        P("tape_unit", "Magnetic tape unit", unit, ao=(1024, 1024), note="It reads and writes magnetic tape on two reels. Its rear and depth are an estimate."),
        P("panel_tapedoor", "Glass door of the tape unit", got["panel_tape_door"], [hinge(6, world(*tape.at(-tape.G, tape.F, 1100)), (0, 0, 1), -105)], note="It covers the reels and the path of the tape. How far it opens is an estimate."),
        P("tape_pane", "Pane", pane, parent="panel_tapedoor", note="The glass of the door."),
        P("reel_knob", "Hub knob", knob, [move(7, (520, 0, 0), (0, 0.7))], note="It holds the reel on its axle."),
        P("reel", "Upper tape reel", reel + leader, [move(7, (300, 0, 0), (0.3, 1))], note="Magnetic tape on an aluminium reel."),
    ]  # fmt: skip
    mid = sum(right.bay) / 2
    cables = []
    for q, wing in ((-1, "wing_left_cards"), (1, "wing_right_cards")):
        inner, outer = CORE_AT + (78 if q < 0 else 102), q * (WING_AT + 78)
        thin = ((3, 1118, 1050, 130), (3, 805, 715, 130))
        for (n, za, zb, reach), r, dy, gap, colour in (
            *((h, 8, 0, inn.STEP, "#a81414") for h in inn.HOSES),
            *((h, 3, -38, 14, "#c9b45a") for h in thin),
        ):
            cables.append({"wires": [colour] * n, "r": r, "reach": [reach, reach],
                           "a": op.end("core_frame", world(inner, y1 - mid + dy, za), (q, 0, -0.5), (0, 0, gap)),
                           "b": op.end(wing, world(outer, y1 - mid + dy, zb), (-q, 0, -0.5), (0, 0, gap))})  # fmt: skip
    return {
        "parts": parts,
        "steps": STEPS,
        "replaces": ["console", "caps", "typewriter", "tape", "cabinet"],
        "cables": cables,
        "at": (0, 0, 0),
    }


def numbers(k):
    """The white strip with the numbers 1 to 19 under the third green row (domus-8)."""
    m = lay.Module("l")
    _, xo = m.column("g")
    z = lay.TOP - lay.ROW * 3
    inn.bar(k, xo, xo + 19 * lay.PITCH, -2.4, -0.1, z - 4.5, z + 4.5, "white", "bf")
    inn.front(k, xo, xo + 19 * lay.PITCH, z - 4.5, z + 4.5, -2.4, "numbers")


def hooks_l(k):
    """The same hooks where the free end is at the right."""
    for z in (1395, 430):
        inn.bar(k, lay.LONG - 66, lay.LONG - 54, -lay.RECESS - 30, -lay.RECESS + 6, z, z + 8, "hook")
        inn.bar(k, lay.LONG - 66, lay.LONG - 33, -lay.RECESS + 2, -lay.RECESS + 8, z - 12, z + 8, "hook")
        inn.bar(k, lay.LONG - 66, lay.LONG - 54, -lay.RECESS - 30, -lay.RECESS - 23, z - 14, z, "hook")
