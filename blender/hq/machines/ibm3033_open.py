"""The IBM 3278 as separate parts with their motions: what goes where, and in which step.

The closed model's own objects are sorted into the real parts by name; the insides come from ibm3033_inside.py,
ibm3033_tube.py, ibm3033_gate.py and ibm3033_power.py.  Desk frame, millimetres.  The keyboard is a unit of its own:
ibm3033_keyboard.py.  Order: Maintenance Information SY27-2510-7 chapter 6.
"""

import geo
import openable as op
from machines import ibm3033_gate as ga
from machines import ibm3033_inside as fr
from machines import ibm3033_layout as lay
from machines import ibm3033_power as pw
from machines import ibm3033_tube as tu
from machines.ibm3033_inside_art import open_art

STEPS = (
    "Push back the latch, tip the front cover forward and lift it off",
    "Swing out the rear edge of both side covers and lift them off",
    "Pull the two spring knobs and take off the top cover and the rear plate",
    "Swing the logic gate out to the rear",
    "Pull out the logic cards",
    "Take off the low-voltage shield and slide the supply forward",
    "Pull off the tube socket and draw back the cone shield and the yoke",
    "Take the anode cup off and slide the high-voltage unit out with its support",
    "Undo the four nuts and lift out the picture tube",
    "Take out the transformer, its capacitor and the prime power box",
)
SHIELD = ("shield", "hood", "ledge", "screwwell", "d_rating", "d_approval")
MAINS = (
    "j1plate",
    "j1lobe",
    "j1rim",
    "d_inlet",
    "d_t_c",
    "d_t_j1",
    "d_t_b",
    "fuse",
    "fusecap",
    "d_slot",
    "d_t_f1",
    "d_t_2a",
)
DECK = ("deck", "blank", "tongue", "rivet", "insulator", "bnc", "bncpin", "bncwell", "lug", "disc", "dflange", "dshell", "d_dfemale", "post", "ridge")  # fmt: skip
FRONT = ("rim", "panel", "badge", "d_lights", "lens_1", "lens_2", "lamp", "rocker", "d_rocker", "d_model", "d_badge", "blankwindow", "d_module", "switch", "shade",
         "collar", "knob", "d_contrast", "d_bright", "lever")  # fmt: skip


def base(o):
    return o.name.split(".")[0]


def take(obs, *names):
    """Objects of these base names, removed from the list."""
    out = [o for o in obs if base(o) in names]
    obs[:] = [o for o in obs if base(o) not in names]
    return out


def share(old, new):
    """The same paint is one material in both, so that it costs one draw call."""
    have = {}
    for o in old:
        for q in o.data.materials:
            if q:
                have.setdefault(q.name.split(".")[0], q)
    for o in new:
        for i, q in enumerate(o.data.materials):
            if q and q.name.split(".")[0] in have:
                o.data.materials[i] = have[q.name.split(".")[0]]


def open_up(shield, sys, term):
    """Solid stand-ins of the closed model that one now sees from behind: the shield is hollow, the sheet has its opening."""
    for o in shield:
        if base(o) == "shield":
            geo.cut(
                o, [geo.move(geo.box("s", (234, 60, 104), (62.5, 219, 34.5), None, 3, 2), term)], o.data.materials[0]
            )
    for o in sys:
        if base(o) == "lowsheet":
            for w, h, x in ((71.5, 34, -130.5), (25, 53, -153.5)):
                geo.cut(
                    o, [geo.move(geo.box("s", (w, 20, h), (x, 186, 63.5 - h / 2), None, 0), term)], o.data.materials[0]
                )


