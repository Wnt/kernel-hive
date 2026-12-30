"""SGI O2, openable: what comes off, in which order, and what each part is.

The order follows the photos of a machine taken apart module by module: everything but the drive slides out of the rear.
Modules are built lying down (`o2_boards`, `o2_units`) and `stand` turns them into their bays.
"""

import json

import geo
from machines import place as put
from machines.o2 import boards as bd, case, inside_art as o2_inside_art, shape as sh, units as un
from openable import Part, closed, hinge, move

DESK = -131.0  # the insides are laid out from the front of the case; the closed machine from its middle
REAR = 246.0  # face of the modules, from the front of the machine
SYSTEM = (84.5, REAR, 11.0)  # corner of a lying module: x of its underside, y of its face, z of its foot
DISK = (1.0, REAR, 33.5)
SOUND = (-66.0, REAR, 33.5)


def stand(obs, at):
    """Lying module -> its bay: x of the module becomes height, its upper side looks to the left (seen from the front)."""
    for o in obs:
        geo.move(o, at, (0, -90, 0))
    return obs


def seat(p, at):
    """The same for a point."""
    return (at[0] - p[2], at[1] + p[1], at[2] + p[0])


def turn(v):
    """The same for a direction."""
    return (-v[2], v[1], v[0])


def units(m, arts):
    m["lid"] = m["bay"]
    return {
        "module_tray": stand(bd.tray(m, arts), SYSTEM),
        "module_lever": stand(bd.latch(m), SYSTEM),
        "main_board": stand(bd.board(m, arts), SYSTEM),
        "adapter": stand(bd.adapter(m, arts), SYSTEM),
        "processor": stand(bd.cpu(m, arts), SYSTEM),
        "memory": stand([o for i in range(6) for o in bd.memory(m, arts, i)], SYSTEM),
        "card_tray": stand(bd.card_tray(m, arts), SYSTEM),
        "disk_sled": stand(un.sled(m, arts), DISK),
        "hard_disk": stand(un.disk(m, arts), DISK),
        "av_module": stand(un.av(m, arts), SOUND),
        "power_supply": un.supply(m, arts),
        "cd_drive": un.drive(m, arts),
        "chassis": un.chassis(m, arts),
        "front_plane": un.front_plane(m, arts),
    }


STEPS = (
    "Unplug the cords, swing the lever out and pull the system module from the rear",
    "Lift the card tray off the module",
    "Take the flat panel adapter and the processor module off their sockets",
    "Pull the memory modules",
    "Pull the disk sled out, and the cover of the empty bay",
    "Take the disk off its sled",
    "Pull the audio and video module out",
    "Take out the power supply with its grille",
    "Lift off the lid, take the door of the CD tray and unclip the blue skin",
    "Take out the CD-ROM drive",
    "Lift the front plane out",
)
UP = turn((0, 0, 1))  # away from the main board


def off(by):
    return tuple(by * c for c in UP)


# id: name, note, motions (step, by, span), side of its AO map, parent
INFO = {
    "keyboard": ("Keyboard", "The granite keyboard that SGI shipped with its workstations of the time.", [], 2048, None),
    "mouse": ("Mouse", "Three buttons, as IRIX expects.", [], 512, None),
    "cable_rear": ("Cords", "Power, monitor, keyboard and mouse all plug into the rear.", [(1, (0, 60, 0), (0, 0.15)), (1, (-200, 0, 0), (0.15, 0.25)), (1, (0, 165, 0), (0.25, 0.46))], None, None),
    "module_tray": ("System module", "The whole computer on one tray: it comes out without a tool.", [(1, (0, 330, 0), (0.55, 0.85)), (1, (170, 0, 0), (0.85, 1))], 2048, None),
    "module_lever": ("Lever", "Swinging it out pushes the module off the socket at the front of the case.", [], 512, "module_tray"),
    "main_board": ("Main board", "The O2 has one memory for everything: programs, picture, video and textures share it.", [], 2048, "module_tray"),
    "card_tray": ("Card tray", "Holds one PCI card on a riser board. The machine will not start without it.", [(2, off(120), (0, 0.6)), (2, (0, 75, 0), (0.6, 1))], 1024, "module_tray"),
    "adapter": ("Flat panel adapter", "It drives the wide 1600SW monitor.", [(3, (0, -5, 0), (0, 0.06)), (3, off(12), (0.06, 0.12)), (3, (0, -7, 0), (0.12, 0.16)), (3, off(63), (0.16, 0.5)), (3, (0, 60, 0), (0.5, 0.7))], 1024, "main_board"),
    "processor": ("Processor module", "A MIPS R5000 on a small board of its own, so it can be changed without the main board.", [(3, off(70), (0.4, 1))], 1024, "main_board"),
    "memory": ("Memory modules", "They go in pairs: six of the eight sockets are filled.", [(4, off(55), (0, 1))], 1024, "main_board"),
    "disk_sled": ("Disk sled", "The disk slides in on it from the rear and plugs itself in. The lever locks it.", [(5, (0, 280, 0), (0.4, 0.8)), (5, (45, 0, 0), (0.8, 1))], 1024, None),
    "bay_cover": ("Cover of the second bay", "A second disk goes in here.", [(5, (0, 380, 0), (0, 0.4))], None, None),
    "hard_disk": ("Hard disk", "IBM, 3.5-inch SCSI; one connector carries both data and power.", [(6, off(75), (0, 1))], 1024, "disk_sled"),
    "av_module": ("Audio and video module", "Its sockets look out through the side of the case.", [(7, (1, 0, 0), (0, 0.08)), (7, (0, 260, 0), (0.08, 0.6)), (7, (-40, 30, 170), (0.6, 1))], 1024, None),
    "power_supply": ("Power supply", "Made by Sony. Its fan is the only one of the case.", [(8, (0, 250, 0), (0, 0.6)), (8, (0, 0, 130), (0.6, 1))], 1024, None),
    "top_cover": ("Lid", "A dark plate on top of the skin. It comes off first.", [(9, (0, 0, 470), (0, 0.4))], 512, None),
    "tray_door": ("Door of the CD tray", "The front of the CD tray, shaped to follow the curve of the skin.", [(9, (0, -90, 0), (0, 0.2)), (9, (190, 0, 0), (0.2, 0.45))], None, None),
    "skin": ("Skin", "One curved plastic shell round the steel case. It lifts off upwards.", [(9, (0, 0, 330), (0.45, 1))], 2048, None),
    "cd_drive": ("CD-ROM drive", "A SCSI drive at the top of the case. The discs of IRIX and its programs go in here.", [(10, (0, 0, 175), (0, 1))], 1024, None),
    "chassis": ("Steel case", "Every module slides into it from the rear.", [], 2048, None),
    "front_plane": ("Front plane", "The modules meet here: no cable joins them.", [(11, (0, -15.2, 0), (0, 0.1)), (11, (0, 0, 70), (0.1, 0.45)), (11, (0, -94.8, 0), (0.45, 1))], 1024, None),
}  # fmt: skip


