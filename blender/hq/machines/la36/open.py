"""The LA36 DECwriter II as separate parts with their motions: what goes where, and in which step.

Order: LA36 Maintenance Manual EK-1LA36-MM-001, chapter 7. The closed model's own objects are sorted into the real parts by
name; the insides come from open_mech.py, open_cab.py and boards.py. Desk frame, millimetres."""

import geo
import openable as op
import pipeline as pl
from machines.la36 import boards
from machines.la36 import layout as pcb
from machines.la36 import mech as shut_mech
from machines.la36 import open_cab as cab
from machines.la36 import open_mech as mech
from machines.la36.inart import open_art

STEPS = ["Take the paper away", "Swing up the cover and take it off", "Tilt the housing and lift it off", "Lift out the print head",
         "Slip off the belt, take out the carriage and its motor", "Slide out the tractor shafts, take off the paper motor", "Take out the ribbon, its deck and the frame, lift off the keyboard",
         "Drop the rear door and take off the logic board", "Take out the power supply and the fan"]  # fmt: skip
CUT = 667.0  # the paper is parted just under the pan
SORT = {
    "ribbon": ("ribbon", "ribbonroll", "reel", "reelhub"), "print_head": ("headplate", "headblock", "solenoid", "coilend", "coilhole", "headwire", "headboard"), "carriage": ("carriage", "rail"),
    "shafts": ("feedshaft", "guideshaft", "knob", "knobcap", "knobhub", "knobshaft"), "paper_motor": ("stepper",), "ribbon_deck": ("reelplate", "deckscrew"),
    "tractors": ("tractor", "tractorface", "tractorback", "pin", "tscrew", "tbody", "tbush", "tstalk", "tknob", "tclamp"), "printer_frame": ("printbar",),
    "keyboard": ("bezel", "rocker", "lens_std", "lens_alt", "lens_paper", "lens_select", "lens_avail", "lampring", "switchplate", "control", "d_control", "caps"),
    "panel_housing": ("housing", "badge", "d_badge"), "panel_rear": ("door", "latch", "latchpin", "pivot", "rating", "d_rating"),
    "gone": ("sideplate", "belt", "pulley", "servo", "flex", "paper", "stack"),
}  # fmt: skip


def base(o):
    return o.name.split(".")[0]


def materials(a):
    return {
        "bits": pl.material("bits", "#ffffff", 0.46, tex=f"{a}/la36_inside.png"),
        "boards": pl.material("boards", "#ffffff", 0.42, tex=f"{a}/la36_boards.png"),
        "zinc": pl.material("zinc", "#c9cbc8", 0.36, 0.6, tex=f"{a}/la36_zinc.png"),
        "chrome": pl.material("chrome", "#fffbf0", 0.4, 0.3, tex=f"{a}/la36_chrome.png"),
        "cover": pl.material("capcover", "#a89455", 0.42),
        "steel": pl.material("steel", "#d6d3c9", 0.32, 0.8),
        "black": pl.material("black", "#1b1b1e", 0.62, normal=1.0, grain=a),
        "shade": cab.shade(),
    }


def share(old, new):
    """The same paint is one material in both, so that it costs one draw call."""
    have = {}
    for o in old:
        for q in o.data.materials:
            if q:
                have.setdefault(base(q), q)
    for o in new:
        for i, q in enumerate(o.data.materials):
            if q and base(q) in have:
                o.data.materials[i] = have[base(q)]


def middle(o):
    return [sum(v.co[i] for v in o.data.vertices) / len(o.data.vertices) for i in range(3)]


