"""The GT40 terminal as separate parts with their motions: what goes where, and in which step.

The closed model's own objects are sorted into the real parts by name; the insides come from gt40_inside.py (processor)
and gt40_inside_vr14.py (display).  Order: GT40 manual, volume 1, 2.3.1 and 4.2.1, and VR14 user's manual, chapter 5.
`gt` is the frame of gt40_display.py; it stands at gt40.AT on the desk.  The keyboard is a unit of its own.
"""

import geo
import openable as op
from machines import gt40_cpu as cpu
from machines import gt40_display as dis
from machines import gt40_inside as gi
from machines import gt40_inside_vr14 as vr
from machines import gt40_layout as lay

STEPS = (
    "Unplug the light pen and the cables behind the display",
    "Lift the display off the processor and set it down beside it",
    "Undo the six screws and lift the upper cover off the display",
    "Pull the four circuit cards of the display",
    "Slide the deflection amplifiers out to the left",
    "Lift out the regulator board, its heat sink and the high-voltage supply",
    "Draw the mask and then the picture tube out to the front",
    "Take the side panels off the processor",
    "Turn the four quarter-turn fasteners and lift off the top cover",
    "Unplug the flat cable and draw the console forward",
    "Slide the modules out of the card cage",
    "Lift out the power supply",
)

LOW = ("cover_low", "joint", "rail", "railgap", "corner_rail", "corner_gap", "floor_strip", "plinth")
HIGH = ("cover_high", "tab", "hole")
FRONT = (
    "mask",
    "plate",
    "rim",
    "knobnut",
    "knob",
    "pointer",
    "setscrew",
    "lampnut",
    "lamp",
    "jacknut",
    "jack",
    "jackhole",
    "clip",
    "jaw",
)
DROP = ("chassis", "cardback", "card", "cardslot", "roof", "slotback")  # stand-ins of the closed model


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
            have.setdefault(q.name.split(".")[0], q)
    for o in new:
        for i, q in enumerate(o.data.materials):
            if q and q.name.split(".")[0] in have:
                o.data.materials[i] = have[q.name.split(".")[0]]


def drop(obs, *names):
    for o in take(obs, *names):
        op.bpy.data.objects.remove(o)


def one_colour(*obs):
    """Cut faces of a cord take the colour of its skin."""
    for o in obs:
        uv = o.data.uv_layers["art"].data
        first = uv[0].uv.copy()
        for q in uv:
            q.uv = first


def cover_screws(m):
    """Three on each side near the lower edge of the upper cover: their number is known, their places are not."""
    out = []
    z = dis.SEAM + 9
    x = dis.HW0 - (z - dis.Z0) * (dis.HW0 - dis.HW1) / (dis.Z1 - dis.Z0)
    for s in (-1, 1):
        for y in (90, 300, 510):
            out.append(geo.cylinder("coverscrew", 4.2, s * (x - 3), s * (x + 1.6), "x", m["steel"], (y, z), 12, 0.6))
    return out


