"""The Commodore 128 comes apart: case, keyboard, shield with its cooling fingers and the board W-7794V-0
(inside.py), in the order of the photographs of an opened machine. The board stays in one piece: its parts are
soldered, only the chips in sockets come out. Sources and what is ESTIMATE: sources.md, "Inside".
"""

import math

import bits
import openable as op
import pipeline as pl
from commodore import swatch
from machines.c128 import inside as c128_inside, model as c128, units as c128_units
from machines.c128 import case as cc
from machines.c128 import layout as lay

AT, ZB = c128.AT, lay.ZB


def open_art(a):
    from machines.c128 import inart as c128_inart

    return c128_inart.artwork(a)


def materials(a):
    return c128.materials(a) | {
        "board": pl.material("board", "#ffffff", 0.4, tex=f"{a}/c128_board.png"),
        "solder": pl.material("solder", "#ffffff", 0.38, tex=f"{a}/c128_solder.png"),
        "bits": pl.material("bits", "#ffffff", 0.46, tex=f"{a}/c128_inside.png"),
        "tin": pl.material("tin", "#a6a8a6", 0.44, 0.8),
        "zinc": pl.material("zinc", "#a2a5a2", 0.45, 0.7),
        "lid": pl.material("lid", "#d2cdbf", 0.36, 0.7),
        "frame": pl.material("frame", "#1d1d1f", 0.5),
    }


# the closed model's stand-ins: these have a real counterpart here
GONE = ("fill_shade", "fill_wall", "fill_dark", "fill_well", "fill_pcb", "fill_hood", "fill_finger")


def stem(o):
    return o.name.split(".")[0]


def closed(a, arts):
    """The closed machine without its stand-ins; the connectors, all fill_ there, are kept under their own names."""
    kit = c128.build(a, arts)
    for o in kit["groups"]["computer"]:
        if o.name.startswith("fill_") and stem(o) not in GONE:
            o.name = "conn_" + o.name[5:]
    c = op.closed(kit, "computer", "keys")
    for obs in c.values():
        for o in obs:
            o.data.transform(bits.Matrix.Translation((-AT[0], -AT[1], -AT[2])))
    return c


def middle(o):
    v = [c.co for c in o.data.vertices]
    return [(min(p[i] for p in v) + max(p[i] for p in v)) / 2 for i in range(3)]


def sort_base(obs):
    """The closed model's low half, split into (case, front screws, connectors, modulator)."""
    s = {n: [] for n in ("case", "front", "conn", "mod")}
    for o in obs:
        n = stem(o)
        if n in ("screw", "cross"):
            s["front"].append(o)
        elif n.startswith("conn_"):
            if n == "conn_key" and middle(o)[0] > 0:  # the cassette contacts stood 0.6 mm above the board
                o.data.transform(bits.Matrix.Translation((0, 0, -0.6)))
            s["mod" if n.startswith("conn_rf") or n in ("conn_can", "conn_swslot", "conn_swknob") else "conn"].append(o)
        elif n != "post":  # the two rear posts are set again where the photographs show them
            s["case"].append(o)
    return s


