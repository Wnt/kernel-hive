"""The Color LaserJet Pro MFP M477fdw as separate parts, for openable.py.

Order of the work: HP's repair manual for the M377, M452 and M477, "Removal and replacement", duplex model: paper tray,
doors, right and left cover, scanner assembly, fax board, top cover with the touch panel, fuser to the rear. Covers, doors,
paper tray, scanner, lid, sockets and leads are the closed model's own objects. Sources and estimates: sources.md, "Inside".
"""

import commodore as cbm
import openable as op
import pipeline as pl
from machines.m477 import open_boards as boards
from machines.m477 import open_drive as right
from machines.m477 import open_frame as fr
from machines.m477 import open_units as units
from machines.m477 import open_fuser as hot
from machines.m477 import open_tray1 as tray1
from machines import place

try:
    import bpy
except ImportError:
    bpy = None

STEPS = ["Unplug the cables and lift the lid", "Pull out the paper tray and open the front door", "Slide out the cartridge drawer and lift out the four toner cartridges", "Open the rear door and take off both side covers",
         "Lift off the scanner with its document feeder", "Lift off the fax board and the top cover with the touch panel", "Draw the fuser and the transfer belt out at the rear", "Lift out the laser scanner",
         "Take off the formatter and the engine controller", "Take out the fans, the motors and the power supplies"]  # fmt: skip


def open_art(a):
    from machines.m477 import inart as m477_inart, model as m477

    return {**m477.art(a), **m477_inart.artwork(a)}


def materials(a):
    return {
        "inside": pl.material("inside", "#ffffff", 0.5, tex=f"{a}/m477_inside.png"),
        "steel": pl.material("sheetsteel", "#b3b8bc", 0.42, 0.55),
        "black": pl.material("blackplastic", "#1d1e20", 0.5),
        "belt": pl.material("beltfilm", "#2e2f32", 0.6),
        "shade": fr.shade_material(),
    }


def open_kit(a, arts):
    from machines.m477 import model as m477

    at = m477.AT
    kit = m477.build(a, arts)
    kit["groups"]["screen"] = [kit["glass"]]  # a flat panel: `closed` keeps only the picture of a tube by itself
    for n in m477.TOUCH:  # the buttons stay with the moulding they sit in
        kit["groups"]["scanner" if n.startswith("key_") else "system"] += kit["groups"].pop(n)
    shut = op.closed(kit, "system", "scanner", "cables", "screen")
    m = materials(a)
    m["white"] = next(q for q in shut["scanner"] if q.name.split(".")[0] == "scanner").data.materials[0]
    o = fr.sort(shut, at)
    for n in ("panel_scanner_lid", "panel_front_door", "panel_paper_tray", "panel_rear_door", "screen"):
        o[n] = shut[n]
    o["panel_front_door"], o["front_door_inner"] = tray1.split(o["panel_front_door"])
    for n, sign in (("cable_net", -1), ("cable_mains", 1)):
        o[n] = [c for c in shut["cables"] if fr.box_of(c, at)[0][0] * sign > 0]
    new = {
        "frame": fr.frame(m, arts), "panel_rear_door": fr.door_unit(m, arts), "front_door_inner": fr.arms(m, arts), "top_cover": fr.bay(m, arts),
        "scanner": fr.recess(m), "drawer": units.drawer(m, arts), "belt": units.belt(m, arts), "fuser": hot.fuser(m, arts), "laser": units.laser(m, arts),
        "formatter": boards.formatter(m, arts), "engine": boards.engine(m, arts), "fax": boards.fax(m, arts), "supply": boards.supply(m, arts), "drive": right.drive(m, arts), "fuser_supply": right.fuser_supply(m, arts),
        "fan_toner": right.fan(m, arts, -160.0, 198.0), "fan_supply": right.fan(m, arts, -163.0, 64.0), **{"toner_" + q: units.cartridge(m, arts, q) for q in "kcmy"},
    }  # fmt: skip
    tones = {n: bpy.data.materials[n] for n in ("black", "blue", "grey", "plate", "print")}  # of the closed model
    folded = tray1.parts(m | tones)
    for obs in folded.values():
        cbm.swatch(obs, arts["swatch"], tones["print"])
    for n, obs in [*folded.items(), *fr.shades(m).items()]:
        new[n] = new.get(n, []) + obs
    for n, obs in new.items():
        o[n] = o.get(n, []) + place(obs, at)
    return {
        "parts": parts(o, at),
        "steps": STEPS,
        "replaces": ["system", "scanner", "cables", "screen", *m477.TOUCH],
        "at": (0, 0, 0),
        "cables": [],
    }


