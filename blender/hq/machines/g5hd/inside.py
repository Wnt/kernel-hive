"""Power Mac G5 dual 2.5 GHz (June 2004), openable: what comes off, in which order, and what each part is. The order is that of
Apple's take-apart guide; everything that is the same as in the air-cooled sibling comes from `g5_inside`."""

import json
import math

import geo
from machines import merge, place
from machines.bbc import slim as bbc_slim
from machines.g5 import boards as bd, inside as old, units as un
from machines.g5hd import card as g5hd_card, cooling as lcs, inside_art as g5hd_inside_art
from openable import Part, closed, hinge, move


def units(m, arts):
    raw = {
        "air_deflector": un.deflector(m, arts),
        "cable_disks": un.disk_cables(m, arts),
        "lever_a": un.lever(m, arts, 1),
        "lever_b": un.lever(m, arts, 0),
        "hard_disk_b": un.hard_disk(m, arts, 0),
        "hard_disk_a": un.hard_disk(m, arts, 1),
        "optical_drive": un.optical(m, arts),
        "graphics_card": g5hd_card.graphics_card(m, arts),
        "processor_fans": un.processor_fans(m, arts),
        "memory": [o for b in (0, 1) for i in range(4) for o in bd.memory(m, arts, b, i)],
        "card_fan": un.inlet_fan(m, arts),
        "heat_sink_cover": lcs.cover(m, arts),
        "inlet_frame": lcs.inlet_frame(m, arts),
        "cooling_unit": lcs.unit(m, arts),
        "divider": un.divider(m, arts),
        "rear_fans": un.rear_fans(m, arts),
        "modem": bd.modem(m, arts),
        "logic_board": bd.logic_board(m, arts),
        "power_supply": un.supply(m, arts),
        "chassis": un.shelves(m, arts),
    }
    return {q: old.stand(o) for q, o in raw.items()}


STEPS = (
    *old.STEPS[:8],
    "Pull the rivet, slide the cover towards the front and lift it off",
    "Tilt the inlet frame off the radiator, loosen eight long screws and lift the processors out with their liquid cooling",
    *old.STEPS[10:],
)

# id: name, note, motions, side of its AO map, parent. Rows not listed here are those of the sibling.
NEW = {
    "cable_desk": ("Keyboard, mouse and display cords", "The leads of the desk. They stay plugged in while the computer is opened.", [], None, None),
    "cable_rear": ("Mains lead and display leads", "Power for the computer. The one cable of the display ends in four leads: DVI for the picture, USB, FireWire and power.", [(1, (0, 24, 0), (0, 0.08)), (1, (0, 28, 0), (0.08, 0.2))], None, None),
    "monitor": ("Cinema HD Display and its power supply", "30 inches, 2560 by 1600 dots. The white box behind it feeds the display: 150 watts.", [], 1024, None),
    "side_panel": (*old.INFO["side_panel"][:3], 1024, None),
    "air_deflector": (*old.INFO["air_deflector"][:2], [(2, (90, 0, 0), (0, 0.25)), (2, (0, 0, 462), (0.25, 0.6)), (2, (-640, 0, 0), (0.6, 1))], None, None),
    "logic_board": (*old.INFO["logic_board"][:3], 1024, None),
    "chassis": (*old.INFO["chassis"][:3], 1024, None),
    "mouse": ("Mouse", "The whole shell of the mouse is its button.", [], 512, None),
    "hard_disk_b": ("Hard disk, bay B", "A second disk of the same kind, below the first.", old.INFO["hard_disk_b"][2], 1024, None),
    "hard_disk_a": ("Hard disk, bay A", "250 GB, Serial ATA, 7,200 turns a minute.", old.INFO["hard_disk_a"][2], 1024, None),
    "graphics_card": ("Graphics card", "GeForce 6800 Ultra DDL. Both of its sockets can drive a 30-inch display. Its cooler covers the next slot too, so two PCI-X slots are left.", [(5, (0, -14, 0), (0, 0.1)), (5, (208, 0, 0), (0.1, 0.6)), (5, (0, 284, 0), (0.6, 1))], 1024, None),
    "memory": ("Memory modules", "Eight modules of 1 GB, the most this computer takes. Modules go in as pairs, one in each bank.", old.INFO["memory"][2], 512, None),
    "heat_sink_cover": ("Cover of the cooling unit", "One cover for both processors. A plastic rivet locks it to the divider.", [(9, (0, -6, 0), (0, 0.1)), (9, (234, 0, 0), (0.1, 0.5)), (9, (0, -362, 0), (0.5, 1))], 1024, None),
    "inlet_frame": ("Inlet frame", "It leads the air of the two fans into the radiator.", [(10, (190, 0, 0), (0, 0.15)), (10, (0, -60, 0), (0.15, 0.25)), (10, (0, 290, 0), (0.85, 1))], None, None),
    "cooling_unit": ("Processors and liquid cooling", "Two PowerPC 970FX chips at 2.5 GHz. A pump moves the liquid from the plates on them to the radiator. The unit is sealed and never opened.", [(10, (190, 0, 0), (0.25, 0.6)), (10, (0, 260, 0), (0.6, 0.85))], 1024, None),
}  # fmt: skip


