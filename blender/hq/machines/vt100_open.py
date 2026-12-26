"""The VT100 terminal as separate parts with their motions: what goes where, and in which step.

The closed model's own objects are sorted into the real parts by name; the insides come from vt100_inside.py.
Desk frame, millimetres.  The keyboard is a unit of its own: vt100_keyboard.py.
"""

import openable as op
from machines import vt100_boards as vb
from machines import vt100_inside as vi
from machines import vt100_layout as lay
from machines import vt100_tube as vt
from machines.vt100_inside_art import open_art

PORTS = (
    "portplate",
    "dflange",
    "dshell",
    "dpin",
    "jackpost",
    "jackhole",
    "bnc",
    "bncflange",
    "bncfoot",
    "bncinside",
    "bncpin",
    "bnclug",
    "jack",
)
SUPPLY = ("supplypanel", "iecflange", "iec", "blade", "rivet", "d_caution", "panscrew", "d_cross", "voltswitch", "d_volts", "fusecap",
          "fuseface", "d_fuse", "togglenut", "toggle")  # fmt: skip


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


def terminal(a, arts, closed, term):
    m = vi.metals(a)
    uv, rects, br = arts["in_uv"], arts["in_rects"], arts["in_boards"]
    sys, top, door, glass = closed["terminal"], closed["panel_top"], closed["panel_door"], closed["screen"]
    ports, sup, pops, brass = take(sys, *PORTS), take(sys, *SUPPLY), take(sys, "popper"), take(sys, "d_brass")
    edge = take(sys, "tube_edge")
    screws = take(door, "doorscrew", "d_slot")
    outside = [*sys, *top, *door, *ports, *sup, *pops, *brass, *edge, *screws]
    new = {
        "base": vi.base_inside(m, arts), "chassis": vi.chassis(m, uv, rects), "top": vi.top_inside(m),
        "main": vb.mainboard(m, br, uv, rects), "avo": vb.video(m, br, uv, rects), "mon": vb.monitor(m, br, uv, rects),
        "psu": vi.supply(m, uv, rects, br), "crt": vt.crt(m, uv, rects), "screws": vt.tube_screws(m, uv, rects),
        "fly": vt.flyback(m, uv, rects), "flyplug": vt.flyback_plug(m, uv, rects), "anode": vt.anode_cap(m, uv, rects),
        "neck": vt.neck_socket(m, uv, rects), "yoke": vt.yoke_plugs(m, uv, rects), "j101": vt.edge_plug(m, uv, rects),
        "plug": vt.main_plug(m, uv, rects), "frame": vi.card_frame(m, uv, rects), "pull": vi.plungers(m, uv, rects),
    }  # fmt: skip
    mine = [o for v in new.values() for o in v]
    vi.shift(mine, term)
    share([*outside, *glass], mine)

    def end(node, at, out, spread):
        return op.end(node, tuple(p + q for p, q in zip(at, term, strict=True)), out, spread)

    P, mv = op.Part, op.move
    screen = "The picture tube: 12 inches, white phosphor. It shows 24 lines of 80 or 132 characters."
    parts = [
        P("base", "Lower cover", [*sys, *new["base"]], ao=(1024, 1024), note="Moulded plastic. The rubber feet and the air screens belong to it."),
        P("panel_door", "Access cover", door, [mv(1, (0, 130, 0), (0.25, 0.75)), mv(1, (430, 0, 0), (0.6, 1))], ao=(512, 512),
          note="The only part a user had to remove, to fit options or change a board."),
        P("screws_door", "Captive screws", screws, [mv(1, (0, 9, 0), (0, 0.3))], "panel_door", note="They stay in the cover when loosened."),
        P("mainboard", "Terminal controller board", [*new["main"], *ports],
          [mv(2, (0, 290, 0), (0, 0.5)), mv(2, (250, 0, 0), (0.45, 0.8)), mv(2, (0, -300, 0), (0.7, 1))],
          note="8080 processor, program and character memory, video timing and all the ports on one card."),
        P("avo", "Advanced video board", new["avo"], [mv(3, (95, 0, 0))], "mainboard",
          note="An option: more lines of 132 characters, bold, blink and underline, and four sockets for program memory."),
        P("fasteners", "Pop fasteners", pops, [mv(4, (0, 0, -9))], note="Two under the front lip and two at the rear edge hold the top cover."),
        P("panel_top", "Top cover", [*top, *new["top"]], [mv(5, (0, -4, 0), (0, 0.1)), mv(5, (0, 0, 345), (0.03, 0.45)), mv(5, (0, 536, 0), (0.4, 0.85)), mv(5, (0, 0, -420), (0.8, 1))],
          ao=(1024, 1024), note="The black front moulding is fixed to it; the picture tube stays behind."),
        P("chassis", "CRT chassis", [*new["chassis"], *brass], [mv(8, (0, -2, 0), (0.1, 0.2)), mv(8, (0, 0, 200), (0.15, 1))], ao=(1024, 1024),
          note="Yellow-chromated steel. It carries the tube, the supply and the card frame. There is no fan: air rises through the holes."),
        P("fasteners_chassis", "Chassis plungers", new["pull"], [mv(8, (0, 0, 3), (0, 0.12))], "chassis",
          note="Pulled up, they let go of four posts in the base."),
        P("crt", "Picture tube", [*new["crt"], *edge], [mv(11, (0, -235, 0), (0.25, 1))], "chassis",
          note="The bulb is under vacuum and its coating stores a high-voltage charge."),
        P("screen", "Screen", glass, [], "crt", note=screen),
        P("screws_crt", "Tube screws", new["screws"], [mv(11, (0, -40, 0), (0, 0.3))], "crt", note="Four screws hold the picture tube in the chassis."),
        P("monitor_board", "Monitor board", new["mon"],
          [mv(6, (-17, 0, 0), (0.3, 0.45)), mv(6, (0, 199, 0), (0.45, 1))], "chassis", note="Deflection and video amplifiers of the display."),
        P("connector_neck", "Neck socket", new["neck"], [mv(6, (0, 34, -6), (0, 0.28))], "monitor_board", note="Sits on the pins at the end of the tube and feeds its electron gun."),
        P("connector_yoke", "Yoke plugs", new["yoke"], [mv(6, (0, 14, -2), (0, 0.14)), mv(6, (9, 16, -3), (0.12, 0.28))], "monitor_board", note="Yellow, red, blue and brown, on tabs 1 to 4."),
        P("connector_edge", "Monitor edge connector", new["j101"], [mv(6, (0, 0, 16), (0, 0.28))], "chassis", note="Joins the monitor board to its wiring."),
        P("flyback", "Flyback transformer", new["fly"], [mv(7, (28, 0, 0), (0.14, 0.3)), mv(7, (0, 0, 130), (0.3, 1))], "chassis",
          note="Makes the high voltage for the tube."),
        P("connector_flyback", "Flyback plug", new["flyplug"], [mv(6, (-52, 0, 0), (0, 0.28)), mv(7, (-20, 0, 30))], "flyback", note="Joins the flyback transformer to the monitor board."),
        P("connector_anode", "Anode lead", new["anode"], [mv(7, (0, 6, 22), (0, 0.14)), mv(7, (-30, 0, 20), (0.3, 1))], "flyback",
          note="Discharge the tube before this comes off."),
        P("psu", "Power supply", [*new["psu"], *sup], [mv(9, (-330, 0, 0))], "chassis", ao=(512, 512),
          note="H7831. Switch, fuse, voltage selector and mains inlet come out with it."),
        P("card_frame", "Card frame", new["frame"], [mv(10, (14, 0, 0), (0.2, 0.4)), mv(10, (0, 0, 10), (0.4, 0.55)), mv(10, (136, 0, 0), (0.5, 1))], "chassis",
          note="Bent steel rods with rails: a cage for one board and an option."),
        P("connector_main", "Controller edge connector", new["plug"], [mv(10, (0, -24, 0), (0, 0.25))], "chassis",
          note="22 contacts. A wire harness does the work of a backplane."),
    ]  # fmt: skip
    ax = vt.on_axis
    jy, jz, jx = vt.JY, vt.JZ, vt.JX
    f = vt.FLY
    lead = ("#d2b232", "#6a4630", "#64407e", "#b0302a", "#26262a", "#2f7a4a", "#d2b232")
    cables = [
        {"wires": list(vi.HARNESS), "r": 1.0, "a": end("connector_main", (lay.FACE_X - 6, 61.5, 104), (-1, 0.02, 0), (0, 0, -4.2)),
         "b": end("chassis", (vi.X1 + 2, vi.Y0 - 1, 104.3), (1, -0.2, 0), (0, 0, -4.2))},
        {"wires": list(lead), "r": 1.0, "a": end("connector_flyback", (jx - 11.5, jy, jz), (-0.992, 0.018, 0.123), (0, 3.4, 0)),
         "b": end("flyback", (f[0] - 5, f[1] + 27, f[2] - 45), (0.67, -0.026, -0.742), (0, 0.6, 2.2)), "reach": [109, 58]},
        {"wires": ["#c23430"], "r": 2.2, "a": end("connector_anode", ax(110.7, -24, 108.5), (-1, 0.55, 0), (0, 0, 0)),
         "b": end("flyback", (f[0] + 20, f[1] - 36, f[2] - 6), (0.25, -1, 0.15), (0, 0, 0))},
        {"wires": ["#1d1d1f", "#b0302a", "#2f7a4a", "#d2b232", "#4a5ea0"], "r": 0.95, "a": end("connector_neck", ax(262), (0, 0.8, -0.6), (3, 0, 0)),
         "b": end("monitor_board", (56, 232, 196), (-1, 0.1, 0.1), (0, 3.6, 0))},
        {"wires": ["#d2b232", "#b0302a", "#4a5ea0", "#6a4630"], "r": 1.05, "a": end("connector_yoke", ax(214, 39, 5), (0.3, 1, 0), (0, 0, 9)),
         "b": end("monitor_board", (66, 306, 206), (-1, 0.3, 0), (0, 5, 3))},
        {"wires": ["#6a4630", "#d87838", "#2f7a4a", "#e2e0d6", "#1d1d1f", "#8a8c8e"], "r": 0.95,
         "a": end("connector_edge", (lay.MON_X + 4.5, lay.MON_Y0 + 118, lay.MON_TOP + 6), (0.5, 0, 1), (0, 6.5, 0)),
         "b": end("chassis", (vi.X1 - 2, 271, 272), (-0.6, 0, 0.5), (0, 3.6, 0))},
    ]  # fmt: skip
    return {"parts": parts, "steps": vi.STEPS, "replaces": ["terminal", "screen"], "at": (0, 0, 0), "cables": cables}


__all__ = ["open_art", "terminal"]