def open_art(a):
    return o2_inside_art.artwork(a)


def side_room(y, z):
    """Half the width inside the skin at y, z (desk frame of the computer)."""
    c = sh.section(sh.BODY, [min(max(z, 5.0), 285.0)], ns=30, nc=10, nf=40)[0]
    near = [q[0] for q in c if abs(q[1] - y) < 4]
    return max(near) - case.WALL if near else 99.0


def fit(obs, gap):
    """Real cases taper a little to the front with the skin. Whatever would stand in the skin is drawn in."""
    for o in obs:
        for v in o.data.vertices:
            if v.co.y < 60 and abs(v.co.x) > 80:
                room = side_room(v.co.y, v.co.z) - gap
                if abs(v.co.x) > room:
                    v.co.x = room if v.co.x > 0 else -room
        o.data.update()


def taper(obs):
    """The same for the audio and video module, evenly through its thickness: one bend, then flat to the front."""
    import bmesh

    low, bend = -72.0, 60.0
    rate = max((1 - (side_room(y, 140) - 2.6 + low) / 19.0) / (bend - y) for y in range(-95, 50, 5))
    for o in obs:
        b = bmesh.new()
        b.from_mesh(o.data)
        bmesh.ops.bisect_plane(b, geom=[*b.verts, *b.edges, *b.faces], plane_co=(0, bend, 0), plane_no=(0, 1, 0))
        for v in b.verts:
            if v.co.x < low and v.co.y < bend:
                v.co.x = low + (v.co.x - low) * (1 - rate * (bend - v.co.y))
        b.to_mesh(o.data)
        b.free()


GONE = ("fill_rear", "fill_slots", "bracket")  # stand-ins of the closed machine


def open_kit(a, arts):
    import bpy

    from machines.o2 import model as desk

    kit = desk.build(a, arts)
    groups = tuple(kit["groups"])
    old = closed(kit, *groups)
    at = desk.AT
    ink = arts["inside"]
    m = bd.materials(a, {})
    put([o for g, obs in old.items() if g == "system" or g.startswith("panel_") for o in obs], tuple(-c for c in at))
    for g, obs in old.items():
        for o in [q for q in obs if q.name.split(".")[0] in GONE]:
            obs.remove(o)
            bpy.data.objects.remove(o)
    out = units(m, ink)
    put([o for obs in out.values() for o in obs], (0, DESK, 0))
    taper(out["av_module"])
    fit(out["chassis"], 0.6)
    fit(out["front_plane"], 0.6)

    def take(group, *names):
        got = [o for o in old[group] if o.name.split(".")[0] in names]
        old[group] = [o for o in old[group] if o not in got]
        return got

    out["module_lever"] += take("panel_system_module", "lever")
    out["module_tray"] += old["panel_system_module"]
    out["power_supply"] += [*old["panel_psu"], *take("system", "fill_psuslat")]
    for o in take("system", "fill_psu"):
        bpy.data.objects.remove(o)
    out["disk_sled"] += old["panel_disk"]
    out["bay_cover"] = old["panel_bay2"]
    out["av_module"] += old["panel_av_module"]
    out["top_cover"], out["tray_door"] = old["panel_lid"], [*old["panel_door"], *take("system", "fill_door")]
    out["skin"] = old["panel_skin"]
    for o in out["skin"]:
        if o.name.startswith("scoop"):  # its mouth ends at the plate of the sockets, which slides past it
            for v in o.data.vertices:
                v.co.x = min(v.co.x, case.AV_X - 0.6)
    out["chassis"] += old["system"]
    put([o for obs in out.values() for o in obs], at)
    out |= {"keyboard": old["keyboard"], "mouse": old["mouse"], "cable_rear": old["cables"]}
    made = []
    for name, (label, note, moves, size, parent) in INFO.items():
        part = Part(name, label, out.pop(name), [move(*q) for q in moves], parent, note=note)
        part.ao = (size, size) if size else None
        if name == "module_lever":
            x, y, z = seat((*bd.LATCH, 0), SYSTEM)
            part.motions = [hinge(1, (x + at[0], y + at[1] + DESK, z + at[2]), (1, 0, 0), -50, (0.46, 0.55))]
        made.append(part)
    if out:
        raise ValueError(f"parts without a row in INFO: {json.dumps(list(out))}")
    return {"parts": made, "steps": STEPS, "at": (0, 0, 0), "replaces": list(groups)}
