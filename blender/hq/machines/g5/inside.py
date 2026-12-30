"""Power Mac G5 (June 2004), openable: what comes off, in which order, and what each part is. The order is that of Apple's
take-apart guide."""

import json
import math

import geo
from machines.indy import boards as ib
import pipeline as pl
from machines import merge, place
from machines.bbc import slim as bbc_slim
from machines.g5 import boards as bd, guide_art as guide, inside_art as g5_inside_art, units as un
from openable import Part, closed, hinge, move

TURN = ((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))  # x, y, z here are y, z, x of the machine


def stand(obs):
    for o in obs:
        o.data.transform(geo.Matrix(TURN))
    return obs


def units(m, arts):
    raw = {
        "air_deflector": un.deflector(m, arts),
        "cable_disks": un.disk_cables(m, arts),
        "lever_a": un.lever(m, arts, 1),
        "lever_b": un.lever(m, arts, 0),
        "hard_disk_b": un.hard_disk(m, arts, 0),
        "hard_disk_a": un.hard_disk(m, arts, 1),
        "optical_drive": un.optical(m, arts),
        "graphics_card": bd.graphics_card(m, arts),
        "processor_fans": un.processor_fans(m, arts),
        "memory": [o for b in (0, 1) for i in (1, 2) for o in bd.memory(m, arts, b, i)],
        "card_fan": un.inlet_fan(m, arts),
        "heat_sink_cover": bd.cap(m, arts),
        "processor_a": bd.processor(m, arts, 1),
        "processor_b": bd.processor(m, arts, 0),
        "divider": un.divider(m, arts),
        "rear_fans": un.rear_fans(m, arts),
        "modem": bd.modem(m, arts),
        "logic_board": bd.logic_board(m, arts),
        "power_supply": un.supply(m, arts),
        "chassis": un.shelves(m, arts),
    }
    return {q: stand(o) for q, o in raw.items()}


STEPS = (
    "Unplug the power and display cords, lift the latch at the rear, tip the side panel out and take it off",
    "Take the clear air deflector out",
    "Unplug the hard disks, turn their levers up and pull them out",
    "Slide the optical drive out",
    "Take the graphics card out",
    "Pull the processor fans out by their handle",
    "Take the memory out",
    "Take out the fan of the card bay, with the loudspeaker",
    "Lift the cover off the heat sinks",
    "Undo four screws each and pull the two processors",
    "Take out the rear fans and the divider",
    "Undo the logic board and lift it out",
    "Undo four screws under the machine and tilt the power supply out",
)