def terminal(a, arts, closed, term):
    m = fr.metals(a)
    sys = closed["terminal"]
    for o in take(sys, "bracket", "pan", "upright"):  # stand-ins of the closed model
        op.bpy.data.objects.remove(o)
    fr.replate(m, sys)
    edge, front = take(sys, "tube_edge"), take(sys, *FRONT)
    # the blank window in the black face shares its name with the blanking plates of the deck: tell them apart by height
    blanks = take(sys, "blank")
    front += [o for o in blanks if max(v.co.z for v in o.data.vertices) > 300]
    shield, mains = take(sys, *SHIELD), take(sys, *MAINS)
    deck = take(sys, *DECK) + [o for o in blanks if o not in front]
    heads = take(sys, "hexhead")
    shield += [o for o in heads if o.data.vertices[0].co.x > 0]
    mains += [
        o
        for o in heads
        if o not in shield
        and 40 < sum(v.co.z for v in o.data.vertices) / len(o.data.vertices) < 85
        and o.data.vertices[0].co.x < -140
    ]
    sys += [o for o in heads if o not in shield and o not in mains]
    open_up(shield, sys, term)
    for o in front:
        if base(o) == "rim":  # without the covers only its front edge is cream
            geo.cut(o, [geo.box("s", (500, 40, 500), (0, term[1] + 38, 50), None, 0)], m["rim"])
    new = {
        "base": fr.lower_frame(m, arts) , "pan": fr.upper_frame(m, arts),
        "cast": fr.casting(m, arts), "crt": tu.crt(m, arts), "nuts": tu.nuts(m, arts), "anode": tu.anode(m, arts), "yoke": tu.yoke(m, arts), "cone": tu.cone(m, arts),
        "socket": tu.socket(m, arts), "hv": tu.hv_unit(m, arts), "gate": ga.gate(m, arts), "top": ga.top_connector(m, arts),
        "ferro": pw.ferro(m, arts), "cap": pw.capacitor(m, arts) + pw.spring_clip(m, arts), "coil": pw.coil(m, arts), "hvbox": tu.hv_support(m, arts), "box": pw.power_box(m, arts), "p3": pw.p3_plug(m, arts), "lv": pw.supply(m, arts),
    }  # fmt: skip
    f, g, d = ga.cards(m, arts)
    mine = [o for v in new.values() for o in v] + f + g + d
    for o in mine:
        geo.move(o, term)
    share([*closed["screen"], *front, *shield, *mains, *deck, *sys], mine)

    def end(node, at, out, spread=(0, 0, 0)):
        return op.end(node, tuple(p + q for p, q in zip(at, term, strict=True)), out, spread)

    P, mv, hinge, t = op.Part, op.move, op.hinge, term
    parts = [
        P("base", "Lower frame", [*sys, *new["base"]], ao=(1024, 1024), note="Yellow-chromated steel tray. It holds everything that belongs to the mains and to power."),
        P("chassis", "Upper frame", [*new["pan"], *deck], ao=(1024, 1024),
          note="Pressed pan that carries the display and the logic. The connectors hang from its front, at the left."),
        P("casting", "Display casting", [*front, *new["cast"]], ao=(1024, 1024),
          note="One aluminium casting holds the picture tube, the black face and the controls; two arms stand on the upper frame."),
        P("panel_front", "Front cover", closed["panel_front"],
          [hinge(1, (0, t[1] + 150, 13), (1, 0, 0), 25, (0, 0.35)), mv(1, (0, -440, 0), (0.25, 0.75)), mv(1, (0, 0, 40), (0.4, 0.9)), mv(1, (470, 0, 0), (0.6, 1))], ao=(512, 512),
          note="The only cover an operator took off: cables, fuse and mains inlet are behind it."),
        P("panel_left", "Left side cover", closed["panel_left"],
          [mv(2, (-16, 0, 0), (0, 0.15)), hinge(2, (-200, t[1] + 20, 0), (0, 0, 1), 9, (0.1, 0.4)), mv(2, (-470, 0, 0), (0.25, 1))], ao=(512, 512), note="Its rear edge swings out first, then it lifts off."),
        P("panel_right", "Right side cover", closed["panel_right"],
          [mv(2, (16, 0, 0), (0, 0.15)), hinge(2, (200, t[1] + 20, 0), (0, 0, 1), -9, (0.1, 0.4)), mv(2, (330, 0, 0), (0.25, 1))], ao=(512, 512), note="Its rear edge swings out first, then it lifts off."),
        P("panel_top", "Top and rear cover", closed["panel_top"],
          [hinge(3, (0, t[1] + 470, 110), (1, 0, 0), -12, (0, 0.3)), mv(3, (0, 0, 60), (0.1, 0.4)), mv(3, (0, 800, 0), (0.25, 0.85)),
           hinge(3, (0, t[1] + 470, 110), (1, 0, 0), 12, (0.6, 0.9)), mv(3, (0, 0, -165), (0.7, 1))], ao=(1024, 1024),
          note="Warm air rises through the slots in its rear half: there is no fan."),
        P("panel_rear", "Rear plate", closed["panel_rear"], [mv(3, (0, 60, 0), (0, 0.3)), mv(3, (0, 200, 0), (0.2, 0.8)), mv(3, (330, 0, 0), (0.5, 1))], note="Closes the lower part of the rear."),
        P("gate", "Logic gate", new["gate"], [hinge(4, (lay.HINGE[0], t[1] + lay.HINGE[1], 0), (0, 0, 1), 80)], ao=(1024, 1024),
          note="A card cage that hangs on a bent rod. It has eight places for cards; a plain Model 2 leaves half of them empty."),
        P("card_f", "Logic card F", f, [mv(5, (190, 0, 0), (0.1, 0.8))], "gate", note="A yellow connector on top joins it to card G."),
        P("card_g", "Logic card G", g, [mv(5, (160, 0, 0), (0.15, 0.85))], "gate", note="A yellow connector on top joins it to card F."),
        P("card_analog", "Analog card", d, [mv(5, (130, 0, 0), (0.2, 0.9))], "gate", note="It drives the deflection coils; the aluminium box is its heat sink."),
        P("connector_top", "Top card connector", new["top"], [mv(5, (260, 0, 0), (0, 0.6))], "gate", note="It joins cards F and G directly, over row 3."),
        P("panel_shield", "Low-voltage shield", shield, [hinge(6, (0, t[1] + 186, 32), (1, 0, 0), 30, (0, 0.35)), mv(6, (0, -470, 0), (0.08, 0.8)), hinge(6, (0, t[1] + 186, 32), (1, 0, 0), -30, (0.7, 1))], ao=(512, 512), note="One screw in the middle holds it."),
        P("psu", "Low-voltage supply", new["lv"], [mv(6, (0, -262, 0), (0.45, 1))], ao=(512, 512),
          note="Five fuses and plugs J1 to J4 face the front, so that voltages can be measured with the supply in place."),
        P("hv", "High-voltage unit", new["hv"], [mv(8, (-370, 0, 0), (0.1, 0.7)), mv(8, (0, -190, 0), (0.6, 1))], ao=(512, 512), note="18 000 volts for the picture tube. The pins of the casting are its heat sink."),
        P("hv_support", "High-voltage support", new["hvbox"], [mv(8, (0, 0, 5), (0.2, 0.3)), mv(8, (-205, 0, 0), (0.3, 0.85)), mv(8, (0, 0, 27), (0.5, 0.62)), mv(8, (0, -190, 0), (0.75, 1))], note="It carries the high-voltage unit and slides out with it."),
        P("connector_anode", "Anode cup", new["anode"], [mv(8, (34, -14, 0), (0, 0.25)), mv(8, (0, 96, -86), (0.2, 0.7))], note="Discharge the tube before this comes off."),
        P("connector_neck", "Tube socket", new["socket"], [mv(7, (0, 344, 0), (0, 0.8))], note="Sits on the pins at the end of the tube and feeds its electron gun."),
        P("shield_cone", "Cone shield", new["cone"], [mv(7, (0, 299, 0), (0.1, 0.9))], note="It keeps stray magnetic fields away from the neck."),
        P("yoke", "Deflection yoke", new["yoke"], [mv(7, (0, 282, 0), (0.2, 1))], note="The coils that steer the beam, inside a shield of pressed paper."),
        P("nuts_crt", "Tube nuts", new["nuts"], [mv(9, (0, 10.5, 0), (0, 0.1)), mv(9, (0, 0, 8), (0.1, 0.17)), mv(9, (0, 240, 0), (0.17, 0.45))], "casting", note="Four nuts hold the picture tube to the casting."),
        P("crt", "Picture tube", [*new["crt"], *edge], [mv(9, (0, 12, 0), (0.3, 0.38)), mv(9, (0, 0, 2.3), (0.38, 0.42)), mv(9, (0, 58, 0), (0.42, 0.6)), mv(9, (0, 0, 0.8), (0.44, 0.455)), mv(9, (0, 0, 5.2), (0.49, 0.57)), mv(9, (0, 0, 322), (0.6, 1))], ao=(1024, 1024),
          note="Philips ECG, 15 inches. Earthing braids and a spring press on the black coating; the bulb keeps a charge after power is off."),
        P("screen", "Screen", closed["screen"], [], "crt", note="Green phosphor, 24 lines of 80 characters."),
        P("transformer", "Transformer", new["ferro"], [mv(10, (0, 0, 4), (0, 0.1)), mv(10, (-310, 0, 0), (0.15, 0.6)), mv(10, (0, 25, 0), (0.5, 0.7))], ao=(512, 512),
          note="Ferroresonant: with its capacitor it keeps the voltages steady by itself."),
        P("capacitor", "Resonance capacitor", new["cap"], [mv(10, (0, 0, 172), (0.12, 0.35)), mv(10, (-200, 0, 0), (0.33, 0.6)), mv(10, (0, -230, 0), (0.55, 0.8)), mv(10, (0, 0, -172), (0.75, 1))], note="It works with the transformer to keep the voltages steady."),
        P("power_box", "Prime power box", [*new["box"], *mains], [mv(10, (0, 95, 0), (0.45, 0.64)), mv(10, (-185, 0, 0), (0.64, 0.92)), mv(10, (0, -45, 0), (0.71, 0.85))], ao=(512, 512), note="Mains inlet, fuse and filter."),
        P("cable_coil", "Spare cable", new["coil"], [mv(10, (-190, 0, 0), (0.05, 0.4)), mv(10, (0, -110, 0), (0.35, 0.6)), mv(10, (0, 0, -20), (0.5, 0.7))], note="Unused length of the internal cable, tied into a coil."),
        P("connector_p3", "Plug P3", new["p3"], [mv(10, (-180, 0, 0), (0, 0.35)), mv(10, (0, -150, 0), (0.3, 0.6)), mv(10, (0, 0, -60), (0.4, 0.6))], note="The brown plug at the prime power box."),
    ]  # fmt: skip
    ax = lay.AXIS
    cup, u = tu.flank(112, -22)
    n = u.to_3x3() @ geo.Vector((0, 0, 1))
    cup = tuple(p + q * 9 for p, q in zip(cup, n, strict=True))
    inner = ga.X0 - 16
    fx, _, fy, _, _, fz = lay.FERRO
    cables = [
        {"wires": ["#b0302a", "#d2b232", "#e2e0d6", "#d87838", "#b0302a"], "r": 0.95, "a": end("yoke", (36, 293, ax + 27), (0.5, 0.6, -0.6), (0, 2, 0)),
         "b": end("gate", lay.gate(inner, 104, 108), (-1, 0, 0.3), (0, 0, 4))},
        {"wires": ["#d2b232", "#8a2f2a", "#d87838", "#e2e0d6"], "r": 0.95, "a": end("connector_neck", (30, 464, ax + 8), (0.6, -0.2, 0.8), (0, 2.4, 0)),
         "b": end("gate", lay.gate(inner, 138, 112), (-1, 0, 0.2), (0, 0, 4))},
        {"wires": ["#1d1d1f"], "r": 2.6, "a": end("connector_anode", cup, (0.2, 0.3, -1)), "b": end("hv", (-20, 268, 200), (0.3, -1, 0))},
        {"wires": ["#d2a82c"] * 10, "r": 1.5, "a": end("chassis", (126, 475, 206), (1, 0, 0), (0, 0, 3.1)), "b": end("gate", lay.gate(146, ga.L + 3, 46), (0, 1, 0), (0, 0, 3.1))},
        {"wires": ["#1d1d1f", "#1d1d1f", "#5e3a26", "#1d1d1f"], "r": 2.3, "a": end("chassis", (100, 444, 142), (1, 0.2, 0.2), (0, 3.4, 0)), "b": end("gate", lay.gate(ga.COIL[0] + 6, ga.COIL[1], 4), (-1, 0, -0.4), (0, 3.4, 0))},
        {"wires": ["#c23430", "#c23430"], "r": 1.4, "a": end("capacitor", (lay.CAPACITOR[0], lay.CAPACITOR[1] + 8, lay.CAPACITOR[5] + 9), (0, 0.5, 0.6), (9, 0, 0)),
         "b": end("transformer", (fx + 40, fy, fz - 30), (0, -1, 0), (9, 0, 0))},
        {"wires": ["#1d1d1f", "#1d1d1f", "#1d1d1f"], "r": 1.5, "a": end("connector_p3", (pw.P3[0], pw.P3[1] + 10, pw.P3[2]), (0, 1, 0), (6, 0, 0)),
         "b": end("cable_coil", (-168, 300, 82), (0, 0.2, 1), (4, 0, 0))},
    ]  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["terminal", "screen"], "at": (0, 0, 0), "cables": cables}


__all__ = ["open_art", "terminal"]
