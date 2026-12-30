"""The VIP7801 as separate parts with their motions: what goes where, and in which step.

The closed model's own objects are sorted into the real parts by name; the insides come from the vip7801_* modules named
below.  Desk frame, millimetres.  What is known and what is ESTIMATE: sources.md, "Inside".
"""

import bits
import geo
import openable as op
from machines.vip7801 import inside as vi
from machines.vip7801 import kbd as vb
from machines.vip7801 import keys as vk
from machines.vip7801 import logic as vl
from machines.vip7801 import rear
from machines.vip7801 import tube as vt
from machines.vip7801.case import CA, SA
from machines.vip7801.inart import open_art
from machines.vt100.open import base, share, take

STEPS = [
    "Turn the terminal and unplug the mains cord and the keyboard",
    "Undo one screw and pull out the power supply",
    "Press the catch and slide out the logic unit",
    "Undo two screws and lift off the hood",
    "Snap off the small lid and pull the character memory",
    "Take out one screw and open the logic unit",
    "Unplug the picture tube and lift it out",
    "Lift the keyboard's top and take out the key switches",
]
POWER = (
    "quarter",
    "quarterslot",
    "funnel",
    "swplate",
    "rocker",
    "d_on",
    "d_power",
    "d_off",
    "d_volt",
    "inplate",
    "incup",
    "inback",
    "pin",
    "bail",
)
MAINS = (136.4, 545.6, -21.4)  # where the mains cord reaches the desk
BOTTOM = ("cheek", "latch", "sill", "sillnotch")
SOCKETS = ("trayplate", "frameline", "dip", "d_dip", "slidehole", "slide", "ear", "post", "posthole", "dshell", "d_pins25", "d_pins15", "d_holes25",
           "d_s1", "d_test", "d_l1", "d_s2", "d_s3", "d_s4", "d_j1", "d_j2", "d_j3", "d_kbd", "d_prt", "d_dat")  # fmt: skip


PSU_DOWN = -101.2
LEAD_TILT, LEAD_DOWN = -24.8, -276.0  # lays socket and cup of the tube on the desk
DROP = 22.4  # from the slides down to the desk


def low(o):
    return min(v.co.z for v in o.data.vertices)


def mid(o, i):
    q = [v.co[i] for v in o.data.vertices]
    return (min(q) + max(q)) / 2


def trim(obs, term):
    """Material that nobody sees but that would stop the logic unit on its way out."""
    x, y, z = term
    for o in obs:
        if base(o) == "trayplate":
            geo.cut(o, [geo.box("s", (500, 20, 20), (x, rear.TRAY + y, 64.4 + z), None, 0)], o.data.materials[0])
            geo.cut(o, [geo.box("s", (500, 20, 20), (x, rear.TRAY + y, z - 17.2), None, 0)], o.data.materials[0])
        elif base(o) == "floor":
            geo.cut(o, [geo.box("s", (500, 40, 20), (x, 453 + y, z - 5), None, 0)], o.data.materials[0])
        elif base(o) == "pan":
            geo.cut(o, [geo.box("s", (500, 40, 20), (x, 455 + y, z - 2.8), None, 0)], o.data.materials[0])


def key_cord(m, start):
    """The closed model's cord as far as the left side of the cabinet; the loose end from there follows the plug."""
    x, y, z = start
    r = 3.1
    path = [
        (x, y - 3, z),
        (x, y + 6, z),
        (x - 12, y + 15, r + 1),
        (x - 50, y + 17, r),
        (x - 92, y + 24, r),
        (x - 112, y + 56, r),
        (x - 116, y + 150, r),
        (x - 113, y + 280, r),
        (x - 112, y + 390, r),
    ]
    return [geo.tube("kcord", path, r, m["cord"], 10, 7)], path[-1]


def mains_end(m, term):
    """The mains cord from where it reaches the desk to its plug, and that place; the rest hangs loose from the connector."""
    x, y = rear.CX - 95, 560.0
    f = 3.6 - term[2]
    path = [MAINS, (126.5, 550.6, f), (x + 48, y - 2, f + 2), (x + 34, y, f + 7.4), (x + 20, y, f + 7.4)]
    return geo.move(geo.tube("mains", path, 3.5, m["cord"], 12, 8), term)


def shanks(m, uv, rects):
    """Threads of the two hood screws, out of sight behind the panel."""
    k = bits.Kit(uv, rects)
    for s in (-1, 1):
        k.at(s * 184, 0, 210).tube([(1.4, 424), (1.9, 424.6), (1.9, 434.5)], "tin", "y", 10)
    return [k.make("bits_shanks", m["bits"])]


