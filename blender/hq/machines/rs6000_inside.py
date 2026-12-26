"""IBM 7020-40P that comes apart: which piece belongs to which part, the steps and the motions.

The closed machine's own functions (rs6000_front, rs6000_rear) make everything the visitor has already seen; the new
insides are in rs6000_cards and rs6000_drives, all places in rs6000_layout. Order of the steps: rs6000.sources.md."""

import bpy
import commodore as cbm
import openable as op
import pipeline as pl

from inside import plated
from machines import merge
from machines import rs6000_cards as cards
from machines import rs6000_drives as drv
from machines import rs6000_front as front
from machines import rs6000_layout as lay
from machines import rs6000_rear as rear

STEPS = [
    "Open the front door",
    "Undo the cover screws",
    "Slide the cover off",
    "Pull out the cards",
    "Unplug the cables",
    "Lift off the beam and the riser",
    "Lift out the drive cages",
    "Slide the drives out of the cages",
    "Lift out the power supply",
    "Take out the fan and the card guides",
    "Lift out the system board",
    "Pull the memory modules",
]


def middle(ob):
    v = [ob.matrix_world @ q.co for q in ob.data.vertices]
    return [sum(q[i] for q in v) / len(v) for i in range(3)]


def sort_slots(obs):
    """rear.slots(): 19 fixed pieces, five brackets, then the sockets of the two cards from right to left."""
    fixed, brackets, rest = obs[:19], obs[19:24], obs[24:]
    video = [brackets[0], *(o for o in rest if middle(o)[0] > -86)]
    net = [brackets[2], *(o for o in rest if middle(o)[0] < -86)]
    return [*fixed, brackets[1], *brackets[3:]], video, net


def extra_materials(m, a):
    return m | {
        "boards": pl.material("boards", "#ffffff", 0.46, tex=f"{a}/rs_boards.png"),
        "bits": pl.material("bits", "#ffffff", 0.48, tex=f"{a}/rs_inside.png"),
        "zinc": pl.material("zinc", "#cdd0cf", 0.36, 0.7, tex=f"{a}/rs_sheet.png"),
    }