def open_kit(a, arts):
    c = closed(a, arts)
    m, uv, rects = materials(a), arts["in_uv"], arts["in"]
    m["plate"] = next(x for o in c["computer"] for x in o.data.materials if x.name.startswith("plate"))
    s, b, u, i = sort_base(c["computer"]), m["bits"], c128_units, c128_inside
    chips, stay = i.chips(uv, rects, b)
    i.small(stay)
    chips.pop("socket", None)
    walls, canlid = i.can(m, uv, rects)
    plug, eyelet = u.leads(uv, rects, b)
    fix = bits.Kit(uv, rects)
    u.fixings(fix, lay.SCREWS, ZB + 1.5)
    ends = bits.Kit(uv, rects)  # the two rear screws go in from below too, hidden at the corners
    for x, y in u.REAR:
        ends.at(x, y, 4.4).tube([(3.4, 0), (3.6, 1.0), (1.7, 1.2)], "solder", "z", 14)
    mid = bits.Kit(uv, rects)  # its head is up inside the post, above the dark disc that is the mouth of the hole
    mid.at(*u.MID, 12.0).tube([(3.4, 0), (3.6, 1.0), (1.7, 1.2)], "solder", "z", 14)
    keys = [o for o in c["panel_keyboard"] if stem(o) != "kbpcb"]
    parts = {
        "base": [*u.relieve(s["case"], m), *u.base_inside(m)],
        "screws_front": [*s["front"], u.thread(uv, rects, [(x, y, 4.2, 12) for x, y in u.FRONT], b)],
        "screw_middle": [mid.make("bits_mid", b), u.thread(uv, rects, [(*u.MID, 13.0, 27)], b)],
        "screws_rear": [ends.make("bits_heads", b), u.thread(uv, rects, [(x, y, 5.4, 30) for x, y in u.REAR], b)],
        "panel_lid": [*c["panel_lid"], *u.lid_inside(m), u.tongue(m)],
        "keyboard": [*keys, *u.keyboard(m, uv, rects)],
        "cable_keyboard": [*plug, *eyelet],
        "power_lamp": [u.lamp(uv, rects, b)], "cable_lamp": [u.lamp_plug(uv, rects, b)],
        "shield_top": u.shield(m), "screws_shield": [fix.make("bits_fix", b)],
        "mainboard": [i.board(m), stay.make("bits_small", b), *walls, *i.rim(m), *chips.pop("ic_logic")],
        "connectors": [*s["conn"], *i.hood(m)],
        "rf_modulator": [*i.modulator(m, uv, rects), *s["mod"]],
        "shield_can": canlid, **chips,
    }  # fmt: skip
    for obs in parts.values():
        for o in obs:  # a part's node takes its id: no object may hold that name already
            if not o.name.startswith(("bits", "caps")):
                o.name = "x_" + o.name
        swatch(obs, arts["swatch"], m["plate"])
    return {
        "parts": [part(n, obs) for n, obs in parts.items()],
        "steps": lay.STEPS,
        "replaces": ["computer", "keys"],
        "cables": cables(),
        "at": AT,
        "motions": [op.move(1, (0, 0, RISE), (0, 0.3)), op.move(2, (0, 0, -RISE), (0, 0.25)), op.move(3, (0, 80, 0), (0, 0.8))],  # back, so that the keyboard has room on the table
    }


RISE = 80.0

