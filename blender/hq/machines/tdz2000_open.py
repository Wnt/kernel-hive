"""The TDZ 2000 taken apart. The order follows Intergraph's setup guide and the 1997 video: top cover, left side, then the supply that swings
out. The rest of the order, and all places on the floor, are ours. Sources: tdz2000.sources.md, "Inside"."""

import commodore as cbm
import openable as op
import pipeline as pl

STEPS = [
    "Unplug the mains cord and lift off the top cover",
    "Draw off the left side panel and lift out the front door",
    "Unplug the flat cables and the power leads",
    "Swing out the power supply and lift it away",
    "Draw out the four expansion cards",
    "Slide the CD-ROM drive, the diskette drive and the bay covers out forward",
    "Take out the shelf over the cards and the cage with the two disks",
    "Pull the two processors and the memory",
    "Take out the two fans",
    "Lift out the main board",
]
L, B, S, T = (2048, 2048), (1024, 1024), (512, 512), (256, 256)
CPU = "In a cartridge with its cache. Gold-coloured fins without a fan of their own; the large fan at the rear draws air over them."
RAM = "A module of memory chips in one of four sockets."
CARD = "This card is the museum's choice: Apple's Rhapsody had a driver for it. "
NAMES = {
    "frame": ("Frame and front", "Zinc-plated steel. The board stands on the right wall; the front carries the lamps and the vents.", L),
    "base": ("Expansion base", "It widens the foot of the tower. No picture we found shows it open, so it stays shut.", B),
    "cord": ("Mains cord", "It plugs into the supply. The socket beside it could feed a display.", None),
    "cover": ("Top cover", "The middle of the front frame comes off with it.", B),
    "side_left": ("Left side panel", "Blue steel with its part of the skirt.", B),
    "door": ("Front door", "It lifts and slides in over the drives, or comes out altogether.", S),
    "cable_scsi": ("Disk cable", "50 wires, from the SCSI card to both disks. Its route is our estimate.", T),
    "cable_cd": ("CD-ROM cable", "From the main board to the CD-ROM drive.", T),
    "cable_fd": ("Diskette cable", "Blue, as in the maker's own picture.", T),
    "loom": ("Power leads", "Shown apart so that you see them; on the real machine they stay on the supply.", None),
    "supply": ("Power supply", "It swings out on the left edge of the rear, so that the board can be reached without taking it out.", S),
    "card_video": ("Graphics card", CARD + "It is a Matrox Millennium. Intergraph sold the machine with its own RealiZm 3D boards.", S),
    "card_scsi": ("SCSI card", CARD + "It is an Adaptec AHA-2940; the disks hang on it.", S),
    "card_net": ("Network card", CARD + "It has a chip of Digital's 21x4x family.", S),
    "card_sound": ("Sound card", CARD + "It is a Sound Blaster 16, in the only ISA slot.", S),
    "cdrom": ("CD-ROM drive", "Behind the front door, with a tray.", S),
    "floppy": ("Diskette drive", "3.5 inches, in a bracket that fills the wider bay.", S),
    "blanks": ("Bay covers", "Two places for more drives. The slots let air in.", T),
    "brace": ("Shelf", "A slotted sheet between the cards and the supply.", T),
    "cage": ("Disk cage", "Four places for 3.5-inch disks.", T),
    "disk_1": ("Hard disk 1", "The DISK lamp on the front lights when the disks work.", T),
    "disk_2": ("Hard disk 2", "Alike.", T),
    "cpu_1": ("Processor 1", "Pentium II. " + CPU, S),
    "cpu_2": ("Processor 2", "Alike. Windows NT shared the work between the two.", S),
    "ram_1": ("Memory module 1", RAM, None),
    "ram_2": ("Memory module 2", "Alike.", None),
    "fan_rear": ("Rear fan", "120 mm. Its wire guard stays on the frame.", S),
    "fan_front": ("Front fan", "It cools the cards. Its place is our estimate.", T),
    "board": ("Main board", "Intergraph's own: two processors, four memory sockets, one AGP slot, six PCI slots and one ISA slot.", L),
}  # fmt: skip
PARENT = {"disk_1": "cage", "disk_2": "cage"}
HIGH = 742.0


