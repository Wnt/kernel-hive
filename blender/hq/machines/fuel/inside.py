"""SGI Fuel, openable: what comes off, in which order, and what each part is. The order is that of the maker's own user's
guide (chapter 4); the graphics module after the photos on sgidepot.co.uk."""

import json

import geo
from machines.indy import boards as ib
from machines import merge, place as put
from machines.fuel import boards as bd, case, inside_art as fuel_inside_art, layout as lay, units as un
from openable import Part, closed, hinge, move

WALL, REAR = 101.0, 487.0  # x of the wall with the boards, y of the rear of the case


def spot(x, y, z):
    return WALL - z, REAR - x, y


def stand(obs):
    turn = geo.Matrix(((0, 0, -1, WALL), (-1, 0, 0, REAR), (0, 1, 0, 0), (0, 0, 0, 1)))
    for o in obs:
        o.data.transform(turn)
    return obs


def units(m, arts):
    raw = {
        "main_board": bd.system_board(m, arts),
        "processor": bd.processor_board(m, arts),
        "memory": [o for i in (0, 2) for o in bd.memory(m, arts, i)],
        "graphics": bd.graphics(m, arts),
        "graphics_cover": bd.graphics_cover(m, arts),
        "air_duct": un.duct(m, arts),
        "rear_fan": un.rear_fan(m, arts),
        "front_fans": un.shroud(m, arts),
        "drive_cage": un.drive_cage(m, arts),
        "hard_disk": un.hard_disk(m, arts),
        "cd_drive": un.optical(m, arts),
        "drive_rail": un.rails(m, arts),
        "bar": un.bar(m, arts),
        "power_supply": un.supply(m, arts),
        "cable_disk": un.disk_lead(m, arts),
        "cable_scsi": un.scsi_cable(m, arts),
        "chassis": [*un.chassis(m, arts), *un.bays(m, arts)],
    }
    return {q: stand(o) for q, o in raw.items()}


STEPS = (
    "Loosen the two red thumbscrews and pull the side panel to the rear",
    "Free the four tabs and swing the front aside like a door",
    "Unplug the disk, undo two screws and fold the lower drive cage up",
    "Take the disk out of its cage",
    "Undo the screw of the stiffening bar and lift it off",
    "Lift the air duct out",
    "Press the tabs and take the rear fan out",
    "Pull the memory modules",
    "Undo three screws, slide the housing of the front fans up and take it out",
    "Undo the screws of the graphics module and take it out",
    "Take the cover off the graphics module",
    "Unclip the rail and slide the CD-ROM drive out of the front",
    "Push the switches and lamps out of the front",
    "Undo the power supply and lift it out",
    "Undo the processor board and slide it off the system board",
    "Undo the system board and lift it out",
)