NAMES = {
    "base": ("Lower case", "Moulded plastic; the tall post in the middle goes through a hole in the main board."),
    "screws_front": ("Front case screws", "They hold the two halves of the case together at the front."), "screw_middle": ("Middle case screw", "Deep inside the post in the middle of the case, where it is easily missed."), "screws_rear": ("Rear case screws", "They hold the two halves of the case together at the back."),
    "panel_lid": ("Upper case", "The upper half of the case, with the opening for the keyboard."),
    "keyboard": ("Keyboard", "92 keys: the 66 of the Commodore 64, a number pad and two groups along the top."),
    "cable_keyboard": ("Keyboard plug and earth strap", "The keyboard has 25 wires; the braided strap joins its steel frame to the shield."),
    "power_lamp": ("Power lamp", "Shows that the machine is on."), "cable_lamp": ("Power lamp plug", "Joins the power lamp to the main board."),
    "shield_top": ("Top shield", "It keeps radio interference in, and its bent-down strips touch the hot chips to cool them."),
    "screws_shield": ("Shield screws", "They hold the metal shield over the main board."),
    "mainboard": ("Main board", "One board holds two computers' worth of processors and two separate video systems."),
    "connectors": ("Connectors", "Control ports, power, video, serial bus, 80-column RGBI and, under its steel hood, the cartridge slot."),
    "rf_modulator": ("RF modulator", "Puts the 40-column picture on a television channel."),
    "shield_can": ("Video shield can lid", "Under it are the two video chips; white paste carries their heat into the lid."),
    "ic_cpu": ("8502 processor", "A faster 6510: it runs at 1 or 2 MHz."),
    "ic_z80": ("Z80 processor", "It runs CP/M, and it is the first of the two to start when the power comes on."),
    "ic_mmu": ("Memory management unit", "The 8722 decides which processor runs and which memory it sees."),
    "ic_pla": ("Address logic chip", "The 8721 picks the chip that answers each address."),
    "ic_vic": ("VIC-II video chip", "Makes the 40-column picture and its sprites; the 8566 is the version for European television."),
    "ic_vdc": ("80-column video chip", "The 8563 makes the RGBI picture from memory of its own."),
    "vram": ("80-column video memory", "Two chips hold 16 KB for the 8563 alone."),
    "ic_sid": ("SID sound chip", "Three voices, as in the Commodore 64."),
    "ic_cia": ("Two 6526 interface chips", "Timers, keyboard, control ports, user port and serial bus."),
    "ic_rom": ("System ROMs", "BASIC 7.0, the system routines, the whole Commodore 64 mode and the shapes of the letters."),
    "ram": ("Memory chips", "Sixteen chips of 64 kilobits make the 128 KB; a bigger one beside them holds the text colours."),
}  # fmt: skip
AO = {"base": (1024, 1024), "panel_lid": (1024, 1024), "keyboard": (1024, 1024), "shield_top": (1024, 1024), "mainboard": (1024, 1024), "rf_modulator": (256, 256), "shield_can": (256, 256)}  # fmt: skip
PULLED = ("ic_vic", "ic_vdc", "ic_sid", "ic_cpu", "ic_z80", "ic_mmu", "ic_pla", "ic_cia", "ic_rom")
FIXED = ("connectors", "rf_modulator", "vram", "ram")
MATES = {"mainboard": (*PULLED, *FIXED)}
PARENT = {
    "keyboard": "panel_lid",
    "power_lamp": "panel_lid",
    "cable_lamp": "panel_lid",
    "cable_keyboard": "keyboard",
    "screws_shield": "shield_top",
    "shield_can": "mainboard",
    **dict.fromkeys((*PULLED, *FIXED), "mainboard"),
}
A = math.radians(cc.SLOPE)
OUT = (0, math.sin(A) * 34, -math.cos(A) * 34)  # straight off the key slope, downwards
UP, BACK, LEFT = 210.0, 270.0, -428.0
DOWN = op.move(2, (0, 0, RISE), (0, 0.25))  # they stay on the desk while the machine is lowered
MOVES = {
    # heads come down out of the lifted machine and travel forward under it; when it is lowered they lie in front of it
    "screws_front": [op.move(1, (0, 0, -76), (0.25, 0.5)), op.move(1, (0, -46, 0), (0.5, 0.8)), DOWN],
    "screw_middle": [op.move(1, (0, 0, -78), (0.25, 0.6)), op.move(1, (60, -234, 0), (0.6, 1)), DOWN],
    "screws_rear": [op.move(1, (0, 0, -78), (0.25, 0.6)), op.move(1, (0, -366, 0), (0.6, 1)), DOWN],
    # the leads come off first; their plugs hang a little lower than the case that carries them
    "cable_keyboard": [op.move(2, (0, 0, -14), (0.4, 0.7)), op.move(3, (38, 0, 0), (0.5, 0.75)), op.move(3, (0, 0, 30), (0.75, 1))],
    "cable_lamp": [op.move(2, (0, 0, -4), (0.4, 0.6)), op.move(2, (0, 58, 6), (0.75, 1))],
    "panel_lid": [op.move(2, (0, 0, UP), (0.4, 0.8)), op.move(2, (0, BACK, 0), (0.65, 1))],
    "power_lamp": [op.move(3, (0, 0, -24), (0, 0.3))],
    # off the slope, down until the caps clear the front of the case, forward, and flat on the desk
    "keyboard": [op.move(3, OUT, (0, 0.25)), op.move(3, (0, 0, -36), (0.2, 0.42)), op.move(3, (0, -BACK - 246 - OUT[1], 0), (0.38, 0.8)), op.move(3, (0, 0, 40 - UP - OUT[2]), (0.7, 1)), op.hinge(3, (0, -146, 14), (1, 0, 0), -cc.SLOPE, (0.75, 1))],
    "screws_shield": [op.move(4, (0, 0, 34), (0, 0.3))],
    "shield_top": [op.move(4, (0, 0, 120), (0.2, 0.6)), op.move(4, (LEFT, 0, 0), (0.5, 0.95)), op.move(4, (0, 0, -100), (0.8, 1))],
    # the sockets stand in the walls: left until the power switch is out of its hole, forward as far as the post allows,
    # a little up off the sloping wall and left again, then up; back over the case once everything is clear
    "mainboard": [
        op.move(5, (-1.62, 0, 0), (0, 0.12)),
        op.move(5, (0, -2.3, 0), (0.12, 0.24)),
        op.move(5, (0, 0, 3.9), (0.24, 0.34)),
        op.move(5, (-1.7, 0, 0), (0.34, 0.46)),
        op.move(5, (0, 0, 126.1), (0.46, 1)),
        op.move(5, (3.32, 2.3, 0), (0.85, 1)),
    ],
    "shield_can": [op.move(6, (0, 0, 40), (0, 0.4)), op.move(6, (358, 0, 0), (0.35, 0.9)), op.move(6, (0, 0, -50), (0.75, 1))],
    **{i: [op.move(7, (0, 0, 46), (j * 0.05, 0.5 + j * 0.05))] for j, i in enumerate(PULLED)},
}  # fmt: skip