def paper(shut, arts):
    """The closed model's paper, parted under the pan: (what lies and hangs below, the strip left in the tractors)."""
    import bpy

    la = shut_mech.la
    old = [o for o in shut["gone"] if base(o) in ("paper", "stack")]
    mat = next(o for o in old if base(o) == "paper").data.materials[0]
    low_web, near = (o for o in old if base(o) == "paper" and max(v.co.z for v in o.data.vertices) > 100)
    feed, out = shut_mech.path_points()
    line = shut_mech.smooth([*feed, *out])
    at = min(range(len(line)), key=lambda i: (line[i][0] - feed[-1][0]) ** 2 + (line[i][1] - feed[-1][1]) ** 2)
    low = line[: at + 1]
    i = next(i for i, q in enumerate(low) if q[1] > CUT)
    (ya, za), (yb, zb) = low[i - 1], low[i]
    q = (ya + (yb - ya) * (CUT - za) / (zb - za), CUT)
    blank = arts["paper"]["blank"]

    def spans(n):
        out = []
        while n > 0:
            d = min(n, la.BLANK)
            out.insert(0, (d, shut_mech.part_of(blank, d / la.BLANK)))
            n -= d
        return out

    under, strip = [*low[:i], q], [q, *low[i:]]
    a = shut_mech.web("paper", under, mat, spans(shut_mech.length(under)))
    b = shut_mech.web("paper", strip, mat, spans(shut_mech.length(strip)))
    for o in (a, b):
        geo.move(o, (0, -cab.REAR / 2, 0))
    shut["gone"] = [o for o in shut["gone"] if o not in old or o is low_web]
    bpy.context.view_layer.update()
    return [a, *(o for o in old if o not in (low_web, near))], [b, near]


def sort(shut):
    where = {n: k for k, names in SORT.items() for n in names}
    out = {k: [] for k in (*SORT, "base")}
    for o in [*shut["terminal"], *shut["keyboard"]]:
        n = base(o)
        if n == "roller":
            k = "carriage" if middle(o)[1] < 60 else "ribbon_deck"
        else:
            k = where.get(n, "base")
        out[k].append(o)
    out["panel_cover"], out["panel_sheet"] = shut["panel_cover"], shut["panel_sheet"]
    return out


def open_kit(a, arts):
    import bpy
    from inside import plated
    from machines import place
    from machines.la36 import model as la36

    shut = op.closed(la36.build(a, arts), "terminal", "keyboard", "cables")
    m = materials(a)
    o = sort(shut)
    o["cable_cords"] = shut["cables"]
    old = [q for v in o.values() for q in v]
    o["paper_supply"], o["paper_strip"] = paper(o, arts)
    new = {
        "base": cab.cabinet(m, arts, o["base"]), "panel_rear": cab.door(m, arts, o["panel_rear"]), "printer_frame": mech.frame(m, arts), "carriage": mech.carriage(m, arts), "belt": mech.belt(m, arts),
        "carriage_motor": mech.motor(m, arts), "shafts": mech.shafts(m, arts), "paper_motor": mech.paper_motor(m, arts), "ribbon_deck": mech.deck(m, arts), "print_head": mech.head(m, arts),
        "keyboard": mech.keyboard(m, arts), "control_board": mech.control(m, arts), "mainboard": boards.logic(m, arts), "power_board": boards.power(m, arts), "capacitors": cab.capacitors(m, arts),
        "transformer": cab.transformer(m, arts), "fan": cab.fan(m, arts),
    }  # fmt: skip
    cab.hollow(m, o["panel_housing"])
    cab.notch(o["panel_cover"])
    mine = [q for v in new.values() for q in v]
    plated(mine, m)
    share(old, mine + [q for q in o["base"] + o["panel_rear"]])
    for n, obs in new.items():
        o[n] = o.get(n, []) + place(obs, la36.AT)
    for q in o.pop("gone"):
        bpy.data.objects.remove(q)
    return {
        "parts": parts(o),
        "steps": STEPS,
        "replaces": ["terminal", "keyboard", "cables"],
        "at": (0, 0, 0),
        "cables": cables(),
    }


def p(x, y, z):
    return (x, y - cab.REAR / 2, z)