SMALL = ("hard_disk_a", "hard_disk_b", "optical_drive", "power_supply", "processor_fans", "card_fan", "rear_fans", "side_panel")  # plain parts: a smaller AO map


def info():
    out = {}
    for name, row in old.INFO.items():
        if name == "processor_a":
            out |= {q: NEW[q] for q in ("inlet_frame", "cooling_unit")}
        elif name != "processor_b":
            row = NEW.get(name, row)
            out[name] = (*row[:3], 512, row[4]) if name in SMALL else row
    return out


def open_art(a):
    return g5hd_inside_art.artwork(a)


def rounds(gt, sh):
    """The round openings of the rear sheet as steps."""
    out = []
    for c, v, r in gt.FANS:
        for i in range(9):
            w = math.sqrt(1 - ((2 * i + 1) / 9 - 1) ** 2) * r / sh.HU
            out.append((c - w, c + w, v + (2 * i / 9 - 1) * r / sh.HV, v + ((2 * i + 2) / 9 - 1) * r / sh.HV))
    return out


def open_kit(a, arts):
    from machines.g5 import shell as sh, tower as gt
    from machines.g5hd import model as desk

    kit = desk.build(a, arts)
    groups = tuple(kit["groups"])
    away = kit["panels"]["panel_side"]
    kit["groups"]["screen"] = [kit["glass"]]
    was = closed(kit, *groups, "screen")
    at = (*desk.UNIT[:2], gt.UP)
    ink = arts["inside"]
    m = old.desk_materials(a, ink)
    # the small print of the display and its supply at half size: the closed model has it in full
    print_ = next(q for q in geo.bpy.data.images if q.filepath.endswith("g5hd_display_decals.png"))
    print_.scale(print_.size[0] // 2, print_.size[1] // 2)
    print_.filepath_raw = f"{a}/g5hd_display_small.png"
    print_.save()
    for g in ("system", "panel_side", "mesh"):
        for o in was[g]:
            geo.move(o, tuple(-c for c in at))
    out = units(m, ink)
    card = [o for o in was["system"] if o.name.startswith("agp_")]
    out["graphics_card"] += card
    out["chassis"] += [o for o in was["system"] if o not in card]
    out["side_panel"] = old.panel(m, was["panel_side"])
    perf = was["mesh"][0].data.materials[0]
    out["mesh"] = [
        *was["mesh"],
        sh.flat_perf("mesh_in", gt.FRONT, [gt.DOOR, gt.STRIP], perf, 1.0, True),
        sh.flat_perf("mesh_in", gt.REAR, [gt.LATCH, gt.SLOTS, gt.PORTS, gt.INLET, *rounds(gt, sh)], perf, 1.0, True),
    ]
    place([o for obs in out.values() for o in obs], at)
    # the computer's mains lead and the four leads of the display come off; the thick cable and the cords of the desk stay
    cords = was["cables"]
    a0, a1 = (i for i, o in enumerate(cords) if o.name.startswith("iecplug"))
    leads = next(i for i, o in enumerate(cords) if o.name.startswith("videocord"))
    if not a0 < a1 < leads:
        raise ValueError("order of the cords")
    rear = [o for i, o in enumerate(cords) if a0 <= i < a1 or (i > leads and not o.name.startswith("breakout"))]
    out |= {"cable_desk": [o for o in cords if o not in rear], "cable_rear": rear}
    out |= {g: was[g] for g in ("monitor", "screen", "keyboard", "caps", "mouse")}
    for name, a0, a1 in (("chassis", "g5fan", "g5pale"), ("chassis", "mplain", "alu"), ("processor_fans", "g5fan", "g5pale"), ("optical_drive", "g5zinc", "g5alu"), ("side_panel", "steel", "alu")):  # fmt: skip
        merge(out[name], [(m["all"][a0], m["all"][a1])])  # draw calls
    made = []
    for name, (label, note, moves, size, parent) in info().items():
        part = Part(name, label, out.pop(name), [old.shifted(q, at) for q in moves], parent, note=note)
        part.ao = (size, size) if size else None
        if name == "caps":
            part.ao, part.planar = (2048, 1024), ("keys",)
        if name == "side_panel":
            # over the set to the free end of the table, where it hides nothing
            over = (((0, 0, 470), (0.55, 0.67)), ((-1208, 0, 0), (0.67, 0.86)), ((0, 0, -556), (0.86, 1)))
            part.motions = [hinge(1, away["pivot"], away["axis"], away["deg"], (0.3, 0.45)), move(1, away["move"], (0.45, 0.55)), *(move(1, *q) for q in over)]  # fmt: skip
        made.append(part)
    if out:
        raise ValueError(f"parts without a row: {json.dumps(list(out))}")
    for p in made:
        if p.id not in ("screen", "mesh"):  # the holes of the mesh are in its picture
            bbc_slim.trim(p)
    return {"parts": made, "steps": STEPS, "at": (0, 0, 0), "replaces": list(groups)}