def part(i, obs):
    name, note = NAMES[i]
    return op.Part(
        i,
        name,
        obs,
        MOVES.get(i, []),
        PARENT.get(i),
        AO.get(i),
        MATES.get(i, ()),
        ("key",) if i == "keyboard" else (),
        note,
    )


def cables():
    """Loose leads: 25 wires of the keyboard, three of the lamp, the braided earth strap."""
    (x, y), (lx, ly), (ex, ey) = lay.CN5, lay.CN13, lay.EARTH
    q = cc.on_slope(lay.CLIP[0], lay.CLIP[1] - 4, -15)
    e = cc.on_slope(203.5, 92, -11.5)
    lamp = cc.on_slope(-191.7, 7, -7.4)
    return [
        {"wires": [c128_units.WIRES[i * 7 % 10] for i in range(25)], "r": 0.62, "a": op.end("cable_keyboard", (x, y + 1.6, ZB + 19), (-0.11, 0.98, 0.16), (0, 1.27, 0)), "b": op.end("keyboard", q, (0.34, 0.78, -0.53), (0.4, 0, 0)), "reach": [75, 17]},
        {"wires": ["#b03026", "#dcd6c4", "#1c1c1e"], "r": 0.6, "a": op.end("cable_lamp", (lx, ly, ZB + 14.4), (0, 0, 1), (0, 2.54, 0)), "b": op.end("power_lamp", lamp, (0, -0.4, -1), (2.54, 0, 0))},
        {"wires": ["#a9aaa8", "#c3c4c1", "#a9aaa8"], "r": 1.0, "a": op.end("cable_keyboard", (ex + 1.4, ey + 9.6, ZB + 2.8), (0, 1, 0.3), (1.2, 0, 0)), "b": op.end("keyboard", e, (1, 0, -0.2), (0, 1.2, 0))},
    ]  # fmt: skip


__all__ = ["open_art", "open_kit"]