_P = spot(*lay.on(415, 183), un.FACE + 82)
_L = spot(*un.LEAD)
# id: name, note, motions, side of its AO map, parent
INFO = {
    "side_panel": ("Side panel", "Two thumbscrews hold it. Every part inside is reached from this side.", [(1, (0, 25, 0), (0.45, 0.6)), (1, (-560, 0, 0), (0.6, 1))], 1024, None),
    "side_screws": ("Thumbscrews", "They stay in the panel.", [(1, (0, 6, 0), (0.3, 0.45))], None, "side_panel"),
    "bezel": ("Front", "The red mouldings sit on a grey frame.", [], 2048, None),
    "door": ("Door of the drives", "It hides the CD-ROM drive, the power button and the reset button.", [], 1024, "bezel"),
    "switches": ("Switches and lamps", "Power, reset and an interrupt for debugging. The round part is the loudspeaker.", [(13, (0, -90, 0), (0, 1))], 512, None),
    "cable_disk": ("Power lead of the disk", "5 and 12 volts from the power supply to the hard disk.", [(3, (0, 0, 14), (0, 0.04)), (3, (-35, 0, 0), (0.04, 0.08)), hinge(3, _L, (0, 1, 0), 88, (0.08, 0.34)), (3, (35, 0, -14), (0.34, 0.4))], None, "power_supply"),
    "drive_cage": ("Lower drive cage", "It swings out on its upper edge, so a disk can be changed without taking anything else apart.", [(3, (-82, 0, 0), (0.4, 0.6)), hinge(3, _P, (0, 1, 0), 72, (0.6, 1)), (5, (-200, -330, 0), (0, 0.4))], 1024, None),
    "hard_disk": ("Hard disk", "36.7 GB, SCSI, 10,000 turns a minute. Made by IBM.", [(4, (0, 190, 0), (0, 1))], 1024, "drive_cage"),
    "bar": ("Stiffening bar", "Braces the open side of the case. Two spare drive rails are clipped behind it.", [(5, (-60, 0, 0), (0.4, 0.55)), (5, (0, 0, -134), (0.55, 0.7))], 1024, None),
    "cable_scsi": ("SCSI cable", "68 wires between the disk and the system board.", [(3, (0, 9, 0), (0.4, 0.5)), (5, (-190, 0, 0), (0.7, 0.85)), (5, (0, -460, -40), (0.85, 1))], None, None),
    "air_duct": ("Air duct", "One fan at the rear draws air over the processor, the two bridge chips and the memory through this duct.", [(6, (-330, 0, 0), (0, 1))], 1024, None),
    "rear_fan": ("Rear fan", "It draws air through the blue duct and blows it out at the rear.", [(7, (0, -22, 0), (0, 0.2)), (7, (-194, 0, 0), (0.2, 0.6)), (7, (0, 220, 0), (0.6, 1))], 1024, None),
    "memory": ("Memory modules", "They go in as pairs.", [(8, (-210, 0, 0), (0, 0.7)), (8, (0, 70, 0), (0.7, 1))], 1024, None),
    "graphics": ("Graphics module", "A VPro board in a case of its own. It plugs straight into the system board, not into a PCI slot.", [hinge(10, (-20, 487, 30), (0, 0, 1), -6, (0, 0.15)), (10, (0, -40, 0), (0.15, 0.35)), (10, (-24, 0, 0), (0.35, 0.42)), (10, (0, 0, 13), (0.42, 0.48)), (10, (-276, 0, 0), (0.48, 0.9)), hinge(10, (-20, 487, 30), (0, 0, 1), 6, (0.9, 1))], 1024, None),
    "graphics_cover": ("Cover", "The lid of the graphics module. It keeps the air of the fans over the board.", [(11, (0, 0, 68), (0, 1))], 1024, "graphics"),
    "front_fans": ("Front fans", "Three fans: one for the PCI cards, two for the graphics module.", [(9, (0, 0, 5), (0, 0.1)), (9, (-190, 0, 0), (0.1, 0.6)), (9, (0, -120, 0), (0.6, 1))], 1024, None),
    "drive_rail": ("Drive rail", "A plastic rail clipped to the side of the drive. It slides and locks without screws.", [(12, (-60, 0, 0), (0, 0.25))], 512, None),
    "cd_drive": ("CD-ROM drive", "The discs of IRIX and its programs go in here.", [(12, (0, -330, 0), (0.25, 1))], 1024, None),
    "power_supply": ("Power supply", "430 watts at most, made by NMB.", [(14, (0, -3, 0), (0, 0.05)), (14, (-44, 0, 0), (0.05, 0.15)), (14, (0, -12.5, 0), (0.15, 0.22)), (14, (0, 0, -8), (0.22, 0.26)), (14, (-216, 0, 0), (0.26, 0.7)), (14, (0, 0, 120), (0.7, 1))], 1024, None),
    "processor": ("Processor board", "One MIPS R14000 with its cache. SGI calls this board a PIMM.", [(15, (-42, 0, 0), (0, 0.3)), (15, (0, 100, 0), (0.3, 0.6)), (15, (-150, 0, 0), (0.6, 1))], 1024, None),
    "main_board": ("System board", "It joins processor, memory, graphics and PCI cards through two large bridge chips.", [(16, (-3, -9.1, 0), (0, 0.2)), (16, (-105, 0, 0), (0.2, 1))], 2048, None),
    "chassis": ("Steel case", "A steel tower with an open side. The front wall is full of holes for the air.", [], 2048, None),
    "keyboard": ("Keyboard", "The slate version of SGI's keyboard.", [], 2048, None),
    "mouse": ("Mouse", "The slate mouse of SGI, made by Logitech.", [], 1024, None),
    "cable_desk": ("Cables", "Power, monitor, keyboard and mouse all plug into the rear.", [], None, None),
}  # fmt: skip


def open_art(a):
    return fuel_inside_art.artwork(a)


def materials(a, ink):
    """Materials of the inside beside those of the closed machine."""
    import bpy
    import pipeline as pl

    old = {q.name: q for q in bpy.data.materials}
    m = bd.materials(a, {})
    m["carrier"] = pl.material("carrier", "#74757c", 0.55, grain=a, normal=0.15)
    return m | {"all": old}


def _box(obs):
    v = [q.co for o in obs for q in o.data.vertices]
    return [(min(q[i] for q in v), max(q[i] for q in v)) for i in range(3)]


def _opening(sheet, unit, gap, mat):
    """Widen the opening of a sheet so that the unit behind it can pass. The unit's own flange hides the change."""
    (x0, x1), _, (z0, z1) = _box(unit)
    geo.cut(sheet, [geo.box("s", (x1 - x0 + 2 * gap, 12, z1 - z0 + 2 * gap), ((x0 + x1) / 2, 487, z0 - gap), None, 0)], mat)


