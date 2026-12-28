"""The DN3500 taken apart in a service man's order: cover, drives, supply, fan, memory, cards, main board, its two gold chips. The order is an
ESTIMATE from how the parts lie over one another in the photo; the manual gives none. Sources: dn3500.sources.md."""

import commodore as cbm
import openable as op
import pipeline as pl

from machines import dn3500_board as plan
from machines import dn3500_boards as boards
from machines import dn3500_dim as dim
from machines import dn3500_units as units
from machines.h500_open import limits, way

STEPS = [
    "Draw the cover forward and lift it off",
    "Lift the sheet off the drives, pull the plug of the lamp board and draw its lead out through the window",
    "Pull the plugs off the drives and draw both drives out to the front",
    "Take off the fan guard and lift out the power supply with its leads",
    "Lift out the middle fan",
    "Take out the battery, the bracket and the three memory boards",
    "Lift the cards out of their slots, then their guides",
    "Lift out the main board",
    "Take the processor and the floating point chip out of their sockets",
]
B, S = (1024, 1024), (512, 512)
NAMES = {
    "frame": ("Chassis", "Seven slots at the left, the drives at the right. The mains sockets and the power switch stay in the rear sheet.", B),
    "cover": ("Cover", "The painted sheet and the plastic front come off together.", B),
    "bay_cover": ("Drive cover", "Plated sheet over both drives. The label warns in several languages to leave the battery to trained staff.", S),
    "lamp_board": ("Lamp board", "The five lights of the front: power, and A to D, which software sets.", None),
    "lamp_plug": ("Lamp plug", "Its lead goes through a window in the front sheet.", None),
    "floppy": ("Floppy drive", "Takes 5.25-inch diskettes. The lever holds the diskette in place.", S),
    "winchester": ("Winchester disk", "A full-height 5.25-inch hard disk with the ESDI interface. Inside the closed box its look is our estimate.", S),
    "disk_plugs": ("Drive cables", "Three black cables from the drives to the disk card.", None),
    "power_plugs": ("Drive power plugs", "They bring current from the supply to both drives.", None),
    "guard": ("Fan guard", "Wire rings that keep fingers out.", None),
    "supply": ("Power supply", "Made by Astec. It feeds the board and the drives and has a fan of its own.", S),
    "fan_mid": ("Middle fan", "Blows across the cards. Its red plug is on the way to the board.", S),
    "fan_plug": ("Fan plug", "Joins the fan to the main board.", None),
    "battery": ("Battery", "Keeps the clock and calendar running while the power is off.", None),
    "mem_bracket": ("Memory bracket", "Holds the memory boards at the front.", None),
    "mem1": ("Memory board 1", "Stands on edge, with a metal rail along its top.", None),
    "mem2": ("Memory board 2", "Alike.", None),
    "mem3": ("Memory board 3", "Alike. The fourth socket is empty.", None),
    "card_disk": ("Disk card", "The cables of the drives end here. Its 50-way socket at the rear is for an outside unit.", S),
    "card_ring": ("Domain ring card", "Apollo's own network: the computers sit on a ring of cable and hand a token round.", S),
    "card_color": ("Color graphics card", "Makes the picture. Three contacts carry red, green and blue to the display.", S),
    "card_other": ("Card with a 37-way socket", "We could not find out what this card does.", S),
    "blanks": ("Slot covers", "Slots 1, 4 and 5 are free.", None),
    "guides": ("Card guides", "Seven pairs of grooves for the free ends of the cards.", None),
    "main": ("Main board", "Processor, memory sockets, clock, serial ports and the seven slots, of the kind the IBM PC AT had.", B),
    "cpu": ("68030 processor", "Motorola's processor, here at 25 MHz, with memory management on the chip.", None),
    "fpu": ("68882 floating point chip", "Calculates with fractions beside the processor.", None),
}  # fmt: skip
INSIDE_OF = {"cpu": "main", "fpu": "main", "lamp_plug": "lamp_board", "power_plugs": "supply", "fan_plug": "fan_mid"}
LAID = [((0, 1, 0), -90)]  # a board laid down with its parts up