def open_kit(m, a, arts, unit):
    m = extra_materials(m, a)
    uv, rects, br = arts["in_uv"], arts["in"], arts["boards"]
    q = (m, uv, rects)
    case, door, lamps = front.bezel(m, arts) + front.cover(m), front.door(m, arts), front.lamps(m)
    panel = rear.panel(m, arts)
    # three objects a screw: 1-9 cover (right, middle, left), 10-21 supply, the rest hold the slot frames
    cover_screws, supply_screws = [*panel[1:4], *panel[7:10]], panel[10:22]
    everything = [panel[0], *panel[4:7], *panel[22:], *rear.chassis(m)]
    # the closed model's simple beam and rear rail give way to the real ones of drv.support()
    chassis = [
        o
        for o in everything
        if not o.name.startswith(("fill_", "beam")) and not (o.name.startswith("rail") and middle(o)[1] > 300)
    ]
    fixed, video, net = sort_slots(rear.slots(m, arts))
    ports = [o for o in rear.ports_row(m, arts) if not o.name.startswith("back")]
    printer = [o for o in ports if middle(o)[0] > 30]
    ports = [o for o in ports if o not in printer]
    fronts = [o for o in front.drives(m, arts) if not o.name.startswith("fill_")]
    hdd_front = [o for o in fronts if o.name.startswith("blank35")]
    fd_front = [o for o in fronts if o.name.startswith(("floppy", "eject", "fd"))]
    bay_front = [
        o for o in fronts if o.name.startswith("blank525")
    ]  # the filler strips are on the CD-ROM drive: its body is wider than the gap between them
    cd_front = [o for o in fronts if o not in (*hdd_front, *fd_front, *bay_front)]
    psu = [*rear.supply(m, arts), *rear.fan(m)]
    chassis += lamps
    for o in bpy.data.objects:  # the marks of rs6000_live are for the closed machine
        o.pop("control", None)
    sw = arts["swatch"] | {"pit": arts["swatch"]["void"]}
    for group in (
        case,
        door,
        cover_screws,
        supply_screws,
        chassis,
        fixed,
        video,
        net,
        ports,
        printer,
        hdd_front,
        bay_front,
        psu,
    ):
        cbm.swatch(group, sw, m["print"])
    own = {n: uv["s_" + n] for n in arts["swatch"]}  # these fronts need no print of their own: one draw less each
    for group in (fd_front, cd_front):
        cbm.swatch(group, own | {"steel": own["nickel"]}, m["bits"])
    for group in (video, net, ports):
        merge(group, [(m["steelplate"], m["steel"])])
    sheet = m | {"galv": m["zinc"]}

    def plain(obs):
        return plated(obs, m)

    k = drv.base_extra(*q)
    drv.lamp_lead(k)
    base = [*chassis, *fixed, *printer, k.make("bits_base", m["bits"])]
    P, mv = op.Part, op.move  # noqa: N806

    def up(s, z, span=(0, 1)):
        return mv(s, (0, 0, z), span)

    hinge = front.HINGE
    parts = [
        P("base", "Chassis", base, ao=(1536, 768), note="Zinc-plated steel, painted outside. The printer port stays on its rear panel."),
        P("panel_cover", "Cover", case, [mv(3, (0, -460, 0), (0.12, 0.5)), up(3, 400, (0.45, 0.75)), mv(3, (0, 770, 0), (0.7, 1))], ao=(1024, 1024),
          note="Bezel and steel cover are one piece that slides forward off the frame."),
        P("panel_door", "Front door", door, [op.hinge(1, hinge, (1, 0, 0), 88), op.hinge(3, hinge, (1, 0, 0), -88, (0, 0.12))], "panel_cover", ao=(512, 512), note="Hides the drives and the power switch."),
        P("screws_cover", "Cover screws", cover_screws, [mv(2, (0, 60, 0))], note="They hold the cover at the rear of the frame."),
        P("card_video", "Graphics card", [*cards.graphics(m, uv, rects, br), *video], [mv(4, (6.2, 0, 0), (0.4, 0.52)), mv(4, (0, -18.6, 0), (0.52, 0.66)), up(4, 250, (0.6, 1))], ao=(512, 1024),
          note="Diamond Viper Pro for PCI, with a Weitek Power 9100 drawing chip."),
        P("card_ethernet", "Ethernet card", [*cards.ethernet(m, uv, rects, br), *net],
          [mv(4, (-6, 0, 0), (0, 0.1)), mv(4, (0, -12, 0), (0.1, 0.18)), mv(4, (-17, 0, 0), (0.18, 0.26)), mv(4, (0, -24, 0), (0.26, 0.36)), mv(4, (-5, 0, 0), (0.36, 0.4)), up(4, 210, (0.4, 0.85))],
          ao=(512, 1024), note="3Com EtherLink III for the ISA bus, with three kinds of network socket."),
        P("cable_scsi", "SCSI cable", drv.cable_scsi(*q), [mv(5, (0, 12, 13), (0.38, 0.48)), up(5, 135, (0.48, 0.68)), mv(5, (335, 0, 0), (0.66, 0.95)), up(5, -90, (0.88, 1))], note="Joins the hard disk and the CD-ROM drive to the system board."),
        P("cable_floppy", "Diskette cable", drv.cable_floppy(*q), [up(5, 13, (0.16, 0.24)), mv(5, (0, 12, 0), (0.18, 0.27)), up(5, 135, (0.27, 0.44)), mv(5, (320, -150, 0), (0.42, 0.7)), up(5, -90, (0.9, 1))], note="Flat cable from the diskette drive to the system board."),
        P("cable_parallel", "Printer port cable", drv.cable_parallel(*q), [up(5, 13, (0, 0.1)), mv(5, (0, -14, 0), (0.1, 0.2)), up(5, 135, (0.2, 0.55)), mv(5, (330, 20, 0), (0.55, 0.95)), up(5, -90, (0.9, 1))], note="Joins the printer port on the rear panel to the system board."),
        P("cable_power", "System board power plugs", drv.plugs_board(*q), [mv(5, (8, 0, 0), (0, 0.15)), up(5, 70, (0.1, 0.3))], "psu", note="Feed the system board from the power supply."),
        P("cable_drivepower", "Drive power plugs", drv.plugs_drives(*q), [mv(5, (0, 16, 0), (0.5, 0.65)), up(5, 48, (0.62, 0.8)), mv(5, (66, 90, 0), (0.78, 1))], "psu", note="Feed the drives from the power supply."),
        P("cable_lamps", "Lamp plug", drv.plug_lamps(*q), [mv(5, (0, -9, 0), (0, 0.2)), up(5, 126, (0.2, 0.6)), mv(5, (-46, -30, 0), (0.6, 0.9))], note="Joins the two status lamps in the front to the system board."),
        P("cable_fan", "Fan plug", drv.plug_fan(*q), [up(5, 46, (0.2, 0.7)), mv(5, (0, -22, 0), (0.6, 1))], "fan", note="Feeds the fan from the system board."),
        P("beam", "Beam", plain(drv.support(sheet, uv, rects)), [up(6, 210)], ao=(512, 1024), note="Holds the riser upright and stiffens the case."),
        P("riser", "Riser", cards.riser(m, uv, rects, br), [up(6, 190, (0.1, 1))], ao=(512, 512), note="Two PCI and three ISA sockets, so that cards can lie flat."),
        P("cage_large", "Large drive cage", [*plain(drv.cage_large(sheet, uv, rects)), *bay_front], [mv(7, (0, 46, 0), (0, 0.3)), up(7, 150, (0.28, 0.85)), mv(7, (0, -76, 0), (0.8, 1))], ao=(1024, 512),
          note="Two 5.25-inch bays, the lower one empty. The loudspeaker sits on its side."),
        P("cdrom", "CD-ROM drive", drv.cd_drive(*q, cd_front), [mv(8, (0, -200, 0))], "cage_large", ao=(512, 512), note="On SCSI, like the hard disk."),
        P("cage_small", "Small drive cage", plain(drv.cage_small(sheet)), [mv(7, (0, 46, 0), (0, 0.3)), up(7, 150, (0.28, 0.85)), mv(7, (0, -76, 0), (0.8, 1))], ao=(512, 512), note="Holds the diskette drive and the hard disk."),
        P("floppy", "Diskette drive", drv.floppy(*q, fd_front), [mv(8, (0, -245, 0))], "cage_small", note="3.5-inch, 1.44 MB."),
        P("hdd", "Hard disk", [*drv.hard_disk(*q), *hdd_front], [mv(8, (0, -130, 0), (0.15, 1))], "cage_small", note="3.5-inch SCSI disk behind a blank front."),
        P("screws_supply", "Power supply screws", supply_screws, [mv(9, (0, 45, 0), (0, 0.3))], note="They hold the power supply to the rear panel."),
        P("psu", "Power supply", drv.supply(*q, psu), [mv(9, (0, -32, 0), (0.25, 0.5)), up(9, 150, (0.45, 1))], ao=(1024, 512), note="200 W. Its fan also cools the drives."),
        P("fan", "Fan", drv.fan(*q), [mv(10, (0, 16, 0), (0.5, 0.6)), up(10, 165, (0.6, 0.88)), mv(10, (0, -42, 0), (0.87, 1))], ao=(512, 512), note="Blows in through the front over the processor."),
        P("guides", "Card guides", plain(drv.guides(sheet, uv, rects)), [up(10, 200, (0, 0.45)), mv(10, (0, 70, 0), (0.42, 0.62))], ao=(512, 512), note="Hold the front ends of full-length cards."),
        P("mainboard", "System board", [*cards.mainboard(m, uv, rects, br), *ports], [mv(11, (0, -36, 0), (0, 0.15)), up(11, 118, (0.15, 0.45)), mv(11, (0, -412, 0), (0.42, 0.9)), up(11, -103, (0.85, 1))], ao=(1152, 1536),
          note="PowerPC 601 at 66 MHz under the heat sink. The long brown socket takes a cache card."),
    ]  # fmt: skip
    for i in range(len(lay.DIMM_X)):
        note = "168-pin module of an older type." if i == 0 else "168-pin module."
        parts.append(
            P(
                f"ram_{i + 1}",
                f"Memory module {i + 1}",
                cards.memory(m, uv, rects, i),
                [up(12, 48 + 6 * i, (0.05 * i, 0.7 + 0.06 * i))],
                "mainboard",
                note=note,
            )
        )
    kept = {o for p in parts for o in p.objs}
    for o in list(bpy.data.objects):  # stand-ins of the closed machine would take the names of the parts
        if o not in kept:
            bpy.data.objects.remove(o)
    return {"parts": parts, "steps": STEPS, "replaces": ["system"], "cables": leads(), "at": unit}