def shifted(q, by):
    """A motion of INFO, whose hinges are given in the frame of the tower, at the tower's place on the desk."""
    if isinstance(q, dict):
        return q | {"at": [c + d for c, d in zip(q["at"], (by[0], by[2], -by[1]), strict=True)]}
    return move(*q)


def open_kit(a, arts):
    import bpy

    from machines.fuel import front, model as desk

    kit = desk.build(a, arts)
    groups = tuple(kit["groups"])
    old = closed(kit, *groups)
    at = desk.TOWER
    ink = arts["inside"]
    m = materials(a, ink)
    tower = [o for g in ("system", "panel_screws", "panel_side", "panel_door", "panel_bezel") for o in old[g]]
    put(tower, tuple(-c for c in at))
    out = units(m, ink)
    unit = {}
    for o in old["system"]:
        q = o.name.split(".")[0]
        unit.setdefault(next(u for u in ("chassis", "top_cover", "psu", "io_panel", "pci_blank", "pci_cover", "gfx_bracket", "rear_fan", "cdrom") if q.startswith(u)), []).append(o)
    # the closed model's plain front wall and inner edges give way to the ones made here
    gone = [o for o in unit["chassis"] if any(q in o.name for q in ("frontwall", "post"))]
    gone += [o for o in unit["chassis"] if "sill" in o.name and _box([o])[2][0] > 400]  # the frame of the open side has its own
    # of the fan only the rivets stay in the wall: the fan itself is made here
    gone += [o for o in unit["rear_fan"] if "rivet" not in o.name]
    unit = {u: [o for o in obs if o not in gone] for u, obs in unit.items()}
    for o in gone:
        bpy.data.objects.remove(o)
    rear = next(o for o in unit["chassis"] if "rearwall" in o.name)
    zinc = rear.data.materials[0]
    screws = [o for o in unit["gfx_bracket"] if _box([o])[0][1] > 43 or _box([o])[0][0] < -75]
    bracket = [o for o in unit["gfx_bracket"] if o not in screws]
    _opening(rear, unit["io_panel"], 0.3, zinc)
    _opening(rear, bracket, 0.3, zinc)
    out["main_board"] += unit["io_panel"]
    out["graphics"] += bracket
    out["power_supply"] += unit["psu"]
    k = ib.loose(ink)
    k.at(5.8, 483.4, 429, rx=-90)
    k.tube([(43, 0), (43, 0.6), (0, 0.6)], "black", n=36)  # the dark behind the rings of its fan
    out["power_supply"].append(k.make("bits", m["print"]))
    out["cd_drive"] += unit["cdrom"]
    out["chassis"] += [*unit["chassis"], *unit["top_cover"], *unit["pci_blank"], *unit["pci_cover"], *unit["rear_fan"], *screws]
    out["chassis"] += case.wall(m, ink)
    out["switches"] = case.switches(m, ink)
    out["side_panel"], out["side_screws"] = old["panel_side"], old["panel_screws"]
    out["door"] = old["panel_door"]
    out["bezel"] = [*old["panel_bezel"], *case.carrier(m, ink)]
    put([o for obs in out.values() for o in obs], at)
    out |= {g: old[g] for g in ("keyboard", "mouse")}
    out["cable_desk"] = old["cables"]
    swap = {"graphics": ("alu", "zinc", "frame"), "main_board": ("zinc",), "power_supply": ("pale",), "chassis": ("pale",)}
    now = {"alu": "alu", "zinc": "zinc", "frame": "zinc", "pale": "psuzinc"}
    for name, those in swap.items():  # draw calls
        merge(out[name], [(m[q], m["all"][now[q]]) for q in those])
    made = []
    tx, ty, _ = at
    for name, (label, note, moves, size, parent) in INFO.items():
        part = Part(name, label, out.pop(name), [shifted(q, at) for q in moves], parent, note=note)
        part.ao = (size, size) if size else None
        made.append(part)
        if name == "bezel":
            part.motions = [hinge(2, (tx + desk.PIVOT[0], ty + desk.PIVOT[1], 240), (0, 0, 1), desk.SWING, (0, 0.6)), move(2, (0, -60, 0), (0.6, 0.8))]
        if name == "door":
            hx, hy = front.HINGE
            part.motions = [hinge(2, (tx + hx, ty + hy, 410), front.LEAN, desk.DOOR, (0.75, 1)), move(2, (0, -8, 0), (0.75, 0.85))]
    if out:
        raise ValueError(f"parts without a row in INFO: {json.dumps(list(out))}")
    return {"parts": made, "steps": STEPS, "at": (0, 0, 0), "replaces": list(groups)}
