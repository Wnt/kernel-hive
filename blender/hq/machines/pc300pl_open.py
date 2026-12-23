"""The IBM PC 300PL 6862 opened: chassis, cover, and the order in which it comes apart.

The order follows IBM's "Installing Options in Your Personal Computer" for types 6275 and 6862 as far as its headings go (cover, drive
cage turned up, drives, cage turned back); the rest follows from what holds what. Everything is modelled in the frame of the case
(pc300pl_case.py) and moved to the desk at the end. Sources: pc300pl.sources.md, "Inside".
"""

import commodore as cbm
import geo
import openable as op
import pipeline as pl

from machines import pc300pl_boards as brd
from machines import pc300pl_case as case
from machines import pc300pl_drives as drv
from machines import pc300pl_inart as inart
from machines import pc300pl_layout as lay
from machines import pc300pl_rear as rear
from machines import place
from machines.pc300pl_boards import Kit
from machines.pc300pl_chassis import chassis, stem

STEPS = [
    "Unlock the cover and lift it off", "Unplug the sound and diskette cables", "Swing the drive cage up on its two bolts", "Take out the hard disk and its flat cable",
    "Swing the cage back, lift it out and slide out the CD-ROM drive", "Undo one screw: diskette drive out, then the front fan", "Undo four screws and lift out the power supply",
    "Slide the system board out of the riser card and lift it out", "Lift out the riser card", "Pull the processor, the memory and the battery",
]  # fmt: skip
REAR_PORTS = ("ioshield", "ioedge", "jring", "jhole", "jack", "rj", "usb", "dshell", "dface", "kbdring", "p_strip_high")


def open_art(a):
    return inart.artwork(a)


def mid(o):
    v = o.data.vertices
    return geo.Vector([(min(q.co[i] for q in v) + max(q.co[i] for q in v)) / 2 for i in range(3)])


def take(obs, want):
    """Remove from `obs` and return what `want(name, middle)` picks."""
    got = [o for o in obs if want(stem(o), mid(o))]
    for o in got:
        obs.remove(o)
    return got


def cover(m, arts, obs):
    """The closed model's plastic with the steel plate, its rivets and the label inside."""
    z = case.H - 3.4
    x0, x1 = case.STEP_X + 5, case.W / 2 - 5
    plate = geo.box("lplate", (x1 - x0, 396, 0.8), ((x0 + x1) / 2, 222, z), m["zinc"], 0)
    low = geo.box(
        "lplate",
        (case.STEP_X + case.W / 2 - 8, 390, 0.8),
        ((case.STEP_X - case.W / 2) / 2, 220, case.STEP_Z - 3.4),
        m["zinc"],
        0,
    )
    k = Kit(arts)
    for x in (-108, -20, 70, 150, 206):
        for y in (40, 160, 290, 408):
            k.at(x, y, z, 0, 180).tube([(3.4, 0), (3.2, 0.5), (1.6, 0.8)], "white", "z", 12)
    k.at(20, 196, z - 0.06, 0, 180).label("sticker", 190, 118)
    for i in range(16):  # spring fingers along the front and the rear edge
        for y in (28, 416):
            k.at(-108 + 21 * i, y, z - 0.7).box(13, 5, 0.7, "copper", floor=True)
    return [*obs, plate, low, k.make("bits_cover", m["inside"])]


