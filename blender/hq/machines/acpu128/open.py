"""The АЦПУ-128 taken apart as far as a source goes: the lid, the print unit and the paper. The lower cabinet stays shut, for no source shows what is in it.

The photo has the lid up on its rods. The order of the rest, the drum, the ribbon's way and the hammers are an ESTIMATE. The parts hang over the cabinet
in two columns, so that the machine takes no more floor than when it is closed.
"""

import openable as op
from machines.acpu128 import layout as lay
from machines.acpu128 import mech
from machines.vt100.open import take

STEPS = (
    "Raise the lid off its rods",
    "Fold the two paper flaps aside",
    "Take off the cover of the print unit",
    "Lift off the bar over the paper",
    "Lift out the type drum",
    "Lift out the ribbon with its two rolls",
    "Draw the paper out",
    "Lift out the hammers",
)
LEFT, RIGHT = -355, 500  # how far the two columns stand from the unit


def path(step, up, x, first=None, lean=0):
    """Up into free air, sideways, and to the height where the part stays."""
    first = up if first is None else first
    out = [op.move(step, (0, lean, first), (0, 0.55)), op.move(step, (x, -lean, 0), (0.55, 0.85))]
    return out if first == up else [*out, op.move(step, (0, 0, up - first), (0.85, 1))]


def open_kit(a, arts):
    from machines.acpu128 import model as acpu128

    got, hinges = acpu128.closed(a, arts)
    cabinet, unit, door = got["cabinet"], got["print_unit"], got["front_door"]
    lid = take(cabinet, "lid", "lid_rod", "lid_badge")
    cover = take(unit, "unit_cover", "cover_knob")
    ribbon, drum = take(unit, "bits_ribbon"), take(unit, "bits_drum", "drum_face")
    hammers, bar, web = take(unit, "bits_hammers"), take(unit, "bits_bar"), take(unit, "web")
    for o in hammers:  # end for end, so that their lead hangs free in the empty unit and not through its right side plate
        for v in o.data.vertices:
            v.co.x = 2 * lay.MID - v.co.x
        o.data.flip_normals()
    left, right = take(unit, "tractor_flap"), []
    left, right = left[:1], left[1:]
    P = op.Part

    def flap(side):
        c = hinges[side]
        return [op.hinge(2, c["at"], c["open"]["axis"], c["open"]["deg"], (0, 0.5) if side == "l" else (0.5, 1))]

    parts = [
        P("cabinet_base", "Cabinet", cabinet, ao=(2048, 2048),
          note="Grey-green hammered paint. On the plate at the right are mains, motor, paper feed and mode, and lamps for power, ready and torn paper."),
        P("unit_frame", "Frame of the print unit", unit, ao=(1024, 1024), mates=("cabinet_base",),
          note="Two thick side plates on bolted feet, the shafts that pull the paper by its holes, and the belt to the ribbon."),
        P("panel_door", "Lower door with the basket", door, ao=(1024, 1024), mates=("cabinet_base",),
          note="The printed sheets fold themselves into the wire basket. The door stays shut here: no source shows what is behind it."),
        P("paper", "Printed paper", got["paper"], note="420 mm wide by our estimate, with a row of holes along each edge. It hangs down into the basket."),
        P("cable_leads", "Leads", got["cables"], note="No photo shows the rear, so the leads are our estimate."),
        P("panel_lid", "Lid", lid, path(1, 745, 455), ao=(1024, 1024), note="It goes straight up on two rods and keeps most of the noise in. The rods are our estimate."),
        P("flap_l", "Left paper flap", left, flap("l"), note="It holds the edge of the paper on the pins."),
        P("flap_r", "Right paper flap", right, flap("r"), note="It holds the edge of the paper on the pins."),
        P("unit_cover", "Cover of the print unit", cover, path(3, 730, LEFT, 288), ao=(512, 512), note="Bent sheet over the drum and the ribbon, held by two black knobs."),
        P("bar", "Bar over the paper", bar, [op.move(4, (0, 0, 22), (0, 0.08)), op.move(4, (0, -25, 0), (0.08, 0.15)), op.move(4, (0, 0, 290), (0.15, 0.5)), op.move(4, (LEFT, 25, 0), (0.5, 0.8)), op.move(4, (0, 0, 479), (0.8, 1))], note="Two knurled sleeves on it press the edges of the paper."),
        P("drum", "Type drum", drum, path(5, 525, LEFT, 205, -60), ao=(512, 512),
          note="Every one of its 128 rings carries the whole set of characters. It never stops: a hammer strikes when the right one passes. Its size is our estimate."),
        P("ribbon", "Ribbon", ribbon, path(6, 365, RIGHT), note="As wide as the page. It runs between the drum and the paper. The upper roll is our estimate."),
        P("paper_web", "Paper inside the machine", web, path(7, 404, LEFT), note="It comes up from the lower cabinet, passes the drum and leaves over the edge into the basket. Its way inside is our estimate."),
        P("hammers", "Hammers", hammers, path(8, 185, RIGHT), note="One for each of the 128 places in a line, with a magnet each. Their form is our estimate."),
    ]  # fmt: skip
    x = lay.MID - 236
    lead = {"wires": ["#b0302a", "#d2b232", "#3a6a44", "#e2e0d8", "#2c4a96", "#1d1d1f"], "r": 1.0}
    cables = [{**lead, "a": op.end("hammers", (x, -20, 960), (0, 0, -1), (3, 0, 0)), "b": op.end("unit_frame", (mech.U0 + 20, 20, 900), (1, 0, 0), (0, 3, 0))}]
    return {"parts": parts, "steps": STEPS, "replaces": ["cabinet", "print_unit", "front_door", "paper", "cables"], "at": (0, 0, 0), "cables": cables}