def parts(o):
    P, mv, hinge = op.Part, op.move, op.hinge
    lid = p(0, 505, 778)
    left = p(-349.25, 0, 687)
    foot = p(0, 588, 328)
    X = (1, 0, 0)
    big, mid, small = (1024, 1024), (1024, 512), (512, 512)
    # the shafts leave to the left, so the printer comes out in front of its neighbours first
    FORWARD = [mv(6, (0, 0, 90), (0, 0.08)), mv(6, (0, -450, 0), (0.06, 0.2))]
    BACK = [mv(6, (0, 450, 0), (0.52, 0.66)), mv(6, (0, 0, -90), (0.66, 0.74))]
    shell = ("panel_housing", "panel_cover", "base", "keyboard")
    return [
        P("base", "Stand", o["base"], ao=big, mates=("panel_housing",), note="Two steel columns on levelling feet. The shallow cabinet between them holds the electronics."),
        P("cable_cords", "Mains and data cords", o["cable_cords"], note="The mains cord is fixed to the machine. The grey cable leads to the computer."),
        P("panel_sheet", "Printed paper", o["panel_sheet"], [mv(1, (0, 270, 160), (0, 0.35)), mv(1, (640, 0, 0), (0.35, 0.65)), mv(1, (0, -100, -843), (0.62, 1)), hinge(1, (0, 187, 685), X, 48.7, (0.45, 0.8))], ao=small, mates=("panel_housing", "panel_cover"), note="Up to 132 characters on a line, printed at 30 characters a second."),
        P("paper_supply", "Paper supply", o["paper_supply"], ao=small,
          note="Fan-folded paper stands on the floor and climbs through a slot under the machine."),
        P("paper_strip", "Paper in the tractors", o["paper_strip"], [mv(2, (0, 0, 230), (0.45, 0.65)), mv(2, (640, 0, 0), (0.65, 0.83)), mv(2, (0, -38, -978), (0.8, 1)), hinge(2, (0, 34, 758), X, -90, (0.65, 0.83))],
          note="Pins on both sides pull the paper by the holes in its edges."),
        P("panel_cover", "Printer cover", o["panel_cover"], [mv(2, (0, 0, 16), (0, 0.12)), hinge(2, lid, X, -78, (0.1, 0.4)), mv(2, (0, 0, 364), (0.4, 0.58)), mv(2, (0, -1185, 0), (0.55, 0.75)), mv(2, (-760, 0, 0), (0.72, 0.88)), mv(2, (0, 0, -1150), (0.85, 1)), hinge(2, lid, X, 78, (0.72, 0.9))], ao=mid, mates=shell, note="Opened to change the paper or the ribbon. The clear window belongs to it."),
        P("panel_housing", "Printer housing", o["panel_housing"], [mv(3, (0, -1.2, 5), (0, 0.08)), hinge(3, left, (0, 1, 0), -20, (0.08, 0.28)), mv(3, (-10, 0, 0), (0.14, 0.28)), mv(3, (0, 1.2, 195), (0.28, 0.48)), hinge(3, left, (0, 1, 0), 20, (0.46, 0.58)), mv(3, (0, -645, 0), (0.54, 0.74)), mv(3, (-710, 0, 0), (0.74, 0.88)), mv(3, (0, 0, -882), (0.85, 1))], ao=big, mates=shell, note="Eight screws from below hold it. It is tilted so that it clears the paper knob."),
        P("ribbon", "Ribbon and spools", o["ribbon"], [*FORWARD, *BACK, mv(7, (0, 0, 290), (0, 0.16)), mv(7, (760, 0, 0), (0.16, 0.45))], note="An inked cloth ribbon runs from one spool to the other and back again."),
        P("print_head", "Print head", o["print_head"], [mv(4, (0, 0, 230), (0, 0.6)), mv(4, (0, -150, 0), (0.6, 1))], note="Seven electromagnets each shoot a fine wire against the ribbon. Letters are built from dots."),
        P("belt", "Toothed belt", o["belt"], [mv(5, (0, -23, 0), (0, 0.1)), mv(5, (0, 0, 150), (0.1, 0.25)), mv(5, (690, 0, 0), (0.25, 0.45)), mv(5, (0, 0, -60), (0.45, 0.55))], note="It pulls the carriage and also turns the ribbon drive."),
        P("carriage_motor", "Carriage motor", o["carriage_motor"], [mv(5, (60, 0, 0), (0.3, 0.42)), mv(5, (370, 0, 0), (0.42, 0.65))], ao=small,
          note="A direct-current motor. The encoder on its rear end tells the electronics where the head is."),
        P("carriage", "Carriage and its shafts", o["carriage"], [mv(5, (0, -14, 0), (0.42, 0.47)), mv(5, (0, 0, 170), (0.47, 0.7)), mv(5, (760, 14, 0), (0.7, 1))], ao=small, note="The print head rides on it from margin to margin."),
        P("shafts", "Tractor shafts and gears", o["shafts"], [*FORWARD, mv(6, (-620, 0, 0), (0.2, 0.32)), mv(6, (0, 0, 190), (0.32, 0.42)), mv(6, (620, 0, 0), (0.42, 0.54)), mv(6, (0, 450, 0), (0.52, 0.64)), mv(6, (0, 0, -90), (0.64, 0.7)), mv(6, (760, 0, 0), (0.7, 0.82))],
          note="The square shaft turns both tractors. The knob at its end moves the paper by hand."),
        P("tractors", "Tractors", o["tractors"], [*FORWARD, *BACK, mv(6, (0, 0, 290), (0.82, 1))], ao=small, note="The right one slides along the shaft to fit paper of another width."),
        P("paper_motor", "Paper motor", o["paper_motor"], [*FORWARD, *BACK, mv(6, (62, 0, 0), (0.76, 0.84)), mv(6, (0, 0, 130), (0.84, 0.94)), mv(6, (-145, 0, 0), (0.94, 1))], ao=small, note="A stepping motor: each step moves the paper by an exact amount."),
        P("ribbon_deck", "Ribbon deck", o["ribbon_deck"], [*FORWARD, *BACK, mv(7, (0, 0, 170), (0.12, 0.36))], note="One folded steel sheet carries both spools. Two drivers turn them through ratchet wheels."),
        P("printer_frame", "Printer frame", o["printer_frame"], [*FORWARD, *BACK, mv(7, (0, 0, 60), (0.36, 0.5))], ao=mid, note="Two side plates joined by the print bar, the flat bar behind the paper that the wires strike. Springs at both ends stop the carriage."),
        P("keyboard", "Keyboard", o["keyboard"], [mv(7, (0, 0, 22), (0.3, 0.4)), mv(7, (0, -250, 0), (0.4, 0.65)), mv(7, (0, 0, -722), (0.65, 0.95))], ao=mid, mates=("panel_housing",), note="Typewriter keys, a number pad and eight mode keys behind one bezel."),
        P("control_board", "Control panel board", o["control_board"], [mv(7, (0, 0, 6), (0.35, 0.4)), mv(7, (0, -430, 0), (0.4, 0.65)), mv(7, (0, 0, -699), (0.65, 0.95))], note="It carries the switches for speed and line mode, the lamps and the power switch."),
        P("panel_rear", "Rear door", o["panel_rear"], [hinge(8, foot, (1, 0, 0), -92, (0, 0.45))], ao=mid, mates=("base",), note="It drops down on hinges at its foot. The logic board is screwed to its inside."),
        P("mainboard", "Logic board", o["mainboard"], [mv(8, (0, -200, 0), (0.5, 0.75)), mv(8, (0, 0, 100), (0.75, 1))], "panel_rear", ao=mid,
          note="DEC M7728. There is no microprocessor: counters, gates and three read-only memories run the terminal."),
        P("capacitors", "Capacitors", o["capacitors"], [mv(9, (0, 0, 3), (0, 0.03)), mv(9, (0, 350, 0), (0.03, 0.35)), mv(9, (0, 0, 39), (0.06, 0.12)), mv(9, (110, 0, 0), (0.35, 0.5))], ao=small, note="Four large capacitors smooth the supply for the motors and the logic."),
        P("transformer", "Transformer", o["transformer"], [mv(9, (8, 0, 3), (0.1, 0.13)), mv(9, (0, 14, 0), (0.13, 0.16)), mv(9, (0, 0, 39), (0.16, 0.24)), mv(9, (0, 316, 0), (0.24, 0.48))], ao=small, note="It keeps its output steady when the mains voltage varies. The steel box behind it is the mains filter."),
        P("fan", "Fan", o["fan"], [mv(9, (9, 0, 0), (0.36, 0.42)), mv(9, (0, 330, 0), (0.42, 0.65)), mv(9, (-62, 0, 0), (0.65, 0.78))], ao=small, note="It draws air through the slots in the side of the stand."),
        P("power_board", "Power board", o["power_board"], [mv(9, (0, 200, 0), (0.6, 1))], ao=mid, note="DEC 54-10805. Its power transistors on the metal plate drive both motors and the seven magnets of the head."),
    ]  # fmt: skip