def ways(box):
    def w(n, step, a, b, first, to, turns=(), **k):
        return way(n, step, a, b, box[n], first, to, turns, **{"high": 260.0, **k})

    out = {
        "frame": [],
        "cover": w("cover", 1, 0, 1, [(0, -90, 0)], (0, 600)),
        "bay_cover": w("bay_cover", 2, 0, 0.6, [(0, 0, 60)], (400, 330)),
        "lamp_board": w("lamp_board", 2, 0.45, 1, [(0, -45, 0)], (120, -680)),
        "floppy": w("floppy", 3, 0.18, 0.62, [(0, -250, 0), (250, 0, 0)], (410, -130), high=0),
        "winchester": w("winchester", 3, 0.55, 1, [(0, -260, 0)], (410, 100), high=170),
        "lamp_plug": [op.move(2, (0, 0, 98), (0.1, 0.32)), op.move(2, (36, 0, 0), (0.28, 0.46))],
        "power_plugs": [op.move(3, (0, 20, 0), (0.05, 0.18))],
        "fan_plug": [op.move(5, (0, 0, 24), (0, 0.18))],
        "disk_plugs": [op.move(3, (0, 22, 0), (0, 0.16)), *w("disk_plugs", 7, 0.12, 0.74, [(0, 0, 150)], (400, -420))],
        "guard": w("guard", 4, 0, 0.4, [(0, 50, 0)], (640, -140)),
        "supply": w("supply", 4, 0.35, 1, [(0, 0, 120)], (640, 330)),
        "fan_mid": w("fan_mid", 5, 0, 1, [(0, -5, 0), (0, 0, 130)], (620, 150)),
        "battery": w("battery", 6, 0, 0.3, [(0, 0, 110)], (560, -20)),
        "mem_bracket": w("mem_bracket", 6, 0.1, 0.4, [(0, 0, 80)], (620, -260)),
        "blanks": w("blanks", 7, 0, 0.35, [(0, 0, 150)], (-400, 400)),
        "guides": w("guides", 7, 0.72, 1, [(0, 0, 120)], (-520, -520)),
        "main": w("main", 8, 0, 1, [(0, -9.6, 0), (0, 0, 180)], (0, -400)),
    }
    for i, n in enumerate(("mem1", "mem2", "mem3")):
        out[n] = w(n, 6, 0.3 + 0.12 * i, 0.72 + 0.14 * i, [(0, 0, 150)], (-600 + 125 * i, -260), LAID)
    # the disk card goes to the side of the drives, so that its cables stay clear of the chassis
    for i, (n, to) in enumerate(
        (("card_disk", (250, -410)), ("card_ring", (-380, 70)), ("card_color", (-525, 70)), ("card_other", (-670, 70)))
    ):
        out[n] = w(n, 7, 0.12 * i + 0.1, 0.12 * i + 0.62, [(0, 0, 170)], to, LAID)
    for i, n in enumerate(("cpu", "fpu")):
        out[n] = [
            op.move(9, (0, 0, 60), (0.3 * i, 0.3 * i + 0.3)),
            op.move(9, (0, -180 - 45 * i, 0), (0.3 * i + 0.3, 0.3 * i + 0.55)),
            op.move(9, (0, 0, -68), (0.3 * i + 0.5, 0.3 * i + 0.7)),
        ]
    return out


def heads(m, arts):
    """The plugs on the ends of the leads that have to come off by themselves."""
    e, mid, (ax, ay, _az) = dim.DRIVE + 200.0, units.MID, plan.AT
    return {
        "lamp_plug": units.plug(m, arts, "lampplug", (ax - 81.5, ax - 66.5, ay - 373.5, ay - 368.5, 27.4, 34, "white2")),
        "fan_plug": units.plug(m, arts, "fanplug", (ax - 122.5, ax - 115.5, ay - 42, ay - 35.2, 27.4, 34, "white2")),
        "power_plugs": units.plug(m, arts, "powerplugs", (mid + 35, mid + 55, 72.2, 82, 17.6, 26.6, "white2"), (mid + 35, mid + 55, e + 5.2, e + 15, 118.4, 126.6, "white2")),
        "disk_plugs": units.plug(m, arts, "diskplugs", (mid - 62, mid - 12, 67, 80, 14.3, 19, "black2"), (mid - 8, mid + 24, 67, 80, 14.3, 19, "black2"), (mid - 60, mid - 10, e, e + 14, 123.5, 130, "black2")),
    }  # fmt: skip