def open_kit(a, arts):
    from machines import pc300pl as machine

    c = op.closed(machine.build(a, arts), "system")
    m = machine.materials(a)
    m["inside"] = pl.material("inside", "#ffffff", 0.55, tex=f"{a}/pc_inside.png")
    m["galv"] = pl.material("galv", "#a4a9ac", 0.45, 0.15)  # drives and supply are bluer and darker than the tray
    m["zincin"] = pl.material("zincin", "#909397", 0.5, 0.15)  # bare zinc inside, darker than the drives (B/03)
    m["alu"] = pl.material("alu", "#c4c7ca", 0.42, 0.2)
    m["housing"] = pl.material("housing", "#cec4aa", 0.6)
    arts["m"] = m
    back = tuple(-v for v in machine.UNIT)
    body, lid = place(c["system"], back), place(c["panel_cover"], back)
    print("[hq] body", sorted({stem(o) for o in body}), flush=True)

    for o in take(body, lambda n, p: n == "tfront"):
        geo.bpy.data.objects.remove(o)
    face = take(body, lambda n, p: p.y < 200 and p.x > 55 and p.z > 74 and not n.startswith("t"))
    slit = take(body, lambda n, p: n in ("fdbody", "fdface", "fdslot", "fdeject"))
    screws = take(body, lambda n, p: n in ("hexscrew", "hexslot"))
    mains = take(
        body,
        lambda n, p: (
            p.y > 390
            and p.x > 72
            and (
                n.startswith(("vs", "inlet", "blade", "fmotor", "iec"))
                or (n not in ("splate", "rsheet") and abs(p.x - 88.1) < 14 and abs(p.z - rear.Z(23.0)) < 12)
            )
        ),
    )
    ports = take(
        body,
        lambda n, p: (
            390 < p.y < rear.FACE + 0.02
            and -197 < p.x < 35
            and p.z < 53
            and not n.startswith(("s", "u", "r", "nib", "p_strip_low", "tbottom", "dimple", "foot"))
            or n.startswith(REAR_PORTS)
        ),
    )
    for o in [*face, *slit]:
        if stem(o) in ("cdbody", "fdbody"):
            o.data.materials[0] = m["galv"]
    for title, obs in (("cd", face), ("fdd", slit), ("mains", mains), ("ports", ports), ("rest", body)):
        print("[hq]", title, sorted({stem(o) for o in obs}), flush=True)

    group = {
        "chassis": chassis(m, arts, body), "panel_cover": cover(m, arts, lid), "drive_cage": drv.cage(m, arts), "drive_cdrom": drv.cd(m, arts, face), "drive_disk": drv.disk(m, arts),
        "drive_diskette": drv.diskette(m, arts, slit), "psu": drv.supply(m, arts, mains), "screws_psu": screws, "leads_main": drv.loom_main(arts), "leads_drives": drv.loom_drives(arts),
        "cable_ide": drv.cable_ide(arts), "cable_diskette": drv.cable_diskette(arts), "cable_audio": drv.cable_audio(arts), "fan_front": drv.fan_front(m, arts),
        "mainboard": [*brd.system_board(arts), *ports], "riser": brd.riser_card(arts), "ic_cpu": brd.processor(arts), "battery": brd.battery(arts), **{f"ram_{i + 1}": brd.memory(arts, i) for i in range(3)},
    }  # fmt: skip
    for obs in group.values():
        cbm.swatch(obs, arts["swatch"], m["plate"])
        place(obs, machine.UNIT)
    return {"parts": parts(group), "steps": STEPS, "replaces": ["system"], "at": (0, 0, 0)}


