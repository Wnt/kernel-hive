"""Power Mac G4 Cube, openable: what comes off, in which order, and what each part is.

The Cube is stood on its head, its latch swings out as a handle and the core comes out of the sleeve; from there on the
order is that of Apple's service manual, except that the top plate goes before the hard disk.
"""

import json

import geo
from machines import place
from machines.bbc import slim as bbc_slim
from machines.g4cube import boards as bd, inside_art as g4cube_inside_art, units as un
from openable import Part, closed, hinge, move

STEPS = (
    "Lift the Cube and unplug the display and the power supply",
    "Stand it on its head, press the latch and pull the handle out",
    "Lift the core out of the sleeve",
    "Push the handle back and stand the core on its feet, the sockets towards you",
    "Pull the graphics card out together with its riser",
    "Take out the modem and the memory",
    "Take out the DC-to-DC board",
    "Undo four screws and lift off the top plate with the power button",
    "Undo three screws, lift the upper heat sink and slide the hard disk out",
    "Lift the logic board out and part the processor from it",
    "Take off the door of the wireless card",
    "Take off the front panel and pull the DVD drive up",
    "Lift the heat sink out",
)


def units(m, arts):
    return {
        "graphics_card": bd.graphics(m, arts),
        "modem": bd.modem(m, arts),
        "memory": bd.memory(m, arts),
        "converter": bd.converter(m, arts),
        "top_plate": un.top_plate(m, arts),
        "upper_heat_sink": un.upper_sink(m, arts),
        "hard_disk": un.hard_disk(m, arts),
        "logic_board": bd.logic_board(m, arts),
        "processor": bd.processor(m, arts),
        "ethernet_card": bd.ethernet(m, arts),
        "wireless_door": un.wireless(m, arts),
        "front_panel": un.front_panel(m, arts),
        "dvd_drive": un.optical(m, arts),
        "heat_sink": un.heat_sink(m, arts),
    }


MID = (0, 0, 124)  # middle of the closed Cube
OVER = [(1, (0, 0, 60), (0, 0.4)), hinge(2, MID, (1, 0, 0), 180, (0, 0.6)), (2, (0, 0, -60), (0.6, 0.75))]

# id: name, note, motions, side of its AO map, parent
RESTS = {"handle": ("chassis",)}  # soft or sliding parts that stay in their holder
INFO = {
    "monitor": ("Studio Display", "15 inches, 1024 by 768 dots. One cord carries picture, power and USB.", [], 1024, None),
    "screen": ("Screen", "The flat LCD panel of the display.", [], None, "monitor"),
    "audio": ("Loudspeakers, amplifier and power supply", "The Cube has no sound output of its own: the amplifier plugs into USB. The power supply stands apart so that the Cube needs no fan.", [], 1024, None),
    "keyboard": ("Apple Pro Keyboard", "Black keys in a clear case. The mouse plugs into one of its two USB sockets.", [], 1024, None),
    "caps": ("Keys", "Black keys with white letters, with a number pad.", [], 2048, "keyboard"),
    "mouse": ("Apple Pro Mouse", "The first optical mouse of Apple. The whole shell is the button.", [], 512, None),
    "cable_desk": ("Cords of the display", "These stay on the desk while the Cube is taken apart.", [], None, None),
    "cable_cube": ("Display and power cords", "The display cord carries picture, USB and the display's power. The other cord brings the Cube its 28 volts.", [hinge(1, (-325, 7, 0), (0, 0, 1), 9, (0.45, 0.9)), (1, (10, 0, 0), (0.45, 0.9))], None, None),
    "sleeve": ("Sleeve", "Clear acrylic, cast in one piece, with a sheet steel box glued into it. The touch switch lies under its top.", [*OVER, (3, (0, 0, 165), (0.5, 0.65)), (3, (330, 0, 0), (0.65, 0.85)), (3, (0, 0, -161.5), (0.85, 1))], 1024, None),
    "chassis": ("Core", "Two steel columns carry everything. Air rises through the middle on its own: there is no fan.", [*OVER, (3, (0, 0, 270), (0, 0.35)), (3, (0, -230, 0), (0.35, 0.5)), hinge(4, MID, (1, 0, 0), -180, (0.15, 0.45)), (4, (0, 230, 0), (0.45, 0.6)), hinge(4, MID, (0, 0, 1), 180, (0.6, 0.8)), (4, (0, 0, -323), (0.8, 1))], 2048, None),
    "handle": ("Latch and handle", "A push lets it spring out; it carries the whole core.", [(2, (0, 0, -88), (0.8, 1)), (4, (0, 0, 88), (0, 0.15))], 512, "chassis"),
    "graphics_card": ("Graphics card and riser", "ATI Rage 128 Pro with 16 megabytes. The green clip keeps the card in the riser.", [(5, (0, 150, 0), (0, 0.6)), (5, (0, 0, 30), (0.3, 0.5)), (5, (-190, 0, 0), (0.6, 1))], 1024, "chassis"),
    "modem": ("Modem", "56 kilobits per second.", [(6, (0, 185, 0), (0, 0.5)), (6, (30, 0, 25), (0.2, 0.4))], 512, "chassis"),
    "memory": ("Memory modules", "PC100 SDRAM, up to three modules.", [(6, (0, 140, 0), (0.5, 0.9)), (6, (-20, 0, 0), (0.9, 1))], 1024, "chassis"),
    "converter": ("DC-to-DC board", "It turns the 28 volts of the outside supply into all the voltages inside.", [(7, (0, 9, 0), (0, 0.1)), (7, (-15, 0, 0), (0.1, 0.25)), (7, (0, 141, 0), (0.25, 0.75)), (7, (0, 0, 25), (0.4, 0.6)), (7, (95, 0, 0), (0.75, 1))], 1024, "chassis"),
    "top_plate": ("Top plate and power button", "The button senses a finger through the acrylic. A lamp under it glows while the Cube sleeps.", [(8, (0, 0, 345), (0, 1))], 1024, "chassis"),
    "upper_heat_sink": ("Upper heat sink", "The second half of the fins, above the hard disk and right under the vent.", [(9, (0, 0, 190), (0, 0.4))], 512, "chassis"),
    "hard_disk": ("Hard disk", "20 gigabytes. It hangs behind the DVD drive.", [(9, (-150, 0, 0), (0.45, 0.85)), (9, (0, 0, 100), (0.85, 1))], 512, "chassis"),
    "logic_board": ("Logic board", "Three screws with springs press the processor on the heat sink.", [(10, (0, 9, 0), (0, 0.1)), (10, (0, 0, 172), (0.1, 0.55)), (10, (0, 95, 0), (0.55, 0.75))], 2048, "chassis"),
    "processor": ("Processor", "PowerPC G4 at 450 MHz. Two metal plates spread its heat.", [(10, (0, -52, 0), (0.75, 1))], 1024, "logic_board"),
    "ethernet_card": ("Ethernet card", "A small board of its own for the network socket.", [(10, (0, -26, 0), (0.75, 1)), (10, (-60, 0, 0), (0.8, 1))], 512, "logic_board"),
    "wireless_door": ("Door of the wireless card", "The AirPort card slides in behind it. The aerials sit on both sides of the core.", [(11, (20, 0, 0), (0, 0.4)), (11, (0, 0, 150), (0.4, 1))], 1024, "chassis"),
    "front_panel": ("Front panel", "A plain steel sheet in front of the DVD drive.", [(12, (0, -5, 0), (0, 0.05)), (12, (0, 0, 195), (0.05, 0.4)), (12, (0, -37, 0), (0.4, 0.5))], 512, "chassis"),
    "dvd_drive": ("DVD-ROM drive", "It stands upright: a disc drops in through a slot in the top.", [(12, (0, 0, 185), (0.5, 1))], 1024, "chassis"),
    "heat_sink": ("Heat sink", "It fills the middle of the core. Air warms between the fins, rises and leaves through the top.", [(13, (0, 0, 165), (0, 1))], 1024, "chassis"),
}  # fmt: skip