def leads():
    """Loose leads between a fixed end and a plug: they stretch as the parts move."""
    red, black, orange, white, blue, yellow = "#b8201c", "#18181a", "#d86a26", "#dcdad2", "#2b4a9c", "#c8b428"
    x, y, _, ln, _ = lay.P_POWER
    out = []
    for s, wires in ((1, [orange, red, orange, blue, black, black]), (-1, [black, black, white, red, red, red])):
        out.append({"wires": wires, "r": 0.95, "a": op.end("psu", (66 + s * 3, lay.PSU[2] - 3, 40), (0, -1, 0), (0.6, 0, 0.9)),
                    "b": op.end("cable_power", (x - 0.6, y + s * ln / 4, lay.ZB + 20), (0, 0, 1), (0, -3.7, 0))})  # fmt: skip
    for n, z in (("hpower", 44), ("cpower", 36)):
        px, py, pz = lay.PLUGS[n]
        out.append({"wires": [orange, black, black, red], "r": 0.95, "a": op.end("psu", (68, lay.PSU[2] - 3, z), (0, -1, 0), (0.7, 0, 0.8)),
                    "b": op.end("cable_drivepower", (px, py + 16, pz), (0, 1, 0), (-5, 0, 0))})  # fmt: skip
    px, py, pz = lay.PLUGS["fpower"]
    out.append({"wires": [orange, black, black, red], "r": 0.8, "a": op.end("psu", (64, lay.PSU[2] - 3, 34), (0, -1, 0), (0.7, 0, 0.8)),
                "b": op.end("cable_drivepower", (px, py + 8, pz), (0, 1, 0), (-2.5, 0, 0))})  # fmt: skip
    fx, fy, fz = lay.FAN
    px, py = lay.P_FAN
    out.append({"wires": [red, black], "r": 0.7, "a": op.end("fan", (fx + 40, fy + 12.5, fz + 40), (0.4, 1, 0), (0, 0, 1.6)),
                "b": op.end("cable_fan", (px, py, lay.ZB + 13.6), (0, 0, 1), (0, 1.6, 0))})  # fmt: skip
    px, py = lay.P_LED
    out.append({"wires": [yellow] * 4, "r": 0.75, "a": op.end("base", (-210.3, 82, 11), (0.1, 1, 0), (1.5, 0, 0)),
                "b": op.end("cable_lamps", (px, py - 13.9, lay.ZB + 6.2), (0, -1, 0), (1.5, 0, 0))})  # fmt: skip
    return out