def open_kit(a, arts):
    from machines.vip7801 import model as vip7801

    c = op.closed(vip7801.build(a, arts), "terminal", "keyboard", "cables")
    term, keys = vip7801.TERM, vip7801.KEYS
    sys, hood, cords, glass = c["terminal"], c["panel_hood"], c["cables"], c["screen"]
    have = {q.name.split(".")[0]: q for obs in c.values() for o in obs for q in o.data.materials if q}
    m = vi.metals(have, a)
    uv, rects, br = arts["in_uv"], arts["in_rects"], arts["in_boards"]

    edge, lamps = take(sys, "tube_edge"), take(sys, "lamphole")
    lamps.sort(key=low)
    power = [*take(sys, *POWER, "lampsupply"), lamps[1]]
    bottom, sockets = take(sys, *BOTTOM), [*take(sys, *SOCKETS, "lamptest"), lamps[0]]
    screws = take(sys, "screw")
    fixed = take(sys, "panel")
    fixed, back_of_psu = vi.split_at(fixed[0], term)
    behind = [fixed, *take(sys, "rib", "well", "letter")]
    trim([*sys, *sockets], term)
    relief = sorted(take(cords, "relief"), key=lambda o: mid(o, 0))
    kplug = [*take(cords, "kplug", "thumb"), relief[0]]
    grommet = take(cords, "grommet")
    for o in take(cords, "kcord"):
        geo.bpy.data.objects.remove(o)
    kcord, tail = key_cord(m, vip7801.plus(vk.EXIT, keys))
    inlet = [*take(cords, "c13"), relief[1]]
    for o in take(cords, "mains"):
        geo.bpy.data.objects.remove(o)
    mains = [*cords, mains_end(m, term)]
    old_plate = take(c["keyboard"], "switchplate")
    for o in old_plate:
        geo.bpy.data.objects.remove(o)
    caps = [o for o in c["keyboard"] if o.name.startswith("caps")]
    foot = [o for o in c["keyboard"] if o not in caps]

    new = {
        "base": [*vi.base_inside(m, uv, rects), vi.seam_shade(m), vi.foot_shade(m)], "chassis": [*vi.chassis(m, uv, rects), vi.rear_shade(m)], "hood": [vi.hood_shade(m)],
        "psu": vi.supply(m, uv, rects), "lower": vl.lower(m, uv, rects), "upper": vl.upper(m), "lid": vl.rom_cover(m, uv, rects), "rom": vl.rom(m, uv, rects),
        "screw": vl.screw(m, uv, rects), "board": vl.board(m, br, uv, rects), "crt": vt.crt(m, uv, rects), "mon": vt.monitor(m, br, uv, rects), "leads": vt.leads(m, uv, rects), "screws": shanks(m, uv, rects),
    }  # fmt: skip
    for obs in new.values():
        vi.shift(obs, term)
    kb = {"sw": vb.switches(m, br, uv, rects), "end": vb.cord_end(m, uv, rects)}
    for obs in kb.values():
        vi.shift(obs, keys)
    share([o for obs in c.values() for o in obs] + glass, [o for obs in (*new.values(), *kb.values()) for o in obs])

    def end(node, at, out, spread=(0, 0, 0)):
        return op.end(node, tuple(p + q for p, q in zip(at, term, strict=True)), out, spread)

    P, mv = op.Part, op.move

    def out(*rest):
        """The logic unit leaves in one piece, then does its own thing."""
        return [mv(3, (0, 440, 0), (0, 0.8)), mv(3, (0, 0, -DROP), (0.8, 1)), *rest]

    ax, way, plus = vt.at, vt.way, vip7801.plus
    up, back = (0, SA * 345, CA * 345), (0, -SA * 345, -CA * 345 - 24.8)
    aside = [
        mv(1, (0, 460, 0), (0.5, 0.75)),
        mv(1, (-470, 0, 0), (0.7, 0.95)),
    ]  # the mains cord, to the free corner in front
    # In the museum a wall stands close behind.  The unit first turns its rear to the left, where the table has room for
    # what is drawn out of it, and moves to the right.
    turn = [op.hinge(1, (0, 0, 0), (0, 0, 1), 90, (0, 0.5)), mv(1, (320, 66, 0), (0, 0.5))]
    parts = [
        P("base", "Cabinet front and base", [*sys, *new["base"]], ao=(1024, 1024),
          note="Two slides on the side walls carry the logic unit, and a fixed connector at the front takes its contacts. How the tube is fastened to the front is an estimate."),
        P("chassis", "Metal chassis", [*behind, *new["chassis"]], ao=(1024, 1024),
          note="Drawn after Honeywell's patents of 1981: a rail for the power supply and a bundle of wires from its connector to the base. The exact outline is an estimate."),
        P("panel_hood", "Hood", [*hood, *new["hood"]], [mv(4, up, (0.2, 0.55)), mv(4, (0, 835, 0), (0.55, 0.8)), mv(4, back, (0.8, 1))], ao=(1024, 1024),
          note="Roof and sides in one moulding, with a row of air slots. That it lifts off this way is an estimate."),
        P("screws_hood", "Hood screws", [*screws, *new["screws"]], [mv(4, (0, 46, 0), (0, 0.15)), mv(4, (0, 0, -231.6), (0.12, 0.3))], note="One in each upper corner of the black rear panel."),
        P("cable_inlet", "Mains connector", inlet, [*aside, mv(1, (0, 0, -131.7), (0.6, 0.8))],
          note="In Honeywell's patent the plug traps the wire handle of the power supply, so nobody can pull out a live unit. An earlier version had a finger hole instead."),
        P("cable_mains", "Mains cord", mains, aside, note="A moulded cord with a three-pin plug. Its look is an estimate."),
        P("cable_plug", "Keyboard plug", kplug, [mv(1, (0, 55, 0), (0.55, 0.7)), mv(1, (-250, -32, -46.8), (0.7, 0.9)), op.hinge(1, (rear.J1, rear.TRAY + 20 + term[1], 60), (0, 0, 1), 180, (0.75, 1))], note="25 pins, held by two thumbscrews."),
        P("cable_keyboard", "Keyboard cord", [*kcord, *grommet], note="It runs from the keyboard round the cabinet to the socket marked KEYBOARD at the rear."),
        P("psu", "Power supply", [back_of_psu, *power, *new["psu"]], [mv(2, (0, 330, 0), (0, 0.55)), mv(2, (130, 0, 0), (0.55, 0.8)), mv(2, (0, 0, PSU_DOWN), (0.75, 1))], ao=(512, 512),
          note="Switch, mains inlet and supply in one closed box that plugs into the chassis, as in Honeywell's patent drawing. One screw holds it. What is inside the box is not known."),
        P("logic_cover", "Logic unit, upper half", new["upper"], out(mv(6, (0, 0, 66), (0.25, 0.45)), mv(6, (-402, 0, 0), (0.45, 0.8)), mv(6, (0, 0, -96.7), (0.8, 1))), ao=(1024, 1024),
          note="Follows the patent drawing: plastic with cooling slots, and square holes where metal springs on the board touch the chassis."),
        P("panel_memory", "Memory lid", new["lid"], out(mv(5, (0, 0, 60 + DROP), (0, 0.25)), mv(5, (284, 0, 0), (0.25, 0.5)), mv(5, (0, 0, -15.7), (0.5, 0.6))),
          note="A small window, so that the character set can be changed without opening the unit."),
        P("ic_characters", "Character memory", new["rom"], out(mv(5, (0, 0, 130), (0.55, 0.7)), mv(5, (283, -80, 0), (0.7, 0.9)), mv(5, (0, 0, -35.9), (0.9, 1))),
          note="A plug-in card of read-only memory that holds the shape of every letter on the screen."),
        P("screw_logic", "The one screw", new["screw"], out(mv(6, (0, 0, 150 + DROP), (0, 0.2)), mv(6, (270, 0, 0), (0.2, 0.35)), mv(6, (0, 0, -64.6), (0.35, 0.45))), note="A single screw holds the two halves of the logic unit together."),
        P("mainboard", "Logic board", [*sockets, *new["board"]], out(mv(6, (0, 0, 85), (0.6, 1))), ao=(1024, 1024),
          note="The VIP7801 had one logic board with a Motorola 6800 processor. The outline follows the patent; the number, kinds and places of the chips are reconstructed."),
        P("logic_base", "Logic unit, lower half", [*bottom, *new["lower"]], out(), ao=(1024, 1024),
          note="A ribbed plastic tray with runners on its sides. A springy catch in the middle of the rear edge locks it into the terminal."),
        P("crt", "Picture tube", [*new["crt"], *edge],
          [mv(7, (0, 84 * CA, -84 * SA), (0.3, 0.5)), mv(7, (0, SA * 260, CA * 260), (0.5, 0.65)), mv(7, (-480, 0, 0), (0.65, 0.82)), mv(7, (130, -330, 0), (0.75, 0.9)),
           op.hinge(7, (0, -40, 99), (1, 0, 0), -14, (0.8, 1)), mv(7, (0, 0, -77.8 - CA * 260), (0.85, 1))], ao=(512, 512),
          note="12 inches across. The copper coil round its neck steers the beam. The glass behind the front and the coil are reconstructed."),
        P("screen", "Screen", glass, [], "crt", note="24 lines of 80 characters, and a line for messages."),
        P("cable_tube", "Tube leads", new["leads"],
          [mv(7, (0, 28 * CA, -28 * SA), (0, 0.1)), mv(7, (0, 7, 140), (0.1, 0.24)), mv(7, (-215, 0, 0), (0.24, 0.38)), op.hinge(7, plus(ax(255), term), (0, 1, 0), LEAD_TILT, (0.36, 0.5)),
           mv(7, (-156, -27, 0), (0.36, 0.5)), mv(7, (0, 0, LEAD_DOWN), (0.48, 0.64))], note="The rubber cup brings the high voltage to the glass; the white socket feeds the neck. Reconstructed."),
        P("monitor_board", "Monitor board", new["mon"], [mv(7, (0, 0, 140), (0.1, 0.24)), mv(7, (-215, 0, 0), (0.24, 0.38)), op.hinge(7, (-184, 325 + term[1], 120), (0, 0, 1), -90, (0.38, 0.52)),
          mv(7, (-90, 90, -235.5), (0.42, 0.58))],
          note="Drives the tube and makes its high voltage. Reconstructed after the older VIP7200; the patents do not show it."),
        P("keyboard", "Keyboard base", [*foot, *kb["end"]], ao=(512, 512), note="The black foot. Its four posts are an estimate."),
        P("panel_keytop", "Keyboard top", c["panel_keytop"], [mv(8, (0, 0, 22), (0, 0.12)), mv(8, (0, -24, 0), (0.12, 0.28)), mv(8, (0, 0, 180), (0.28, 0.65)), mv(8, (0, -22, 0), (0.42, 0.6))], ao=(512, 512), note="One pale moulding with the write-on labels for the function keys."),
        P("keyswitches", "Key switches", [*caps, *kb["sw"]], [mv(8, (0, 0, 70), (0.6, 1))], ao=(1024, 512), planar=("key",),
          note="108 keys on one black plate, with the circuit board under it. Modelled after photos of the later VIP7300 keyboard."),
    ]  # fmt: skip
    cables = [
        {"wires": ["#1c1c1d"], "r": 3.1, "a": op.end("cable_keyboard", tail, (0.02, 1, 0), (0, 0, 0)), "b": end("cable_plug", (rear.J1, rear.TRAY + 44, rear.JZ), (0, 1, 0))},
        {"wires": ["#1c1c1d"], "r": 3.5, "a": end("cable_inlet", (rear.CX, rear.face_y(114) + 40, rear.CZ - 0.3), (0, 1, 0)), "b": end("cable_mains", MAINS, (0.873, -0.488, 0)), "reach": [50, 34]},
        {"wires": ["#b0302a"], "r": 2.2, "a": end("cable_tube", vt.ANODE, way(-1, 0.5, 0.1)), "b": end("monitor_board", vt.mon_at(56, 74, 48), (1, 0, 0.2)), "reach": [30, 30]},
        {"wires": ["#1d1d1f", "#b0302a", "#2f7a4a", "#d2b232", "#4a5ea0"], "r": 0.95, "a": end("cable_tube", vt.SOCKET, way(0, 1, -0.1), (2.4, 0, 0)),
         "b": end("monitor_board", vt.mon_at(140, 8, 9), (1, 0.1, 0), (0, 3.6, 0)), "reach": [40, 50]},
        {"wires": ["#d2b232", "#b0302a", "#4a5ea0", "#6a4630"], "r": 1.05, "a": end("cable_tube", vt.COIL, way(-1, 0.3, 0), (0, 0, 3)),
         "b": end("monitor_board", vt.mon_at(172, 84, 9), (1, 0, 0.1), (0, 0, 4.5)), "reach": [30, 75]},
        {"wires": ["#8a8c8e", "#d87838", "#1d1d1f", "#e2e0d6"], "r": 0.95, "a": end("chassis", (-120, 250, 71), (0, 0.2, 1), (2.4, 0, 0)),
         "b": end("chassis", vt.mon_at(108, 8, 9), (1, 0, 0), (0, 4.5, 0)), "reach": [18, 22]},
    ]  # fmt: skip
    return {
        "parts": parts,
        "steps": STEPS,
        "replaces": ["terminal", "keyboard", "cables", "screen"],
        "at": (0, 0, 0),
        "cables": cables,
        "motions": turn,
    }


__all__ = ["open_art", "open_kit"]