def terminal(a, arts, closed, at, materials):
    m = gi.metals(a, materials)
    show, sys, cords = closed["display"], closed["system"], closed["cables"]
    drop(show, *DROP)
    drop(sys, *DROP)
    pen = [*closed["panel_pen"], *closed["panel_pencord"]]
    low, high, front = take(show, *LOW), take(show, *HIGH), take(show, *FRONT)
    edge = [o for o in show if o.name.startswith("tube_edge")]
    show = [o for o in show if o not in edge]
    front += [o for o in show if "control" in o.name]
    show = [o for o in show if o not in front]
    top = take(sys, "topsheet")
    hoods, kc, coils = take(cords, "hood"), take(cords, "kcord"), take(cords, "kcoil")
    gray, ties = take(cords, "scope")[0], take(cords, "tie")
    low_gray, high_gray = geo.halve(gray, "z", at[2] + 88, 0.05)  # its lower bend stays behind the processor
    plug_gray, high_gray = geo.halve(high_gray, "y", at[1] + 500, 0.05)  # its other end rises again to the card cage
    scope = [hoods[1], high_gray, *take(cords, "braid", "branch"), *ties[:2]]
    cords += [low_gray, plug_gray, ties[2]]
    bend = [v.co for v in low_gray.data.vertices if v.co.z > at[2] + 87.9 and v.co.y > at[1] + 500]
    bend = sum(bend, geo.Vector()) / len(bend) - geo.Vector(at)
    # cut before it runs on through the coil of the keyboard cord on the desk
    main_low, main_high = geo.halve(take(cords, "mains")[0], "y", at[1] + 575, 0.05)
    foot = [v.co for v in main_high.data.vertices if v.co.y < at[1] + 575.2]
    foot = tuple(sum(foot, geo.Vector()) / len(foot) - geo.Vector(at))
    one_colour(low_gray, high_gray, plug_gray, main_low, main_high)
    show += take(cords, "twin", "rplug", "pwr2")
    cords += [kc[1], coils[1], main_high]
    old = [
        *show,
        *sys,
        *cords,
        *low,
        *high,
        *front,
        *pen,
        *top,
        *closed["panel_left"],
        *closed["panel_right"],
        *closed["panel_console"],
    ]

    for o in sys:
        if base(o) == "cfront":  # the flat cable of the console goes out here; its slot is not seen in any photo
            x0, x1 = gi.RIBBON
            geo.cut(o, [geo.box("s", (x1 - x0 + 4, 9, 6), ((x0 + x1) / 2 + at[0], at[1], 50), None, 0)])
    flat9, q9, r9 = gi.ribbon(m, arts)
    plug9, p9 = gi.ribbon_plug(m, arts)
    plug3, p3 = gi.scope_plug(m, arts)
    new = {n: gi.module(m, arts, n) for n in lay.BOARDS}
    new |= {"plate": gi.shield_plate(m), "cage": [*gi.cage(m, arts), *gi.wall_harness(m, arts), *flat9], "psu": gi.supply(m, arts), "kyboard": gi.console_board(m, arts),
            "plug9": plug9, "plug3": plug3, "vr": vr.chassis(m, arts), "bulb": vr.bulb(m, arts), "yoke": vr.yoke(m, arts), "neck": vr.neck(m, arts),
            "shield": vr.shield(m, arts), "sink": vr.deflection(m, arts), "g836": vr.regulator(m, arts), "regsink": vr.regulator_sink(m, arts),
            "hv": vr.high_voltage(m, arts), "pots": vr.pots(m, arts), "screws": cover_screws(m), "bends": gi.bends(m, arts, ((tuple(bend), 5.6, "wgrey"), (foot, 3.9, "black")))}  # fmt: skip
    for i, (n, _) in enumerate(lay.CARDS):
        new[n] = vr.card(m, arts, i)
    mine = [o for v in new.values() for o in v]
    for o in mine:
        geo.move(o, at)
    share([*old, *edge, *closed["screen"]], mine)
    P, mv, hg = op.Part, op.move, op.hinge

    def gt(x, y, z):
        return (x + at[0], y + at[1], z + at[2])

    # The cords stand while the display is lifted up off them, as the slot in its floor is closed at the rear; then they fold
    # back on the desk. The mains cord leans to the left as the display starts to rise: at rest its top lies beside the slot.
    # The scope cable hangs behind the display, not in the slot: it passes to the right of the keyboard cord first.
    coil_top = (dis.U(dis.KBD[0]) - 8, dis.RY + 46, dis.V(dis.KBD[1]) - 48)  # of the coil: the plug hangs on a straight end
    foot, lean = gt(*foot), (3, 21, 0)

    def back(step, y, z, deg, span):
        return hg(step, gt(0, y, z), (1, 0, 0), -deg, span)

    def aside(s):
        if s < 0:
            return [mv(8, (-30, 0, 0), (0, 0.2)), mv(8, (0, 0, 396), (0.2, 1))]
        return [
            mv(8, (s * 5.5, 0, 0), (0, 0.12)),
            mv(8, (0, 0, 26), (0.12, 0.27)),
            mv(8, (s * 24.5, 0, 0), (0.27, 0.42)),
            mv(8, (0, 0, 370), (0.42, 1)),
        ]

    parts = [
        # --- display
        P("display_base", "Lower display cover", low, [mv(2, (0, 0, 32), (0, 0.12)), mv(2, (0, 0, 268), (0.1, 0.42)), mv(2, (-830, 0, 0), (0.4, 0.78)), mv(2, (0, 0, -333), (0.74, 1))], ao=(1024, 1024),
          note="The floor of the display's housing. Rails in its corners guide it on the processor."),
        P("panel_cover", "Upper display cover", high, [mv(3, (0, 0, 500), (0.15, 0.8)), mv(3, (0, 330, 0), (0.6, 1))], "display_base", ao=(1024, 1024),
          note="It is open at the rear, where the warm air leaves."),
        P("screws_cover", "Cover screws", new["screws"], [mv(3, (0, 0, 12), (0.02, 0.15))], "panel_cover", note="Three on each side. Their exact places are an estimate."),
        P("chassis", "VR14 chassis", [*show, *new["vr"]], [], "display_base", ao=(2048, 1024), mates=("shield",),
          note="Tube, cards and deflection on the left, power supply on the right, a wall between them."),
        P("panel_mask", "Mask and control panel", [*front, *new["pots"]], [mv(7, (0, -350, 0), (0, 0.6))], "display_base", ao=(1024, 1024),
          note="Brightness and power knob, lamp and the socket of the light pen."),
        P("crt", "Picture tube", [*new["bulb"], *edge], [mv(7, (0, -310, 0), (0.35, 1))], "chassis",
          note="12 inches across the corners. The bulb is under vacuum and its coating stores a high-voltage charge."),
        P("screen", "Screen", closed["screen"], [], "crt", note="The beam draws every line straight from point to point: this is a vector display, without a raster."),
        P("yoke", "Deflection yoke", new["yoke"], [], "crt", note="Two pairs of coils that aim the beam."),
        P("connector_neck", "Neck socket", new["neck"], [mv(7, (0, 24, 0), (0, 0.2))], "chassis", note="Sits on the pins at the end of the tube and feeds its electron gun."),
        P("shield", "Magnetic shield", new["shield"], [], "chassis", note="Keeps the field of the transformer away from the beam."),
    ]  # fmt: skip
    notes = {"a225x": ("Deflection preamplifier, first axis", "A225. One card for each axis: the two are alike."), "a225y": ("Deflection preamplifier, second axis", "A225. One card for each axis: the two are alike."),
             "w684": ("Intensity card", "W684: the card for the GT40's bright levels and its light pen."), "g840": ("Fault protection card", "G840: it blanks the beam when the deflection fails.")}  # fmt: skip
    for n, _ in lay.CARDS:
        name, note = notes[n]
        parts.append(
            P(
                f"card_{n}",
                name,
                new[n],
                [mv(4, (0, 8, 0), (0, 0.2)), mv(4, (0, 0, 190), (0.2, 1))],
                "chassis",
                note=note,
            )
        )
    parts += [
        P("heatsink_deflection", "Deflection amplifiers", new["sink"], [mv(5, (-150, 0, 0))], "chassis", note="Four power transistors drive the two pairs of coils."),
        P("board_g836", "Regulator board", new["g836"], [mv(6, (0, 0, 300), (0, 0.6))], "chassis", note="G836. Four connectors on its strip feed the rest of the display."),
        P("heatsink_regulator", "Regulator heat sink", new["regsink"], [mv(6, (0, 0, 240), (0.2, 0.8))], "chassis", note="Cools the transistors that keep the display's voltages steady."),
        P("supply_hv", "High-voltage supply", new["hv"], [mv(6, (-13, 0, 0), (0.35, 0.45)), mv(6, (0, 0, 270), (0.44, 1))], "chassis", note="Makes the anode voltage of the tube."),
        # --- processor
        P("base", "Processor chassis", [*sys, *new["cage"]], ao=(2048, 1024), note="The box of a PDP-11/05: card cage on the left, power supply on the right."),
        P("panel_left", "Left side panel", closed["panel_left"], aside(-1), ao=(512, 512), note="Four screws. The modules come out on this side."),
        P("panel_right", "Right side panel", closed["panel_right"], aside(1), ao=(512, 512), note="Covers the side where the power supply stands."),
        P("panel_top", "Top cover", top, [mv(9, (0, 0, 420), (0, 0.7)), mv(9, (0, 330, 0), (0.5, 1))], note="Four quarter-turn fasteners hold it."),
        P("panel_console", "Console", [*closed["panel_console"], *new["kyboard"]], [mv(10, (0, -110, 0), (0.35, 0.85)), mv(10, (0, 0, 15), (0.8, 1))], ao=(1024, 512),
          note="KY11-J: 16 switches set an address or a word, the lamps above them show it."),
        P("connector_console", "Console cable plug", new["plug9"], [mv(10, (-52, 0, 0), (0, 0.25)), mv(10, (0, 0, -12.5), (0.2, 0.35))], note="Joins the console to processor module M7260."),
        P("connector_scope", "Display cable plug", new["plug3"], [mv(11, (0, 3, 0), (0, 0.06)), mv(11, (0, 0, 70), (0.05, 0.2))],
          note="P3. The X, Y and intensity signals for the display leave here."),
    ]  # fmt: skip
    words = {
        "a320": (
            "Display generator, analog",
            "A320. Vector and character ramps, and two converters that hold the X and Y position.",
        ),
        "m7013": (
            "Display processor, control",
            "M7013. Part of the VT11, which reads its own program from memory and draws it.",
        ),
        "m7014": ("Display processor, data and bus", "M7014. The third board of the VT11."),
        "m7800": ("Serial line interface", "M7800. Connects the terminal to a host computer."),
        "h213": (
            "Core memory stack",
            "8192 words of ferrite cores, under the plate. It keeps its contents without power.",
        ),
        "m930": ("Unibus terminator", "M930. It closes the end of the bus."),
        "g231": ("Core memory drivers", "G231. Drives the X and Y lines of the cores."),
        "g110": ("Core memory control", "G110. Timing, sense amplifiers and inhibit drivers."),
        "m7261": (
            "Processor, control",
            "M7261. Microprogram and timing of the KD11-B, the processor of the PDP-11/05.",
        ),
        "m7260": ("Processor, data path", "M7260. Registers and arithmetic of the KD11-B."),
    }

    def out(slot):
        up = (9 - slot) * 32
        return [mv(11, (-292, 0, 0), (0.2, 0.7)), *([mv(11, (0, 0, up), (0.65, 1))] if up else [])]

    for n, (name, note) in words.items():
        parts.append(P(f"module_{n}", name, new[n], out(lay.BOARDS[n][0]), note=note))
    parts += [
        P("panel_memory", "Memory shield", new["plate"], out(4), note="A bare plate beside the serial interface."),
        P("psu", "Power supply", new["psu"], [mv(12, (0, 0, 215))], ao=(1024, 1024), note="H740: 5, 15 and minus 15 volts for the modules, with a fan in front."),
        # --- cables
        P("cable_keyboard", "Keyboard cable", [coils[0]], [back(2, 590, 13, 64, (0.62, 0.92))], note="It plugs into the display and runs on to the processor inside the thick grey cable."),
        P("plug_keyboard", "Keyboard plug", [hoods[0], kc[0]], [back(1, *coil_top[1:], 34, (0, 0.15)), back(2, *coil_top[1:], -34, (0.44, 0.62))], "cable_keyboard", note="It comes out of the rear of the display."),
        P("cable_scope", "Display cable", scope, [hg(1, gt(*bend), (0, 1, 0), 6, (0.12, 0.3)), hg(2, gt(*bend), (0, 1, 0), -6, (0.92, 1)), back(1, bend.y, bend.z, 2.2, (0, 0.12)), back(1, bend.y, bend.z, 59.8, (0.28, 0.9))],
          note="Position, intensity and keyboard signals in one jacket."),
        P("cable_mains", "Mains cable", [main_low], [hg(2, foot, lean, -21.2, (0, 0.12)), hg(2, foot, lean, 21.2, (0.6, 0.75)), hg(2, foot, (1, 0, 0), -66, (0.72, 1))], note="Feeds the display. It is unplugged before the display is lifted off."),
        P("cable_desk", "Cables on the desk", [*cords, *new["bends"]], note="Mains, keyboard, serial line and the cord that feeds the processor."),
        P("pen", "Light pen", pen, [mv(1, (0, -110, 0), (0, 0.5)), hg(1, gt(0, 0, 160), (1, 0, 0), 90, (0.4, 1))],
          note="It sees the beam pass and tells the processor which line it points at."),
    ]  # fmt: skip

    def end(node, p, way, spread=(0, 0, 0)):
        return op.end(node, gt(*p), way, spread)

    sx, sz, by = cpu.rx(cpu.SLOT[0]), cpu.rz(cpu.SLOT[1]), cpu.BODY[1]
    grey = "#a6a49c"
    cables = [
        {"wires": [grey, "#8c8a84"] * 10, "r": 1.15, "a": end("connector_console", (p9[0] - 6, p9[1], p9[2]), (-1, 0, 0), (0, 2.5, 0)),
         "b": end("base", q9, (-1, 0, 0), (0, 2.5, 0))},
        {"wires": [grey, "#8c8a84"] * 10, "r": 1.15, "a": end("base", r9, (0, -1, 0), (2.5, 0, 0)), "b": end("panel_console", (r9[0], -9.2, 70), (0, 1, 0), (2.5, 0, 0))},
        {"wires": ["#b8322c", "#232325", "#e0ded4", "#3a8a50", "#d6b52e", "#3b5a9c"], "r": 0.8, "a": end("connector_scope", p3, (0, 1, 0.1), (3.4, 0, 0)), "b": end("base", (sx - 9, by - 6, sz - 2), (0, -1, 0.3), (1.6, 0, 0))},
        {"wires": ["#b8322c", "#232325"], "r": 1.3, "a": end("base", (37, 372, 50), (1, 0, 0), (0, 5, 0)), "b": end("psu", (70, 352, 70), (-1, 0, 0.6), (0, 5, 0))},
        {"wires": ["#b8322c", "#b8322c", "#232325"], "r": 1.3, "a": end("base", (37, 214, 50), (1, 0, 0), (0, 5, 0)), "b": end("psu", (62, 230, 72), (-1, 0, 0.6), (0, 5, 0))},
        {"wires": ["#b8322c", "#232325", "#b8322c", "#b8322c", "#232325"], "r": 1.3, "a": end("base", (37, 48, 50), (1, 0, 0), (0, 5, 0)), "b": end("psu", (62, 84, 72), (-1, 0, 0.6), (0, 5, 0))},
        {"wires": ["#d6b52e", "#b8322c", "#3b5a9c", "#232325"], "r": 1.0, "a": end("yoke", (dis.CX - 30, 268, dis.CZ + 30), (-0.4, 1, 0.4), (0, 0, 3)), "b": end("chassis", (-108, 336, 388), (0, 1, 0), (0, 0, 6))},
        {"wires": ["#e0ded4"], "r": 2.4, "a": end("supply_hv", (108, 256, 301), (0, -0.2, 1)), "b": end("shield", (dis.CX + 74, 165, dis.CZ + 62), (0.8, 0.2, 0.6))},
        {"wires": ["#232325", "#b8322c", "#3a8a50", "#d6b52e", "#3b5a9c"], "r": 0.9, "a": end("connector_neck", (dis.CX, 359, dis.CZ - 10), (0, 1, -0.4), (2.6, 0, 0)), "b": end("chassis", (-104, 334, 318), (1, 0.4, 0), (0, 0, 5))},
        {"wires": ["#b8322c", "#232325", "#d6b52e", "#e0ded4"], "r": 1.1, "a": end("heatsink_regulator", (lay.REGSINK[0] + 6, 330, 322), (-0.8, -0.5, 0.1), (0, 0, 4)), "b": end("board_g836", (30, 301, 420), (0.3, -1, -0.3), (4, 0, 0))},
    ]  # fmt: skip
    return {
        "parts": parts,
        "steps": STEPS,
        "replaces": ["display", "system", "cables", "screen"],
        "at": (0, 0, 0),
        "motions": [mv(1, (470, -180, 0))],  # to the right of the table and forward: the display goes to the left of it
        "cables": cables,
    }