def parts(g):
    P, go = op.Part, op.move
    big, mid_, low = (2048, 1024), (1024, 1024), (512, 512)
    y0 = -95
    pivot = (0, drv.PIVOT[0] + y0, drv.PIVOT[1])

    def swing(step, deg, span=(0, 1)):
        return op.hinge(step, pivot, (1, 0, 0), deg, span)

    up = [swing(3, -168)]
    riser_to = (-400, 455, 62)
    fan_to = (-425, -230, 50)
    out = [
        P("chassis", "Chassis", g["chassis"], [], ao=big, note="Zinc-plated steel. Its walls are folded over at the top. The small wall lengthwise in the middle parts the boards from the drives and the supply."),
        P("panel_cover", "Cover", g["panel_cover"], [go(1, (0, -52, 370), (0, 0.6)), go(1, (0, 244, 0), (0.6, 1))], ao=big, note="The whole outer shell in one piece. A label inside shows the boards and the switch settings."),
        P("cable_ide", "Flat cable of the CD-ROM drive and hard disk", g["cable_ide"], [go(4, (12, 0, 0), (0, 0.12)), go(4, (0, -72, 0), (0.12, 0.3)), go(4, (0, 0, 190), (0.3, 0.6)), go(4, (-10, -390, -192), (0.6, 1))], note="One ribbon from the riser card carries the data of both drives."),
        P("cable_diskette", "Diskette drive cable", g["cable_diskette"], [go(2, (-13, 6, 0), (0.25, 0.45)), go(6, (0, 0, 130), (0.25, 0.45)), go(6, (-40, -465, -195), (0.45, 0.7))], note="Its blue plug goes into the riser card. The four leads beside it bring the drive its power."),
        P("cable_audio", "CD sound cable", g["cable_audio"], [go(2, (0, 4, 12), (0, 0.1)), go(2, (-12, 7, 0), (0.1, 0.2)), go(2, (2, 0, 158), (0.2, 0.45)), go(2, (-262, -650, 0), (0.45, 0.8)), go(2, (0, 0, -180), (0.8, 0.95))], note="Takes the sound of music CDs to the audio circuit on the system board."),
        P("drive_cage", "Drive cage", g["drive_cage"], [*up, swing(5, 168, (0, 0.4)), go(5, (0, 0, 150), (0.3, 0.6)), go(5, (330, 150, -178), (0.6, 0.85))], ao=mid_, note="Turns up on two bolts, so the hard disk underneath can be reached."),
        P("drive_cdrom", "CD-ROM drive", g["drive_cdrom"], [go(5, (0, -225, 0), (0.8, 0.93)), go(5, (0, 0, -45), (0.92, 1))], parent="drive_cage", ao=low, note="LG CRD-8322B, 32-speed."),
        P("drive_disk", "Hard disk", g["drive_disk"], [*up, go(4, (0, -7.8, -1.7), (0, 0.15)), go(4, (0, -30, 141), (0.15, 0.5)), go(4, (330, 0, 0), (0.5, 1)), swing(5, 168, (0, 0.4)), go(5, (0, -292, -174), (0, 0.4))], ao=low, note="IBM DPTA-373420, 34.2 GB: the drive the start-up screen of the reference machine names."),
        P("drive_diskette", "Diskette drive", g["drive_diskette"], [go(6, (0, 0, 150), (0, 0.2)), go(6, (-150, -205, 0), (0.2, 0.38)), go(6, (0, 0, -230), (0.38, 0.5))], ao=low, note="Sony MPF920. One screw holds it to the front wall."),
        P("fan_front", "Front fan", g["fan_front"], [go(6, (-9, 0, 0), (0.45, 0.5)), go(6, (0, 0, 150), (0.5, 0.68)), go(6, (fan_to[0] - drv.FC[0] + 9, fan_to[1] - drv.FC[1] - y0, 0), (0.68, 0.86)), go(6, (0, 0, -148), (0.86, 1)), op.hinge(6, (drv.FC[0], drv.FC[1] + y0, 0), (0, 0, 1), 150, (0.68, 0.86))], ao=low, note="Nidec BETA V in a plastic holder that also carries the wires."),
        P("screws_psu", "Power supply screws", g["screws_psu"], [go(7, (0, 32, 0), (0, 0.25)), go(7, (0, 0, 100), (0.25, 0.5))], note="Four screws in the rear of the case hold the power supply."),
        P("psu", "Power supply", g["psu"], [go(7, (0, -45, 0), (0.25, 0.4)), go(7, (0, 0, 140), (0.4, 0.65)), go(7, (330, 260, 0), (0.65, 0.85)), go(7, (0, 0, -140), (0.85, 1))], ao=mid_, note="Delta Electronics, 145 W."),
        P("leads_main", "Power leads of the boards", g["leads_main"], [go(2, (3, 0, 0), (0.5, 0.8))], parent="psu", note="They plug into the riser card, not into the system board."),
        P("leads_drives", "Power leads of the drives", g["leads_drives"], [], parent="psu", note="They bring power from the supply to the CD-ROM drive and the hard disk."),
        P("mainboard", "System board", g["mainboard"], [go(8, (-12.5, -24, 0), (0, 0.3)), go(8, (0, 0, 150), (0.3, 0.55)), go(8, (-323.5, -3, 0), (0.55, 0.83)), go(8, (0, 0, -120), (0.83, 1))], ao=big, note="NLX form, Intel 440BX chips, S3 Trio3D graphics, Crystal sound and Intel Ethernet on one board."),
        P("riser", "Riser card", g["riser"], [go(9, (-16, 0, 6), (0, 0.15)), go(9, (0, 0, 122), (0.15, 0.5)), go(9, (riser_to[0] - brd.RX + 16, riser_to[1] - (brd.RY - lay.RW / 2 + y0), 0), (0.5, 0.82)), go(9, (0, 0, -123), (0.82, 1)), op.hinge(9, (brd.RX, brd.RY - lay.RW / 2 + y0, 0), (0, 0, 1), 90, (0.5, 0.82))], ao=mid_, note="Three PCI and two ISA slots. The system board plugs into its lower edge."),
        P("ic_cpu", "Pentium II processor", g["ic_cpu"], [go(10, (0, 0, 100), (0, 0.6))], parent="mainboard", ao=low, note="350 MHz, in a cartridge that stands in Slot 1."),
        P("battery", "Battery", g["battery"], [go(10, (0, 0, 60), (0.3, 0.8))], parent="mainboard", note="Keeps the clock running and the settings stored while the computer is off."),
    ]  # fmt: skip
    out += [
        P(
            f"ram_{i + 1}",
            f"Memory module {i + 1}",
            g[f"ram_{i + 1}"],
            [go(10, (0, 0, 85 - 30 * i), (0.15 + 0.12 * i, 0.7 + 0.12 * i))],
            parent="mainboard",
            note=("A plug-in board with 168 contacts and eight memory chips on each side.", "It stands in a socket of its own beside module 1.", "The third module. All three memory sockets of this board are in use.")[i],  # fmt: skip
        )
        for i in range(3)
    ]
    return out