# id: name, note, motions, side of its AO map, parent
INFO = {
    "monitor": ("Cinema Display", "20 inches, 1680 by 1050 dots.", [], 2048, None),
    "screen": ("Screen", "The flat LCD panel of the display.", [], None, "monitor"),
    "keyboard": ("Keyboard", "White keys in a clear tray. It has two USB sockets at the rear, one of them for the mouse.", [], 1024, None),
    "caps": ("Keys", "109 white keys, with a number pad.", [], 2048, "keyboard"),
    "mouse": ("Mouse and power supply of the display", "The whole shell of the mouse is its button. The white box feeds the display.", [], 512, None),
    "cable_desk": ("Keyboard, mouse and display cords", "USB and FireWire leads of the desk. They stay plugged in while the computer is opened.", [], None, None),
    "cable_rear": ("Mains lead and video plug", "Power for the computer, and the digital picture for the display.", [(1, (0, 22, 0), (0, 0.05)), (1, (0, 38, 20), (0.05, 0.12)), (1, (0, 0, 40), (0.12, 0.2)), (1, (0, 200, 0), (0.2, 0.36)), (1, (0, 0, -60), (0.36, 0.42))], None, None),
    "side_panel": ("Side panel", "The pictures on its inside show how to add memory.", [], 2048, None),
    "mesh": ("Perforated sheets", "Air comes in through the front sheet and leaves through the rear one.", [], None, None),
    "air_deflector": ("Air deflector", "It closes the four air zones. Without it the computer runs every fan at full speed.", [(2, (86, 0, 0), (0, 0.5)), (2, (0, -560, 0), (0.5, 1))], None, None),
    "cable_disks": ("Disk cables", "Serial ATA: one narrow cable for each disk.", [(3, (110, 0, 0), (0, 0.12)), (3, (0, 150, 130), (0.12, 0.3))], None, None),
    "lever_a": ("Locking lever, bay A", "Turning it lets the disk slide out.", [hinge(3, (88, un.PIVOT, un.DISK[1][0] + 21), (1, 0, 0), -75, (0.1, 0.3))], None, None),
    "lever_b": ("Locking lever, bay B", "Turning it lets the disk slide out.", [hinge(3, (88, un.PIVOT, un.DISK[0][0] + 21), (1, 0, 0), -75, (0.1, 0.3))], None, None),
    "hard_disk_b": ("Hard disk, bay B", "A second disk of the same kind, below the first.", [(3, (190, 0, 0), (0.3, 0.6)), (3, (0, 150, 0), (0.6, 0.75))], 1024, None),
    "hard_disk_a": ("Hard disk, bay A", "160 GB, Serial ATA, 7,200 turns a minute.", [(3, (190, 0, 0), (0.5, 0.8)), (3, (0, 150, 60), (0.8, 1))], 1024, None),
    "optical_drive": ("SuperDrive", "Reads and writes both CDs and DVDs.", [(4, (230, 0, 0), (0, 0.6)), (4, (0, -270, 0), (0.6, 1))], 1024, None),
    "graphics_card": ("Graphics card", "It sits in an AGP slot. The three slots above it are PCI-X.", [(5, (0, -14, 0), (0, 0.1)), (5, (190, 0, 0), (0.1, 0.6)), (5, (0, 230, 0), (0.6, 1))], 1024, None),
    "processor_fans": ("Processor fans", "Two of the nine fans. The computer sets the speed of each air zone on its own.", [(6, (216, 0, 0), (0, 0.6)), (6, (0, -200, 0), (0.6, 1))], 1024, None),
    "memory": ("Memory modules", "PC3200 DDR. Modules go in as pairs, one in the upper bank and one in the lower.", [(7, (196, 0, 0), (0, 0.7)), (7, (0, -170, 0), (0.7, 1))], 1024, None),
    "card_fan": ("Card fan and loudspeaker", "The fan cools the cards. The loudspeaker beside it is the computer's own.", [(8, (248, 0, 0), (0, 0.6)), (8, (0, -222, 0), (0.6, 1))], 1024, None),
    "heat_sink_cover": ("Heat sink cover", "Hides the heat sinks of the two processors and keeps the air flowing through them.", [(9, (234, 0, 0), (0, 0.5)), (9, (0, -330, 0), (0.5, 1))], 1024, None),
    "processor_a": ("Processor A", "PowerPC 970FX, a 64-bit chip made by IBM.", [(10, (185, 0, 0), (0, 0.3)), (10, (0, 260, 0), (0.3, 0.5))], 1024, None),
    "processor_b": ("Processor B", "PowerPC 970FX, a 64-bit chip made by IBM.", [(10, (185, 0, 0), (0.5, 0.8)), (10, (0, 260, 0), (0.8, 1))], 1024, None),
    "divider": ("Divider", "It parts the air of the cards from the air of the processors.", [(11, (0, 0, 2), (0, 0.05)), (11, (60, 0, 0), (0.05, 0.13)), (11, (0, 0, -8), (0.13, 0.17)), (11, (130, 0, 0), (0.17, 0.3)), (11, (0, 0, 298), (0.3, 0.5)), (11, (-190, 0, 0), (0.5, 0.6))], 1024, None),
    "rear_fans": ("Rear fans", "They draw the warm air of the processors out through the rear.", [(11, (0, -26, 0), (0.6, 0.7)), (11, (325, 0, 0), (0.7, 0.85)), (11, (0, 326, 0), (0.85, 1))], 1024, None),
    "modem": ("Modem and wireless card", "Small add-on cards on the logic board: a telephone modem and the wireless network.", [(12, (60, 0, 0), (0.85, 1))], 512, "logic_board"),
    "logic_board": ("Logic board", "One bus runs to each processor at half its clock rate.", [(12, (12, 0, 0), (0, 0.1)), (12, (0, 8, 0), (0.1, 0.2)), (12, (190, 0, 0), (0.2, 0.65)), (12, (0, 0, 70), (0.65, 0.85))], 2048, None),
    "power_supply": ("Power supply", "600 watts. It lies flat along the whole floor.", [(13, (0, 0, 68), (0, 0.3)), (13, (235, 0, 0), (0.3, 0.8)), (13, (0, 0, -110), (0.8, 1))], 1024, None),
    "chassis": ("Enclosure", "One bent sheet of aluminium forms the top, the bottom and the closed side, with the handles and feet.", [], 2048, None),
}  # fmt: skip