def ways(box):
    from machines.h500_open import POSES, way

    POSES.clear()

    def w(n, step, a, b, first, to, turns=(), **k):
        return way(n, step, a, b, box[n], first, to, turns, parent=PARENT.get(n), **{"high": HIGH, **k})

    ax, ay, az = (1, 0, 0), (0, 1, 0), (0, 0, 1)
    out = {
        "frame": [],
        "base": [],
        "cord": w("cord", 1, 0, 0.45, [(0, 150, 0)], (330, 505), [(ax, 90)], high=0),
        "cover": w("cover", 1, 0.3, 1, [(0, 0, 60)], (346, 40)),
        "side_left": w("side_left", 2, 0, 0.6, [(-70, 0, 0)], (740, 30), [(ay, -90)]),
        "door": w("door", 2, 0.5, 1, [(0, -70, 0)], (570, -722), [(ax, -90)]),
        "cable_scsi": w("cable_scsi", 3, 0.15, 0.6, [(-190, 0, 0)], (760, -700), [(ax, -90)]),
        "cable_cd": w("cable_cd", 3, 0.3, 0.75, [(-190, 0, 0)], (1050, -570), [(ax, -90)]),
        "cable_fd": w("cable_fd", 3, 0.5, 1, [(-190, 0, 0)], (900, -700), [(ax, -90)]),
        "loom": w("loom", 3, 0, 0.45, [(-190, 0, 0)], (1095, -860), [(ay, -90)]),
        "card_video": w("card_video", 5, 0, 0.5, [(-8, -6, 0), (0, -20, 0), (-190, 0, 0)], (-330, -720), [(ay, 180)]),
        "card_scsi": w("card_scsi", 5, 0.15, 0.65, [(-8, -6, 0), (0, -20, 0), (-190, 0, 0)], (-190, -720), [(ay, 180)]),
        "card_net": w("card_net", 5, 0.3, 0.8, [(-8, -6, 0), (0, -20, 0), (-190, 0, 0)], (-50, -720), [(ay, 180)]),
        "card_sound": w("card_sound", 5, 0.45, 1, [(-8, -6, 0), (0, -20, 0), (-190, 0, 0)], (90, -740)),
        "cdrom": w("cdrom", 6, 0, 0.6, [(0, -230, 0)], (330, -520)),
        "floppy": w("floppy", 6, 0.2, 0.8, [(0, -230, 0)], (490, -520)),
        "blanks": w("blanks", 6, 0.4, 1, [(0, -80, 0)], (730, -440), [(ax, -90)]),
        "brace": w("brace", 7, 0, 0.5, [(-190, 0, 0)], (1100, 100)),
        "cage": w("cage", 7, 0.3, 0.75, [(-190, 0, 0)], (320, -330)),
        "disk_1": w("disk_1", 7, 0.72, 1, [(0, -205, 0), (240, 0, 0)], (600, -330), high=0),
        "disk_2": w("disk_2", 7, 0.6, 0.88, [(0, -205, 0), (100, 0, 0)], (460, -330), high=0),
        "cpu_1": w("cpu_1", 8, 0, 0.55, [(-200, 0, 0)], (230, -720)),
        "cpu_2": w("cpu_2", 8, 0.15, 0.7, [(-200, 0, 0)], (330, -720)),
        "ram_1": w("ram_1", 8, 0.3, 0.85, [(-160, 0, 0)], (410, -720)),
        "ram_2": w("ram_2", 8, 0.45, 1, [(-160, 0, 0)], (460, -720)),
        "fan_rear": w("fan_rear", 9, 0, 0.75, [(0, -14, 0), (-190, 0, 0)], (1075, -330), [(ax, -90)]),
        "fan_front": w("fan_front", 9, 0.25, 1, [(0, 3, 0), (0, 0, 173), (-190, 0, 0)], (938, -330), [(ax, -90)]),
        "board": w("board", 10, 0, 1, [(-300, 0, 0)], (-160, -482), [(ay, 90)]),
    }
    # the supply turns about the left edge of the rear, then leaves
    p = (-88.0, 272.0, 0.0)
    cx, cy, cz = (sum(q) / 2 for q in box["supply"])
    nx, ny = p[0] + (cy - p[1]), p[1] - (cx - p[0])
    low = box["supply"][2][0]
    out["supply"] = [
        op.move(4, (0, -5, 0), (0, 0.06)),
        op.hinge(4, p, az, -90, (0.06, 0.45)),
        op.move(4, (-30, 0, 0), (0.45, 0.52)),
        op.move(4, (0, 0, HIGH - low), (0.52, 0.68)),
        op.move(4, (780 - nx + 30, -330 - ny + 5, 0), (0.68, 0.88)),
        op.move(4, (0, 0, -HIGH), (0.88, 1)),
    ]
    assert cz > low
    return out