def open_art(a):
    return g4cube_inside_art.artwork(a)


def shifted(q, by):
    """A motion of INFO, whose hinges are given in the frame of the Cube, at the Cube's place on the desk."""
    if isinstance(q, dict):
        return q | {"at": [c + d for c, d in zip(q["at"], (by[0], by[2], -by[1]), strict=True)]}
    return move(*q)


def desk_materials(a):
    import bpy

    return bd.materials(a) | {
        q.name: q for q in bpy.data.materials if q.name in ("silver", "plate", "metal", "sheet", "steel", "liner")
    }


def open_kit(a, arts):
    import bpy
    from machines.g4cube import model as desk

    kit = desk.build(a, arts)
    groups = tuple(kit["groups"])
    at = desk.UNIT
    kit["groups"]["screen"] = [kit["glass"]]  # a flat panel: `closed` itself keeps only a picture tube
    old = closed(kit, *groups, "screen")
    m = desk_materials(a)
    ink = arts["inside"]
    core = old["system"]
    for o in core + old["panel_sleeve"]:
        geo.move(o, tuple(-c for c in at))
    drop = ("core_top", "core_post", "sink_")  # stand-ins of the closed machine
    for o in [o for o in core if o.name.startswith(drop)]:
        core.remove(o)
        bpy.data.objects.remove(o)
    out = units(m, ink)
    out["handle"] = [o for o in core if o.name.startswith("handle_")]
    out["chassis"] = [o for o in core if o not in out["handle"]] + un.frame(m, ink)
    out["sleeve"] = old["panel_sleeve"] + un.sleeve_inside(m, ink)
    place([o for obs in out.values() for o in obs], at)
    cords = old["cables"]
    away = [o for o in cords if touches(o, (at[0], at[1]))]
    out |= {"cable_cube": away, "cable_desk": [o for o in cords if o not in away]}
    out |= {g: old[g] for g in ("monitor", "screen", "keyboard", "caps", "mouse", "audio")}
    made = []
    for name, (label, note, moves, size, parent) in INFO.items():
        part = Part(name, label, out.pop(name), [shifted(q, at) for q in moves], parent, note=note, rests=RESTS.get(name, ()))
        part.ao = (size, size) if size else None
        if name in ("upper_heat_sink", "hard_disk", "front_panel"):
            part.ao = (512, 480)  # not the size of the grain: the exporter would put both in one more picture
        if name == "caps":
            part.ao, part.planar = (2048, 1024), ("prokey",)
        made.append(part)
    if out:
        raise ValueError(f"parts without a row in INFO: {json.dumps(list(out))}")
    for p in made:
        if p.id != "screen":
            bbc_slim.trim(p)
    bbc_slim.sheet(made, "g4cube_inside", a)
    return {"parts": made, "steps": STEPS, "at": (0, 0, 0), "replaces": list(groups)}


def touches(ob, at):
    """True for a cord, or a plug on it, that ends under the Cube."""
    name = ob.name.split(".")[0]
    if name.startswith(("adccord", "dccord")):
        return True
    c = sum((v.co for v in ob.data.vertices), geo.Vector((0, 0, 0))) / len(ob.data.vertices)
    return abs(c.x - at[0]) < 85 and 20 < c.y - at[1] < 100 and c.z < 60 and not name.endswith("cord")