def panel(m, door):
    """Inside of the side panel: pictures, screws and three slots in the raised rail, two pins."""
    from machines.g5 import shell as sh

    foot = sh.SEAM + 0.25 + 0.5
    face = sh.X - 3.0
    m["guide"] = pl.material("g5guide", "#ffffff", 0.5, tex=f"{m['folder']}/g5_guide.png", blend=True)
    w, h = guide.SIZE
    # places on the panel were read from a photo: millimetres from its front edge and from its foot
    mid = (71.3 - guide.FIRST[0] + w / 2 - sh.D / 2, foot + 151.2 - guide.FIRST[1] + h / 2)
    out = [geo.decal("guide", w, h, (face - 0.06, *mid), (0, 1, 0), (0, 0, -1), m["guide"], (0, 0, 1, 1))]
    k = ib.loose(m["arts"])
    rail = ((33, 51), (160, 45), (316, 45), (442, 51), (447, 149), (447, 285), (428, 333), (360, 333), (272, 333), (203, 333), (115, 333), (47, 333), (28, 285), (28, 148), (33, 383), (159, 388), (316, 388), (442, 383))  # fmt: skip
    for u, v in rail:
        # the rail of the case is a few millimetres narrower than in the photo: keep the screws on it
        y, z = u - sh.D / 2, foot + v
        y = max(-206.0, min(206.0, y * 0.985))
        k.at(96.6, y, z, ry=-90)
        k.tube([(3.2, 0), (3.2, 0.5), (1.5, 0.5), (1.5, 0.2)], "silver", n=16)
        k.tube([(1.5, 0.2), (0, 0.2)], "chip", n=6)
    for u, v in ((19, 393.2), (455.7, 393.4)):
        k.at(face, u - sh.D / 2, foot + v, ry=-90)
        k.tube([(2.4, 0), (2.4, 3), (1.6, 3.6), (0, 3.6)], "black", n=12)
    k.at()
    for u in (81.6, 237.8, 393.9):
        y, z = u - sh.D / 2, foot + 332.8
        ring = [
            geo.yz(geo.rrect(a, b, b / 2 - 0.1, 5, y, z), x)
            for a, b, x in ((25, 9, 96.62), (25, 9, 96.0), (22.6, 6.6, 96.0), (22, 6, 97.6))
        ]
        out.append(geo.loft("rail_slot", ring, m["steel"], False, True))
    return [*door, *out, k.make("bits", m["print"])]


def open_art(a):
    return g5_inside_art.artwork(a)


def shifted(q, by):
    """A motion of INFO, whose hinges are given in the frame of the tower, at the tower's place on the desk."""
    if isinstance(q, dict):
        return q | {"at": [c + d for c, d in zip(q["at"], (by[0], by[2], -by[1]), strict=True)]}
    return move(*q)