def open_art(a):
    from machines import tdz2000_inart as inart

    return {"inside": inart.artwork(a)}


def open_kit(a, arts):
    import geo

    from machines import tdz2000 as mac
    from machines import tdz2000_board as board
    from machines import tdz2000_cables as cables
    from machines import tdz2000_cards as cards
    from machines import tdz2000_dim as dim
    from machines import tdz2000_rear as rear
    from machines import tdz2000_units as unit
    from machines.dl380g9_kit import rect, sheet
    from machines.h500_open import limits

    m = mac.materials(a, arts)
    m["inside"] = pl.material("tdz_inside", "#ffffff", 0.5, tex=f"{a}/tdz_inside.png")
    arts = arts | {"xt": arts["inside"]}
    p = mac.parts(m, arts)
    for ob in p.pop("rear"):
        pl.bpy.data.objects.remove(ob)
    guard = [o for o in p["fan"] if o.name.split(".")[0] not in ("fan_back", "hub", "blade", "fan_tube")]
    turning = [o for o in p["fan"] if o not in guard]
    objs = {
        "frame": [*p["bezel"], *p["fascia"], *p["side_right"], *rear.rear(m, arts, True), *guard, *(o for i in (0, 2, 4, 6) for o in p[f"slot_{i}"]), *unit.frame(m, arts)],
        "base": p["base"], "cord": p["cord"], "cover": p["cover"], "side_left": p["side_left"], "door": p["door"],
        "cable_scsi": cables.cable_scsi(m, arts), "cable_cd": cables.cable_cd(m, arts), "cable_fd": cables.cable_fd(m, arts), "loom": cables.loom(m, arts),
        "supply": p["supply"] + unit.supply(m, arts), "cdrom": p["cdrom"] + unit.cdrom(m, arts), "floppy": p["floppy"] + unit.floppy(m, arts), "blanks": p["blank_1"] + p["blank_2"],
        "brace": unit.brace(m, arts), "cage": unit.disk_cage(m, arts), "disk_1": unit.disk(m, arts, 0), "disk_2": unit.disk(m, arts, 1),
        "cpu_1": board.processor(m, arts, 0), "cpu_2": board.processor(m, arts, 1), "ram_1": board.memory(m, arts, 0), "ram_2": board.memory(m, arts, 1),
        "fan_rear": turning + unit.fan(m, arts, True), "fan_front": unit.fan(m, arts, False), "board": board.mainboard(m, arts),
        **{f"card_{n}": p[f"slot_{i}"] + cards.card(m, arts, n) for i, n in rear.CARDS.items()},
    }  # fmt: skip
    for n, s in (("frame", 1), ("side_left", -1)):  # fold under the top cover, so that no light shows in the joint
        fold = rect(dim.SEAM + 2, dim.DEPTH - 5, dim.SIDE_TOP - 9, dim.SIDE_TOP + 1.5)
        objs[n].append(sheet("lip", fold, [], s * (dim.HALF - 2.5), s * (dim.HALF - 3.0), m["blue"], "x"))
    box = {}
    for n, obs in objs.items():
        gone = [o for o in obs if o.name.startswith("fill_")]
        for ob in gone:
            pl.bpy.data.objects.remove(ob)
        objs[n] = [o for o in obs if o not in gone]
        for ob in objs[n]:
            geo.move(ob, mac.AT)
        cbm.swatch(objs[n], arts["swatch"], m["print"])
        box[n] = limits(objs[n])
    move = ways(box)
    parts = [
        op.Part(n, title, objs[n], move[n], PARENT.get(n), ao=ao, note=note) for n, (title, note, ao) in NAMES.items()
    ]
    return {"parts": parts, "steps": STEPS, "replaces": ["case", "base", "rear"], "at": (0, 0, 0), "cables": []}