def leads():
    """Loose cables, drawn by the player so that they follow what is taken out."""
    x0, _x1, _y0, y1, _z0, z1 = units.PSU
    loom = (x0 - 15, y1 - 131, z1 - 18)
    e = dim.DRIVE + 200.0
    mid = units.MID

    def lead(wires, r, p, q, reach, **more):
        return {"wires": wires, "r": r, "a": op.end(*p), "b": op.end(*q), "reach": reach} | more

    black = ["#1c1c1e"]
    four = ["#7a4a86", "#1d1d1f", "#5d5d60", "#b03a34"]
    u, v = 148.0, 49.0
    plug = (plan.AT[0] - u, plan.AT[1] - v, plan.AT[2] + 18.0)
    mouth = {k: boards.on_card(7, *p) for k, p in boards.MOUTH.items()}
    return [
        lead(["#e0c22e", "#6a4a92", "#b8342c", "#d8692a", "#57a03a", "#1d1d1f", "#b8342c", "#d8692a"], 1.5, ("supply", loom, (-1, 0, 0), (0, 1.9, 0)), ("supply", plug, (0, 0, 1), (0, 3.9, 0)), [60, 50]),
        lead(["#d8692a", "#c84848", "#1d1d1f", "#d8692a", "#57a03a"], 1.5, ("supply", (loom[0], loom[1], loom[2] - 4), (-1, 0, 0), (0, 1.9, 0)), ("supply", (plan.AT[0] - 145, plan.AT[1] - 152, 62), (0.3, 0, 1), (2.4, 0, 0)), [40, 30]),
        lead(four, 1.3, ("supply", (loom[0] - 0.5, loom[1] - 4, loom[2]), (-0.8, -0.6, 0), (0, 0, 2.2)), ("power_plugs", (mid + 45, e + 15, 122.5), (0.2, 1, 0), (5, 0, 0)), [80, 20]),
        lead(four, 1.3, ("supply", (loom[0] - 0.5, loom[1] - 4, loom[2] - 5), (-0.8, -0.6, -0.1), (0, 0, 2.2)), ("power_plugs", (mid + 45, 82, 22), (0.2, 1, 0), (5, 0, 0)), [80, 20]),
        lead(black, 4.4, ("disk_plugs", (mid - 37, 80, 16.6), (-0.75, 0.61, 0.26), (0, 0, 0)), ("card_disk", mouth["control"], (0.28, 0.84, -0.46), (0, 0, 0)), [92, 110]),
        lead(black, 4.4, ("disk_plugs", (mid + 8, 80, 16.6), (-0.91, 0.29, 0.31), (0, 0, 0)), ("card_disk", mouth["data"], (0.38, 0.91, -0.15), (0, 0, 0)), [83, 108]),
        lead(black, 4.4, ("disk_plugs", (mid - 35, e + 14, 126.8), (-0.52, 0.66, -0.54), (0, 0, 0)), ("card_disk", mouth["tail"], (0.42, -0.9, 0.15), (0, 0, 0)), [83, 196]),
        lead(["#b8342c", "#1d1d1f"], 1.1, ("fan_mid", (dim.FAN2[0] + 29, dim.SHEET - 108.5, 62), (0, -1, -0.4), (3, 0, 0)), ("fan_plug", (plan.AT[0] - 119, plan.AT[1] - 38.6, 34), (0, 0, 1), (3, 0, 0)), [30, 30]),
        lead(["#d8692a", "#57a03a", "#e0c22e", "#d9d7cf", "#d8692a"], 0.7, ("lamp_board", (52, -125, 149.8), (-0.42, 0.44, -0.79), (2.4, 0, 0)), ("lamp_plug", (plan.AT[0] - 74, plan.AT[1] - 371, 34), (-0.18, -0.74, 0.65), (2.4, 0, 0)), [67, 16]),
        lead(["#b8342c", "#d9d7cf"], 0.8, ("battery", (58, 59, 40), (0, 1, 0), (2, 0, 0)), ("battery", (plan.AT[0] - 40, plan.AT[1] - 186, 27), (0, 0, 1), (2, 0, 0)), [20, 20]),
    ]  # fmt: skip


def open_kit(a, arts):
    from machines import dn3500 as mac

    m = mac.materials(a)
    m["inside"] = pl.material("dn_inside", "#ffffff", 0.5, tex=f"{a}/dn_inside.png", shine=f"{a}/dn_inside_shine.png")
    p = mac.parts(m, arts)
    for ob in p.pop("fill") + [o for obs in p.values() for o in obs if o.name.startswith("fill_")]:
        ob.name = "fill_gone"
    p = {n: [o for o in obs if not o.name.startswith("fill_")] for n, obs in p.items()}
    objs = {
        "frame": p["base"] + p["rear"] + p["mains"] + p["cage"] + units.frame(m, arts), "cover": p["cover"] + p["front"] + p["lamps"], "bay_cover": units.bay_cover(m, arts), "lamp_board": units.lamp_board(m, arts),
        "floppy": p["floppy"] + units.floppy_body(m, arts), "winchester": units.winchester(m, arts), "guard": p["guard"], "supply": p["fan_supply"] + units.supply(m, arts), "fan_mid": p["fan_middle"] + units.middle_fan(m, arts),
        "battery": units.battery(m, arts), "mem_bracket": units.memory_bracket(m, arts), **{f"mem{i + 1}": boards.memory(m, arts, i) for i in range(3)},
        "card_disk": boards.card(m, arts, "disk", 7, p["slot7"]), "card_ring": boards.card(m, arts, "ring", 6, p["slot6"]), "card_color": boards.card(m, arts, "color", 3, p["slot3"]), "card_other": boards.card(m, arts, "unknown", 2, p["slot2"]),
        "blanks": boards.blanks(m, arts, p["slot1"] + p["slot4"] + p["slot5"]), "guides": units.card_guides(m, arts), "main": boards.motherboard(m, arts, p["io"]), "cpu": boards.chip(m, arts, "cpu"), "fpu": boards.chip(m, arts, "fpu"), **heads(m, arts),
    }  # fmt: skip
    for obs in objs.values():
        cbm.swatch(obs, arts["swatch"], m["print"])
    move = ways({n: limits(obs) for n, obs in objs.items()})
    parts = [
        op.Part(n, title, objs[n], move[n], INSIDE_OF.get(n), ao=ao, note=note)
        for n, (title, note, ao) in NAMES.items()
    ]
    return {"parts": parts, "steps": STEPS, "replaces": ["case", "rear", "fill"], "at": (0, 0, 0), "cables": leads()}