def open_kit(a, arts):
    from machines.g5 import model as desk, shell as sh, tower as gt

    kit = desk.build(a, arts)
    groups = tuple(kit["groups"])
    away = kit["panels"]["panel_side"]
    kit["groups"]["screen"] = [kit["glass"]]  # a flat panel: `closed` itself keeps only a picture tube
    old = closed(kit, *groups, "screen")
    at = (*desk.UNIT[:2], gt.UP)
    ink = arts["inside"]
    m = desk_materials(a, ink)
    for g in ("system", "panel_side", "mesh"):
        for o in old[g]:
            geo.move(o, tuple(-c for c in at))
    out = units(m, ink)
    card = [o for o in old["system"] if o.name.startswith("agp_")]
    out["graphics_card"] += card
    out["chassis"] += [o for o in old["system"] if o not in card]
    out["side_panel"] = panel(m, old["panel_side"])
    rounds = []
    for c, v, r in gt.FANS:  # the round openings as steps
        for i in range(9):
            w = math.sqrt(1 - ((2 * i + 1) / 9 - 1) ** 2) * r / sh.HU
            rounds.append((c - w, c + w, v + (2 * i / 9 - 1) * r / sh.HV, v + ((2 * i + 2) / 9 - 1) * r / sh.HV))
    perf = old["mesh"][0].data.materials[0]
    inner = [
        sh.flat_perf("mesh_in", gt.FRONT, [gt.DOOR, gt.STRIP], perf, 1.0, True),
        sh.flat_perf("mesh_in", gt.REAR, [gt.LATCH, gt.SLOTS, gt.PORTS, gt.INLET, *rounds], perf, 1.0, True),
    ]
    out["mesh"] = [*old["mesh"], *inner]
    place([o for obs in out.values() for o in obs], at)
    cords = old["cables"]
    # only the mains lead and the video plug stand in the way; the thin plugs beside the keyboard's stay in
    last = max(i for i, o in enumerate(cords) if o.name.split(".")[0] == "mains")
    thin = ("kbdcord", "dccord", "videocord", "breakout", "usb", "fw")
    near = [o for o in cords if max(v.co.y for v in o.data.vertices) < -100 or o.name.startswith(thin)]
    stay = {*near, *cords[last - 1 :]}
    out |= {"cable_desk": [o for o in cords if o in stay], "cable_rear": [o for o in cords if o not in stay]}
    out |= {g: old[g] for g in ("monitor", "screen", "keyboard", "caps", "mouse")}
    for name, was, now in (("chassis", "g5fan", "g5pale"), ("chassis", "mplain", "alu"), ("processor_fans", "g5fan", "g5pale"), ("optical_drive", "g5zinc", "g5alu"), ("side_panel", "steel", "alu")):  # fmt: skip
        merge(out[name], [(m["all"][was], m["all"][now])])  # draw calls
    made = []
    for name, (label, note, moves, size, parent) in INFO.items():
        part = Part(name, label, out.pop(name), [shifted(q, at) for q in moves], parent, note=note)
        part.ao = (size, size) if size else None
        if name == "caps":
            part.ao, part.planar = (2048, 1024), ("keys",)
        made.append(part)
        if name == "side_panel":
            x, y, z = away["pivot"]
            part.motions = [hinge(1, (x, y, z), away["axis"], away["deg"], (0.4, 0.6)), move(1, away["move"], (0.6, 0.8)), move(1, (0, -670, 0), (0.8, 1))]  # fmt: skip
    if out:
        raise ValueError(f"parts without a row in INFO: {json.dumps(list(out))}")
    for p in made:
        if p.id not in ("screen", "mesh"):  # the holes of the mesh are in its picture
            bbc_slim.trim(p)
    return {"parts": made, "steps": STEPS, "at": (0, 0, 0), "replaces": list(groups)}


def desk_materials(a, ink):
    """Materials of the inside beside those of the closed machine."""
    import bpy

    m = bd.materials(a)
    old = {q.name: q for q in bpy.data.materials}
    return m | {"clear": old["clear"], "steel": old["steel"], "folder": a, "arts": ink, "all": old}
