"""The Consul 254 as separate parts. The hood comes off in one piece and lies upside down beside the machine in the photo; the rest of the order is an ESTIMATE."""

import openable as op
from machines.consul254 import inside
from machines.consul254 import mech
from machines.vt100.open import share, take

STEPS = (
    "Draw the sheet out of the platen",
    "Lift the hood off",
    "Take out the ribbon with its two spools",
    "Lift the carriage off its rails",
    "Lift the keyboard out of the case",
    "Lift out the type basket",
    "Lift out the motor, the power roller and the magnets",
)


def open_art(a):
    return {}


def path(step, up, side, down, lean=0):
    """Up (and `lean` mm to the rear), sideways through free air, down to the table."""
    side = (side[0], side[1] - lean, 0)
    return [op.move(step, (0, lean, up), (0, 0.4)), op.move(step, side, (0.4, 0.75)), op.move(step, (0, 0, -down - up), (0.75, 1))]


def open_kit(a, arts):
    from machines.consul254 import model as consul254

    got = consul254.closed(a, arts)
    body, keyboard, carriage = got["machine_body"], got["keyboard"], got["carriage"]
    m = {}
    for o in [*body, *keyboard, *carriage]:
        for q in o.data.materials:
            if q:
                m.setdefault(q.name.split(".")[0], q)
    hood = take(body, "hood", "hood_letter")
    basket, ribbon, rear = take(body, "bits_basket"), take(body, "bits_ribbon"), take(body, "rear_unit")
    bail = take(carriage, "bail_bar", "d_bail", "bail_roller", "bail_tear", "bail_arm")
    release = take(carriage, "release")
    new = {"frame": inside.frame(m, arts), "motor": inside.motor(m, arts), "roller": inside.roller(m, arts), "magnets": inside.magnets(m, arts), "contacts": inside.contacts(m, arts)}
    share([*body, *keyboard, *carriage], [o for v in new.values() for o in v])
    P = op.Part
    guess = "Its form is our estimate."
    py, pz = mech.PIVOT
    parts = [
        P("base", "Lower case", [*body, *new["frame"]], ao=(2048, 2048), mates=("rear_unit",),
          note="Blue hammered paint over a sheet of dull black. The side plates inside are our estimate."),
        P("cable_leads", "Leads", got["cables"], note="Two black leads with 26-pole plugs carry the keys and the types, the grey one brings the mains."),
        P("paper", "Sheet of paper", got["paper"], path(1, 90, (-455, -290, 0), 164), note="The typewriter took single sheets or a roll. The keys do not print by themselves: the computer types every letter."),
        P("panel_hood", "Hood", hood, path(2, 130, (382, -12, 0), 120.5), ao=(1024, 1024), note="Lined with black felt against the noise."),
        P("ribbon", "Ribbon and spools", ribbon, path(3, 130, (372, 135, 0), 95.9, -80), note="The ribbon winds from one spool to the other and back."),
        P("carriage", "Carriage with the platen", carriage, path(4, 90, (-452, 40, 0), 115.9, 45), ao=(1024, 1024), mates=("bail",), note="The platen carries the paper past the typed line, one step for each character."),
        P("bail", "Paper bail", bail, [op.hinge(4, (0, py, pz), (1, 0, 0), -42, (0, 0.3))], parent="carriage", note="Two rubber rollers hold the sheet down; the red scale counts characters from the middle."),
        P("release", "Paper release", release, [op.hinge(1, (200, 106, 199), (1, 0, 0), -16, (0, 0.15))], parent="carriage", note="Frees the sheet, so that it can be drawn out or set straight."),
        P("keyboard", "Keyboard", [*keyboard, *new["contacts"]], path(5, 120, (0, -190, 0), 24, -40), ao=(1024, 1024),
          note="Russian and Latin letters share the keys. ВР and НР choose the upper and the lower sign. The contacts below are our estimate."),
        P("basket", "Type basket", basket, path(6, 150, (382, -318, 0), 69), note="46 type bars lie in a fan round a slotted segment. Each has two signs on its head."),
        P("motor", "Motor", new["motor"], path(7, 150, (400, 185, 0), 14.8), note=f"It turns the power roller all the time. {guess}"),
        P("roller", "Power roller", new["roller"], [op.move(7, (0, -48, 0), (0, 0.1)), op.move(7, (0, 0, 190), (0.1, 0.3)), op.move(7, (-452, 263, 0), (0.3, 0.55)), op.move(7, (0, 0, -228.9), (0.55, 0.75))], note=f"A type bar that is let go takes its blow from it. {guess}"),
        P("magnets", "Magnets for the types", new["magnets"], [op.move(7, (0, 0, 150), (0.45, 0.65)), op.move(7, (-440, -300, 0), (0.65, 0.87)), op.move(7, (0, 0, -166.8), (0.87, 1))], note="The computer drives them as a matrix of 8 by 8. Their form and places are our estimate."),
        P("rear_unit", "Contacts at the rear", rear, note="Contacts and a small circuit board on a brass bracket, seen through the opening at the back."),
    ]  # fmt: skip
    black = {"wires": ["#b0302a", "#d2b232", "#3a6a44", "#e2e0d8", "#2c4a96", "#1d1d1f"], "r": 0.8}
    cables = [
        {**black, "a": op.end("keyboard", (90, -92, 60), (0, 0.5, -1), (3, 0, 0)), "b": op.end("base", (90, 60, 30), (0, -1, 0.4), (3, 0, 0))},
    ]
    return {"parts": parts, "steps": STEPS, "replaces": ["machine_body", "keyboard", "carriage", "paper", "cables"], "at": (0, 0, 0), "cables": cables}


