"""The display console of the CDC 6600 opened: housing, high voltage, supplies, preamplifier, deflection amplifier and the two tubes.

Desk, bezel, housing, keys and pictures are the closed model's own objects. What each part was drawn from: sources.md, "Inside".
The space under the desk (blower, 20 V supplies, converters) was photographed only in a later desk of another shape, so its doors stay shut."""

import math

import bits
import geo
import openable as op
import pipeline as pl
from machines.cdc6600 import console as con
from machines.cdc6600 import console_inside as ci
from machines.cdc6600 import layout as lay
from machines import place

STEPS = (
    "Take off the housing",
    "Slide out the high-voltage divider and the 22 kV supply",
    "Lift off the focus amplifier",
    "Slide out the 2000 volt supply and the preamplifier",
    "Pull three cards out of the preamplifier",
    "Lift out the deflection amplifier",
    "Draw back the two picture tubes with their shields",
    "Slide the shield off one tube",
)
CARDS, PULLED = 11, (3, 6, 8)
LEAN = math.radians(con.TILT - con.PANEL[2])  # the tubes look up a little


def back(mm):
    """`mm` along the axis of the tubes, toward the rear."""
    return (0, mm * math.cos(LEAN), -mm * math.sin(LEAN))


def kit(a, arts):
    from machines.cdc6600 import model as cdc6600

    built = cdc6600.build(a, arts)
    built["groups"]["screen"] = [built["glass"]]
    shut = op.closed(built, "console", "keyboard", "screen")
    printed = geo.bpy.data.materials["cd_print"]
    for node in printed.node_tree.nodes:
        if node.type == "TEX_IMAGE" and node.image.name.startswith("cdc6600_print"):
            node.image = pl.image(f"{a}/cdc6600_open_print.png")
    mi = pl.material(
        "cd_inside", "#ffffff", 0.5, tex=f"{a}/cdc6600_console_inside.png", shine=f"{a}/cdc6600_console_shine.png"
    )

    def draw(name, fn, *args, panel=False):
        k = bits.Kit(arts["in_uv"], arts["in_rects"])
        fn(k, *args)
        obs = [k.make(f"bits_{name}", mi)]
        return place(con.on_panel(obs) if panel else obs, (0, lay.CONSOLE_Y, 0))

    covers = [o for o in shut["console"] if o.name.split(".")[0] == "cover"][:4]  # sides, top, back; the floor stays
    covers += [o for o in shut["console"] if o.name.split(".")[0] == "lock"]
    desk = [o for o in shut["console"] if o not in covers] + shut["panel_rear_left"] + shut["panel_rear_right"]
    P, move = op.Part, op.move
    z = con.HOOD[3]
    parts = [
        P("desk", "Desk and bezel", desk, ao=(1024, 1024), note="A sunken keyboard and two round tubes, and hardly a switch: programs in the computer drew every letter."),
        P("keys", "Keyboard", shut["keyboard"], ao=(512, 512), note="The keyboard is all the operator had: its codes went straight to a peripheral processor."),
        P("housing", "Housing", covers, [move(1, (0, 120, 0), (0, 0.25)), move(1, (0, 0, 830), (0.25, 1))], ao=(512, 512), note="Sheet steel. The bezel stays on the desk."),
        P("divider", "High-voltage divider", draw("divider", ci.divider), [move(2, (330, 0, 0), (0, 0.7))], ao=(512, 512),
          note="Divides the high voltage down for the electrodes of the tubes. The two large boxes on top are capacitors."),
        P("focus", "Focus and astigmatism amplifier", draw("focus", ci.focus), [move(3, (0, 0, 150))], parent="divider", note="Keeps the spot small and round wherever it stands. It sits under a perforated cover."),
        P("supply_22kv", "22 kV power supply", draw("supply22", ci.supply22), [move(2, (0, 330, 0), (0.3, 1))], ao=(256, 256), note="Pulls the electrons to the face of both tubes."),
        P("supply_2kv", "2000 volt power supply", draw("supply2", ci.supply2), [move(4, (-300, 0, 0), (0, 0.8))], ao=(512, 512), note="Capacitors, transformers and chokes stand on the inner side of the plate, the wiring faces out."),
        P("preamplifier", "Analog preamplifier", draw("cards_box", ci.cards_box), [move(4, (-300, 0, 0), (0.2, 1))], ao=(256, 256), note="Raises the position signals that steer the beams. Eleven cards."),
    ]  # fmt: skip
    rest = [draw(f"card{i}", ci.card, i)[0] for i in range(CARDS) if i not in PULLED]
    parts.append(
        P(
            "cards",
            "Preamplifier cards",
            rest,
            parent="preamplifier",
            note="Only their front edges are known from photos.",
        )
    )
    for n, i in enumerate(PULLED):
        parts.append(
            P(
                f"card_{n + 1}",
                f"Preamplifier card {i + 1}",
                draw(f"card{i}", ci.card, i),
                [move(5, (-(75 + 25 * n), 0, 0), (0.15 * n, 0.7 + 0.15 * n))],
                parent="preamplifier",
                note="One of the eleven cards of the analog preamplifier. Its face is an estimate.",
            )
        )
    parts += [
        P("deflection", "Deflection amplifier", draw("deflection", ci.deflection), [move(6, (0, 0, 430))], ao=(384, 384), note="Drives the plates in the necks of both tubes, which bend the beams. It stands between the necks."),
        P("tubes", "Picture tubes", draw("tubes", lambda k: [ci.tube(k, s * con.TUBE_X, z) for s in (-1, 1)], panel=True), [move(7, back(640))], ao=(512, 512),
          note="Two 12 inch cathode ray tubes. Each letter is drawn as a row of dots, and the program must draw it again before it fades."),
        P("screen", "Pictures", shut["screen"], parent="tubes", note="Drawn for this model after the operator's displays."),
        P("shield_left", "Shield of the left tube", draw("shield_l", ci.shield, -con.TUBE_X, z, panel=True), parent="tubes", ao=(256, 256), note="Keeps stray magnetic fields away from the beam."),
        P("shield_right", "Shield of the right tube", draw("shield_r", ci.shield, con.TUBE_X, z, panel=True), [move(8, back(600))], parent="tubes", ao=(256, 256), note="It slides off over the neck once the clamp there is loose."),
    ]  # fmt: skip
    y = lay.CONSOLE_Y
    cables = []
    for node, at, d, base, wires, r in (
        ("divider", (400, 1048, 800), (0, 1, 0), (330, 1050, 782), ["#cecbb8", "#a02824", "#232427", "#ceb230"], 1.8), ("supply_2kv", (-470, 1118, 800), (0, 1, 0), (-380, 1130, 782), ["#cecbb8", "#cecbb8", "#a02824", "#232427"], 1.8),
        ("supply_22kv", (360, 1080, 800), (-1, 0, 0), (300, 1120, 782), ["#e6e4dc"], 4.0),
    ):  # fmt: skip
        one = op.end("desk", (base[0], base[1] + y, base[2]), (0, 0, 1), (6, 0, 0))
        cables.append({"wires": wires, "r": r, "a": one, "b": op.end(node, (at[0], at[1] + y, at[2]), d, (0, 0, 6))})
    return {"parts": parts, "steps": STEPS, "replaces": ["console", "keyboard"], "cables": cables, "at": (0, 0, 0)}