def cables():
    """Loose leads; their ends sit on the connectors of the two boards."""
    end = op.end

    def power(x, y, z):
        q = boards.POWER_AT
        return p(q[0] - x, q[1] + z, q[2] - y)

    def logic(x, y, z):
        q = boards.LOGIC_AT
        return p(q[0] + x, q[1] - z, q[2] - y)

    j1, plug = pcb.J1, next(q for q in pcb.PLUGS if q[0] == "J1")
    five = pcb.FIVE[1]
    low = {n: (x0 + x1) / 2 for n, x0, x1 in pcb.LOWER}
    y0 = pcb.LOWER_Y + 33
    grey = ["#b4b4b0"] * 20
    return [
        {"wires": grey, "r": 0.5, "flat": True, "reach": [70, 60], "a": end("print_head", p(-60, 192, 736), (-1, 0, 0), (0, 1.27, 0)), "b": end("base", p(42, 190, 688.4), (-1, 0, 0), (0, 1.27, 0))},
        {"wires": grey, "r": 0.5, "flat": True, "reach": [150, 40], "a": end("power_board", power((j1[0] + j1[2]) / 2, j1[1] + 4, 20), (0, 1, 0.6), (-2.4, 0, 0)),
         "b": end("mainboard", logic((plug[1] + plug[2]) / 2, 243, 6), (0, 0, -1), (-2.4, 0, 0))},
        {"wires": ["#b8262c", "#1c1c1f"], "r": 1.3, "reach": [30, 40], "a": end("power_board", power(sum(q[0] for q in five) / 2, five[0][1], 27), (0, 1, -0.2), (-15, 0, 0)),
         "b": end("mainboard", logic(pcb.TABS[1][0], pcb.TABS[1][1] + 12, 4), (0, 0, -1), (3, 0, 0))},
        {"wires": ["#b8262c", "#1c1c1f", "#d2b232"], "r": 1.1, "a": end("carriage_motor", p(299, 416, 716), (0, 1, 0), (3, 0, 0)), "b": end("base", p(262, 520, 690), (0, 0, 1), (3, 0, 0))},
        {"wires": ["#5c80b0", "#5c80b0", "#64548c", "#5c80b0"], "r": 1.3, "reach": [40, 30], "a": end("transformer", (-172, 190, 350), (1, 0, 0.5), (0, 0, 4)),
         "b": end("power_board", power(low["J3"], y0, 7), (0, 0.3, -1), (4, 0, 0))},
        {"wires": ["#b8262c", "#1c1c1f", "#c86a2c", "#1c1c1f"], "r": 1.3, "reach": [40, 30], "a": end("capacitors", p(47, 525, 335), (-1, 0.4, 0), (0, 0, 4)), "b": end("power_board", power(low["J2"], y0, 7), (0, 0.3, -1), (4, 0, 0))},
        {"wires": ["#1c1c1f", "#1c1c1f"], "r": 1.2, "reach": [18, 40], "a": end("fan", p(-272, 469, 526), (0, 1, -0.2), (4, 0, 0)), "b": end("base", p(-280, 540, 500), (0.4, 1, 0), (0, 5, 0))},
    ]  # fmt: skip


__all__ = ["open_art", "open_kit"]