def parts(o, at):
    """The layout is free. It fits the table in a museum niche: back wall 540 mm behind the middle, front edge 540 mm before it."""
    mv, hinge, P = op.move, op.hinge, op.Part
    X, Z = (1, 0, 0), (0, 0, 1)

    def p(x, y, z):
        return (x + at[0], y + at[1], z + at[2])

    # leads: straight out, laid flat, then round the right side to the front of the desk
    Y = (0, 1, 0)
    net = [
        mv(1, (0, 60, 0), (0, 0.2)),
        hinge(1, p(-181.5, 300, 112), Y, 90, (0.2, 0.4)),
        mv(1, (0, 0, -99), (0.2, 0.4)),
    ]
    net += [mv(1, (540, 0, 0), (0.35, 0.7)), mv(1, (0, -729, 0), (0.7, 1))]
    mains = [
        mv(1, (0, 60, 0), (0, 0.2)),
        hinge(1, p(166, 300, 40), Y, 90, (0.2, 0.4)),
        mv(1, (0, 0, -22.5), (0.2, 0.4)),
    ]
    mains += [mv(1, (364, 0, 0), (0.35, 0.7)), mv(1, (0, -741, 0), (0.7, 1))]
    tray = [mv(2, (0, -330, 0), (0, 0.45)), mv(2, (-455, 0, 0), (0.4, 0.7)), mv(2, (0, 100, 0), (0.68, 1))]

    def door():  # the inner panel goes with it, but stays up when only tray 1 is opened
        return [hinge(2, p(0, -238, 67.8), X, 90, (0.6, 1))]  # so low that it clears the paper tray's front

    drawer = [mv(3, (0, -215, -7), (0, 0.25)), mv(3, (0, -225, 7), (0.25, 0.5))]

    def toner(i):
        return [mv(3, (0, 0, 84), (0.5 + 0.06 * i, 0.82 + 0.06 * i))]

    left = [mv(4, (0, 16, 0), (0.35, 0.45)), mv(4, (-38, 0, 0), (0.44, 0.54))]  # then back past the paper tray
    left += [mv(4, (0, 295, 0), (0.54, 0.9)), mv(4, (-602, 0, 0), (0.62, 1))]
    right = [mv(4, (0, 16, 0), (0.35, 0.45)), mv(4, (120, 0, 0), (0.45, 0.65)), mv(4, (550, 295, 0), (0.6, 1))]
    scanner = [
        mv(5, (0, 0, 32), (0, 0.15)),
        mv(5, (0, 24, 0), (0.15, 0.3)),
        mv(5, (0, 0, 298), (0.3, 0.65)),
        mv(5, (-430, 280, -50), (0.55, 1)),
    ]
    top = [mv(6, (0, 0, 330), (0.3, 0.75)), mv(6, (435, 300, -30), (0.65, 1))]
    fax = [mv(6, (0, 0, 60), (0, 0.2)), mv(6, (-250, -20, 60), (0.15, 0.4))]
    fuser = [
        mv(7, (0, 130, 0), (0, 0.25)),
        mv(7, (0, 20, 270), (0.25, 0.65)),
        mv(7, (0, -90, 0), (0.6, 0.8)),
        mv(7, (0, 150, 55), (0.6, 1)),
    ]
    belt = [mv(7, (0, 0, 20), (0.4, 0.48)), mv(7, (0, 300, 0), (0.48, 0.75)), mv(7, (0, 50, 220), (0.75, 1))]
    laser = [mv(8, (0, 0, 130)), mv(8, (0, -70, 10), (0.5, 1))]
    formatter = [
        mv(9, (-110, 0, 0), (0, 0.3)),
        mv(9, (-150, -140, 50), (0.3, 1)),
        hinge(9, p(-180, 148, 237), Z, 90, (0.35, 0.9)),
    ]
    engine = [
        mv(9, (-190, 0, 0), (0.15, 0.45)),
        mv(9, (-120, -155, 30), (0.45, 1)),
        hinge(9, p(-175, 44, 106), Z, 90, (0.45, 0.95)),
    ]
    fan1 = [
        mv(10, (0, 3, 12), (0, 0.01)),
        mv(10, (120, 0, 0), (0, 0.15)),
        mv(10, (458, -63, -146), (0.15, 0.5)),
        hinge(10, p(163, -160, 198), Z, -90, (0.2, 0.5)),
    ]
    fan2 = [
        mv(10, (0, 40, 0), (0, 0.02)),
        mv(10, (90, 0, 0), (0.035, 0.15)),
        mv(10, (388, -60, 0), (0.15, 0.5)),
        mv(10, (0, -40, 0), (0.5, 0.55)),
        hinge(10, p(163, -163, 64), Z, -90, (0.2, 0.5)),
    ]
    drive = [
        mv(10, (130, 0, 0), (0.25, 0.5)),
        mv(10, (150, -40, 50), (0.5, 1)),
        hinge(10, p(165, 10, 180), Z, -90, (0.5, 1)),
    ]
    supply = [
        mv(10, (170, 0, 0), (0.15, 0.4)),
        mv(10, (120, -110, 0), (0.4, 1)),
        hinge(10, p(180, 60, 60), Z, 90, (0.45, 0.95)),
    ]
    heat = [mv(10, (150, 0, 0), (0.1, 0.35)), mv(10, (0, -90, 0), (0.35, 0.5)), mv(10, (340, 0, 0), (0.45, 0.8))]
    names = (("k", "Black"), ("c", "Cyan"), ("m", "Magenta"), ("y", "Yellow"))
    notes = ("Each cartridge holds the toner and its own light-sensitive drum.", "Cyan, magenta and yellow dots together make all the other colours.", "The drum turns against the belt and leaves its picture there.", "From the front the row runs black, cyan, magenta, yellow.")  # fmt: skip
    cassette = "Holds 250 sheets, and slides out to the front."
    return [
        P("chassis", "Steel frame", o["frame"], ao=(2048, 1024), note="Two steel side plates hold every other part in its place."),
        P("cable_net", "Network cable", o["cable_net"], net, note="Links the printer to the office network."),
        P("cable_mains", "Power cable", o["cable_mains"], mains, note="Pulls out of the socket at the rear."),
        P("panel_scanner_lid", "Lid with document feeder", o["panel_scanner_lid"], [hinge(1, p(0, 214, 354), X, -58, (0.3, 1)), hinge(5, p(0, 214, 354), X, 58, (0, 0.3))], "scanner", ao=(1024, 1024), note="Draws in up to 50 sheets and reads both sides in one pass."),
        P("scanner", "Flatbed scanner", o["scanner"], scanner, ao=(1024, 1024), note="A row of light sensors under the glass reads the page line by line."),
        P("panel_paper_tray", "Paper tray", o["panel_paper_tray"], tray, ao=(1024, 512), note=cassette),
        P("panel_front_door", "Front door", o["panel_front_door"], door(), ao=(1024, 512), note="Pull it down alone and it becomes tray 1."),
        P("front_door_inner", "Inner door panel", o["front_door_inner"], door(), ao=(1024, 512), note="Comes down with the door when the toner catch on the left side is pressed."),
        P("tray1", "Tray 1", o["tray1"], parent="panel_front_door", ao=(512, 512), note="Takes 50 sheets, and also envelopes and thick paper."),
        P("tray1_guide_left", "Left paper guide", o["tray1_guide_left"], parent="tray1", note="Slides against the edge of the paper to keep it straight."),
        P("tray1_guide_right", "Right paper guide", o["tray1_guide_right"], parent="tray1", note="Slides against the edge of the paper to keep it straight."),
        P("tray1_leaf", "Tray 1 extension", o["tray1_leaf"], parent="tray1", ao=(256, 256), note="Folds out to hold up long paper."),
        P("drawer", "Cartridge drawer", o["drawer"], drawer, ao=(1024, 512), note="Carries the four cartridges out to the front in one pull."),
        *(P("toner_" + q, n + " toner cartridge", o["toner_" + q], toner(i), "drawer", ao=(512, 512), note=notes[i]) for i, (q, n) in enumerate(names)),
        P("panel_rear_door", "Rear door", o["panel_rear_door"], [hinge(4, p(0, 234, 20), X, -90, (0, 0.35))], ao=(1024, 1024), note="Its guides turn the sheet round for printing on the other side.", rests=("chassis",)),
        P("cover_left", "Left cover", o["cover_left"], left, ao=(1024, 1024), note="Plastic side cover. It comes off once the paper tray and the doors are open."),
        P("cover_right", "Right cover", o["cover_right"], right, ao=(1024, 1024), note="The slots at the front let the fans breathe."),
        P("top_cover", "Top cover with touch panel", o["top_cover"], top, ao=(1024, 1024), mates=("scanner",), note="Printed pages land on the dark tray in its middle."),
        P("screen", "Touch screen", o["screen"], parent="top_cover", note="4.3 inches across. Every setting of the printer is made here."),
        P("fax", "Fax board", o["fax"], fax, ao=(512, 512), note="Has two telephone sockets: one for the line and one for a telephone."),
        P("fuser", "Fuser", o["fuser"], fuser, ao=(1024, 512), note="Hot rollers melt the toner into the paper."),
        P("belt", "Transfer belt", o["belt"], belt, ao=(1024, 1024), note="Gathers the four colours in one turn, then hands them to the paper."),
        P("laser", "Laser scanner", o["laser"], laser, ao=(1024, 1024), note="Laser beams draw the page as lines on the four drums."),
        P("formatter", "Formatter board", o["formatter"], formatter, ao=(1024, 1024), note="The printer's computer: it turns a document into dots."),
        P("engine", "Engine controller", o["engine"], engine, ao=(1024, 512), note="Runs motors, lasers and heat, and makes high voltage for the toner."),
        P("fan_toner", "Cartridge fan", o["fan_toner"], fan1, ao=(512, 512), note="Draws in cool air for the cartridges and the fuser."),
        P("fan_supply", "Power supply fan", o["fan_supply"], fan2, ao=(512, 512), note="Blows cool air over the power supply. It is 80 mm across."),
        P("drive", "Motors and driver board", o["drive"], drive, ao=(1024, 1024), note="Three motors turn the drums, the toner rollers and the fuser."),
        P("supply", "Power supply", o["supply"], supply, ao=(1024, 512), note="Turns mains power into the low voltage of the boards and motors."),
        P("fuser_supply", "Fuser power supply", o["fuser_supply"], heat, ao=(512, 512), note="Feeds the heater of the fuser."),
    ]  # fmt: skip
