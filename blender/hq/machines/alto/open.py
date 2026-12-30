"""The Alto II control cabinet that comes apart: the disk drive seen from above, and all parts with their motions.
Cabinet frame. How it comes apart, and what is not proven, is in sources.md, "Inside"."""

import openable as op
import pipeline as pl
from inside import cable
from machines.alto import art as alto_art, cabinet as alto_cabinet, drive as alto_drive, inside_art as alto_inside_art
from machines.alto import inside as al
from machines.alto import layout as lay
from machines.alto import supplies as ap
from machines.ks10_racks.cards import bar, facing, kit_part, rod
from parts import mark

STEPS = [
    "Take off the rear cover",
    "Unplug the disk drive at the rear",
    "Slide the disk drive out and lift it off its slides",
    "Put the loose cables aside and slide the processor chassis out",
    "Take off the front cover and the air filter",
    "Unplug the flat cables from the cards",
    "Pull out cards",
    "Take off the terminal covers and bend the power leads up",
    "Lift out the power supplies",
]
# slot: (out to the right, towards the front, new height of the card)
PULLED = {
    1: (376, 105, 412),
    11: (510, 105, 298),
    14: (644, 105, 184),
    9: (376, -105, 412),
    12: (510, -105, 298),
    21: (644, -105, 184),
}
NOTES = {
    1: ("Storage card, slot 1", "Forty memory chips of 16 kilobits. Four such cards make the extended memory."),
    9: ("Memory address card, slot 9", "Its two 50-way connectors take flat cables."),
    11: ("Control card, slot 11", "Holds the microcode that runs the processor and every input and output task."),
    12: ("Arithmetic card, slot 12", "ALTO II ARITHMETIC LOGIC UNIT. The four large chips stand near the backplane."),
    14: ("Ethernet card, slot 14", "The Alto was the first computer with Ethernet."),
    21: ("Disk control card, slot 21", "A 40-way flat cable joins it to the disk drive."),
}


def open_art(a):
    return {**alto_art.artwork(a), **alto_inside_art.artwork(a)}


# --- disk drive, seen from above ------------------------------------------------


def drive_frame(k):
    x, (y0, y1), (z0, z1) = lay.DRIVE_X, lay.DRIVE_Y, lay.DRIVE_Z
    bar(k, -x, x, y0, y1, z0, z0 + 2, "zincd")
    for s in (-1, 1):
        bar(k, *sorted((s * (x - 9), s * (x - 4))), y0 + 6, y1 - 4, z0 + 2, 484, "well")
        bar(k, *sorted((s * (x - 24), s * x)), y0, y1, z1 - 2, z1, "zincs")
        bar(k, *sorted((s * (x - 2), s * x)), y0, y1, z1 - 24, z1 - 2, "zincs")
        for y in (54, 300, y1 - 24):
            bar(k, *sorted((s * (x - 2.4), s * x)), y, y + 24, z0 + 2, z1 - 24, "zincs")
        for y in (110, 190):  # rollers that carry the cartridge
            rod(k, 7, "x", *sorted((s * (x - 4), s * (x - 1))), y, 470, "zincs", 12)
    for a, b in ((66, 110), (286, 312), (y1 - 16, y1)):
        bar(k, -x + 24, x - 24, a, b, z1 - 2, z1, "zincs")
        bar(k, -x + 24, x - 24, a, a + 2, z1 - 14, z1 - 2, "zincs")
    for i in (-96, -46, 8, 40, 96):
        rod(k, 4, "z", z1, z1 + 0.15, i, 299, "black", 10)
    bar(k, -50, 34, y1 - 34, y1 - 18, z1 - 9, z1 - 5, "zincs")  # handle of the board across the rear


def drive_rear(k):
    """Finned heat sink across the whole rear, the connectors P5, P1 and P2 in gaps between its fins."""
    x, (_, y1), (z0, z1) = lay.DRIVE_X, lay.DRIVE_Y, lay.DRIVE_Z
    bar(k, -x + 8, x - 8, y1 - 15, y1 - 12, z0 + 2, z1 - 14, "well")
    n = 46
    for i in range(n):
        at = -x + 12 + (2 * x - 24) * i / (n - 1)
        top = min([z1 - 14] + [z - h / 2 - 8 for px, z, w, h in (lay.P1, lay.P2, lay.P5) if abs(at - px) < w / 2 + 7])
        bar(k, at - 1.1, at + 1.1, y1 - 12, y1 + 6, z0 + 6, top, "well")
    for (px, z, w, h), c in ((lay.P1, "black"), (lay.P2, "grey"), (lay.P5, "grey")):
        bar(k, px - w / 2 - 3, px + w / 2 + 3, y1 - 12, y1 - 8, z - h / 2 - 6, z + h / 2 + 6, "greydark")
        bar(k, px - w / 2, px + w / 2, y1 - 8, y1 + 9, z - h / 2, z + h / 2, c)
        for s in (-1, 1):  # screws that hold the board behind
            rod(k, 2.6, "y", y1 - 8, y1 - 5, px, z + s * (h / 2 + 3), "tin", 8)
    px, z, w, h = lay.P5
    for i in range(11):
        for j in range(3):
            bar(
                k,
                px - 6 + 5 * j,
                px - 4 + 5 * j,
                y1 + 9,
                y1 + 9.3,
                z - 23.5 + 4.4 * i,
                z - 21.5 + 4.4 * i,
                "black",
                False,
            )


def drive_under(k):
    """Underside: slotted intake along the front, the white filter behind it, the bottom cover with its raised panel."""
    z0 = lay.DRIVE_Z[0]
    for i in range(48):
        at = -168 + 336 * i / 47
        bar(k, at - 1.8, at + 1.8, 62, 78, z0 - 0.3, z0, "black")
    for s in (-1, 1):
        rod(k, 4.5, "z", z0 - 1.5, z0, s * 184, 70, "tin", 10)
    bar(k, -172, 172, 96, 142, z0 - 1.2, z0, "ceramic")
    bar(k, -166, 166, 146, 430, z0 - 1.0, z0, "zincs")
    bar(k, -146, 146, 164, 412, z0 - 2.6, z0 - 1.0, "zincs")
    for x in (-150, -84, 0, 84, 150):
        rod(k, 3.4, "z", z0 - 3.0, z0 - 1.0, x, 154, "tin", 8)


def drive_well(k):
    """Black plastic well of the cartridge: round, with a ridge down the middle and fins."""
    k.at(0, 176, 0).tube([(182, 430), (182, 498), (178, 503), (128, 503), (122, 497)], "well", "z", 40)
    bar(k, -186, 186, 22, 176, 430, 500, "well")
    k.at(0, 170, 0).tube([(118, 497.2), (118, 498)], "black", "z", 32)
    k.at(0, 170, 0).tube([(44, 498), (44, 500), (30, 501)], "zincd", "z", 24)
    bar(k, -17, 17, 60, 330, 497, 520, "well")
    for y in (150, 206):
        for s in (-1, 1):
            bar(k, *sorted((s * 17, s * 62)), y, y + 3, 497, 517, "well")
    for s in (-1, 1):
        bar(k, *sorted((s * 120, s * 186)), 230, 320, 430, 508, "well")
        rod(k, 4, "z", 508, 516, s * 160, 300, "zincd", 10)


def drive_cards(k):
    """Green board across the rear and the cards in both corners."""
    _, y1 = lay.DRIVE_Y
    bar(k, -204, 204, y1 - 20, y1 - 18, 412, 528, "card")
    facing(k, "f", -204, 204, 412, 528, y1 - 20.1, "drv_mother")
    for x, y0, name in ((146, 408, "drv_a"), (166, 376, "drv_b"), (186, 344, "drv_c")):
        bar(k, x, x + 1.6, y0, y1 - 21, 426, 520, "cardedge")
        facing(k, "l", y0, y1 - 21, 426, 520, x - 0.1, name)
        for i in range(6):  # some real relief along the upper edge
            bar(
                k, x - 6, x, y0 + 14 + i * 22, y0 + 20 + i * 22, 496, 513, ("chip", "blue", "chip")[(x // 20) % 3], True
            )
    for x, y0, name in ((-148, 420, "drv_b"), (-168, 384, "drv_c"), (-188, 350, "drv_a")):
        bar(k, x - 1.6, x, y0, y1 - 21, 426, 520, "cardedge")
        facing(k, "r", y0, y1 - 21, 426, 520, x + 0.1, name)
    bar(k, -200, -198, 340, y1 - 21, 420, 526, "ceramic")
    for s in (-1, 1):  # clamps over the cards
        for a, b, c, d in ((136, 204, 452, 464), (136, 204, 522, 534), (136, 148, 464, 522), (192, 204, 464, 522)):
            bar(k, *sorted((s * a, s * b)), c, d, 526, 529, "zincs")


def positioner(k):
    """Head positioner: casting, motor, turquoise disc under a brass plate on three posts, arms and leads."""
    bar(k, -96, 104, 344, 540, 407, 436, "well")
    bar(k, -40, 92, 372, 500, 436, 452, "zincd")
    k.at(24, 446, 0).tube([(46, 452), (46, 484), (40, 488)], "zincs", "z", 24)
    k.at(24, 446, 0).tube([(56, 491), (57, 494), (56, 498), (30, 498.2), (30, 499.4)], "disc", "z", 36)
    k.at(24, 446, 0).tube([(13, 499), (13, 516)], "brass", "z", 14)
    posts = ((-36, 486), (86, 486), (24, 384))
    for x, y in posts:
        rod(k, 4, "z", 452, 510, x, y, "zincs", 8)
        rod(k, 6.4, "z", 514, 517, x, y, "tin", 8)
    k.at()
    tri = [(-48, 496), (-46, 474), (16, 374), (32, 374), (96, 474), (98, 496)]
    lo, hi = k._add([(x, y, 510) for x, y in tri]), k._add([(x, y, 514) for x, y in tri])
    n = len(tri)
    k.poly([hi + i for i in range(n)], "brass")
    k.poly([lo + i for i in reversed(range(n))], "brass")
    for i in range(n):
        k.poly([lo + i, lo + (i + 1) % n, hi + (i + 1) % n, hi + i], "brass")
    bar(k, 10, 38, 438, 454, 514, 526, "black")
    for x in (70, 98):  # rails of the head carriage
        rod(k, 5, "y", 330, 520, x, 470, "zincs", 10)
    bar(k, 60, 108, 470, 512, 452, 488, "brass")
    for i in range(3):  # arms of the heads
        bar(k, -30 + 16 * i, -22 + 16 * i, 318, 384, 474 - 8 * i, 482 - 8 * i, "nylon")
    bar(k, -92, -62, 420, 476, 440, 496, "brass")
    bar(k, -88, -66, 400, 418, 450, 470, "nylon")
    cable(
        k.at(),
        [(-78, 474, 494), (-70, 484, 512), (-48, 470, 512), (-52, 440, 484), (-66, 424, 478)],
        3.2,
        "nylon",
        6,
        5,
    )
    cable(
        k.at(),
        [(-20, 420, 486), (-40, 404, 500), (-54, 380, 506), (-44, 340, 508), (-24, 318, 512)],
        1.4,
        "loomw",
        5,
        5,
    )
    cable(k.at(), [(60, 500, 498), (84, 512, 510), (118, 500, 508), (130, 470, 500)], 1.6, "loomw", 5, 5)
    for x, y in ((-70, 356), (-10, 356), (92, 356), (-84, 520), (92, 528)):
        rod(k, 4.4, "z", 436, 440, x, y, "tin", 8)


# --- everything ------------------------------------------------------------------


def open_kit(a, arts):
    m = alto_cabinet.materials(a)
    m["chromate"] = pl.material("chromate", "#ffffff", 0.58, 0.35, tex=f"{a}/alto_chromate.png")
    m["chromedge"] = pl.material("chromedge", "#ffffff", 0.36, 0.75, tex=f"{a}/alto_chromedge.png")
    m["chromdark"] = pl.material("chromdark", "#ffffff", 0.92, tex=f"{a}/alto_chromdark.png")
    m["boards"] = pl.material(
        "boards", "#ffffff", 0.95, tex=f"{a}/alto_inside.png"
    )  # cards stay dark green in low light
    m["inside"] = pl.material("inside", "#ffffff", 0.55, tex=f"{a}/alto_inside.png")
    uv, rects = arts["in_uv"], arts["in"]

    def kit(name, *draw, mat="inside"):
        return [kit_part(name, uv, rects, m[mat], *draw)]

    front = [o for o in alto_drive.drive(m, arts) if o.name.split(".")[0] not in ("slide", "drivebody")]
    base = [
        *alto_cabinet.shell(m),
        *alto_cabinet.skids(m, arts),
        *alto_cabinet.front_rack(m, arts),
        *alto_cabinet.rear_rack(m, arts, True),
    ]
    chassis = [*al.shell(m, arts), *alto_cabinet.chassis(m, arts), *al.screws(m, arts)]
    left, right = ap.covers(m)
    al.gilt(m, [*base, *chassis, *left, *right])
    rest = [al.card(n) for n in lay.CARDS if n not in PULLED]
    cover = alto_cabinet.rear_cover(m, arts)
    for ob in [o for o in cover if o.name.split(".")[0] == "backsheet"]:  # painted inside too, and its slots show there
        ob.data.materials.clear()
        ob.data.materials.append(m["case"])
    cover += [
        mark(m, arts, "mesh", 15.0, (63.3 * i, alto_cabinet.D + 3.55, z)) for i in range(-3, 4) for z in (512, 183, 158)
    ]
    P, move = op.Part, op.move
    aside = [move(2, (0, 40, 0)), move(4, (0, 45, 0), (0, 0.08)), move(4, (-600, 0, 0), (0.08, 0.2))]
    loose = [
        move(4, (-16, 0, 0), (0.12, 0.15)),
        move(4, (0, 0, 172), (0.15, 0.22)),
        move(4, (0, 260, 0), (0.22, 0.27)),
        move(4, (-584, 0, 0), (0.27, 0.36)),
        move(4, (0, 0, -172), (0.36, 0.42)),
    ]
    out = lay.OUT
    parts = [
        P("base", "Cabinet", base, ao=(2048, 2048), note="Steel cabinet on ball casters. The disk drive and the processor run in it on slides."),
        P("rails", "Slides in the cabinet", kit("rails", al.fixed_slides), parent="base", note="The disk drive and the processor chassis run on them."),
        P("panel_rear", "Rear cover", cover, [move(1, (0, 15, 0), (0, 0.2)), move(1, (640, 0, 0), (0.2, 1))], ao=(512, 512), note="Four screws hold it. Rows of slots let the air through."),
        P("cable_disk", "Disk cable", kit("cable_disk", ap.tail), loose,
          note="It must be off before the processor chassis can be pulled out all the way: a label on the chassis says so."),
        P("cable_disk_end", "Disk cable, end at the drive", kit("cable_disk_end", ap.disk_cable), [op.hinge(2, ap.JOINT, (1, 0, 0), -95.5)], "cable_disk",
          note="The plate holds a rectangular connector and the clamp of the flat cable."),
        P("cable_power", "Power cord of the disk drive", kit("cable_power", ap.disk_cord), aside, note="Feeds the disk drive. It is unplugged before the drive slides out."),
        P("drive", "Disk drive, front", front, [move(3, (0, -lay.DRIVE_OUT, 0), (0, 0.45)), move(3, (0, 0, 30), (0.45, 0.55)), move(3, (-690, 0, 0), (0.66, 1))], ao=(1024, 1024),
          note="Diablo model 31. One removable cartridge holds 2.5 megabytes."),
        P("drive_inside", "Disk drive, seen from above", kit("drive", drive_frame, drive_rear, drive_under, drive_well, drive_cards, positioner), parent="drive",
          note="The cartridge goes into the black well. The turquoise disc belongs to the mechanism that moves the heads."),
        P("slides_drive", "Middle slides of the drive", kit("slides_drive", al.mid_drive), [move(3, (0, -lay.DRIVE_OUT / 2, 0), (0, 0.45)), move(3, (0, lay.DRIVE_OUT / 2, 0), (0.48, 0.64))], note="Slides in three members let the drive come all the way out."),
        P("chassis", "Processor chassis", chassis, [move(4, (0, -out, 0), (0.35, 1))], ao=(1536, 1536), mates=("cards", "supply1", "supply2", "supply3", "supply4", "backplane"),
          note="Sheet steel with a yellow chromate finish. The cards lie flat, one above the other, and fans at the front blow air between them."),
        P("chassis_fittings", "Slot numbers, labels, breaker and slides", kit("fittings", al.fittings, al.harness, al.sockets, al.chassis_slides, ap.floor_flats), parent="chassis", note="The numbers show where each card belongs. The breaker is in the left front corner."),
        P("slides_chassis", "Middle slides of the chassis", kit("slides_chassis", al.mid_chassis), [move(4, (0, -out / 2, 0), (0.35, 1))], note="Slides in three members let the chassis come all the way out."),
        P("backplane", "Backplane", kit("backplane", al.back_board, al.pins, al.wraps, al.back_fittings, al.back_loom, ap.loom_low), parent="chassis",
          note="21 rows of connectors joined by hand-wrapped blue wire. The five red lamps show that the supply voltages are there."),
        P("fans", "Four fans", kit("fans", al.fans), parent="chassis", note="Four Rotron fans, each moving 75 cubic feet of air a minute."),
        P("panel_front", "Front cover", alto_cabinet.front_panel(m, arts), [move(5, (0, -360, 0), (0, 0.8))], "chassis", ao=(1024, 1024), note="Screwed to the chassis: it comes out with it."),
        P("filter", "Air filter", kit("filter", al.filter_frame), [move(5, (0, -190, 0), (0.3, 1))], "chassis", note="Expanded metal in front of the four fans."),
        P("cable_flat", "Flat cables", kit("cable_flat", ap.flats), [move(6, (20, 0, 0), (0, 0.3)), move(6, (0, 0, 440), (0.3, 1))], "chassis",
          note="They carry the memory address, the display, Ethernet and the disk. The red wire marks the first one."),
        P("cards", "Cards in the chassis", kit("cards", *rest, mat="boards"), parent="chassis", note="13 cards. Slots 5, 6 and 15 to 20 are empty."),
    ]  # fmt: skip
    for n, (dx, dy, z) in PULLED.items():
        name, note = NOTES[n]
        way = [
            move(7, (dx, 0, 0), (0, 0.5)),
            move(7, (0, -dy, 0), (0.5, 0.72)),
            move(7, (0, 0, z - lay.slot(n)), (0.72, 1)),
        ]
        parts.append(P(f"card{n}", name, kit(f"card{n}", al.card(n), mat="boards"), way, "chassis", note=note))
    parts += [
        P("cover_left", "Terminal cover of the 5 V supply", left, [move(8, (0, 0, 170), (0, 0.4)), move(8, (-150, 0, 0), (0.4, 1))], "chassis", note="Covers the terminals of the 5 volt supply."),
        P("cover_right", "Terminal cover of the other supplies", right, [move(8, (0, 0, 140), (0, 0.4)), move(8, (420, 0, 0), (0.4, 1))], "chassis", note="Covers the terminals of the 12 and 15 volt supplies."),
        P("cable_leads", "Leads of the 5 V supply", kit("leads", ap.loom_high), [op.hinge(8, ap.BEND, (1, 0, 0), 90, (0.35, 1))], "chassis", rests=("backplane",),
          note="Orange and red leads take 5 volts to the bus bars of the backplane."),
    ]  # fmt: skip
    ups = {
        "supply1": (
            lay.PS1,
            400,
            "15 V supply, PS1",
            "One of two alike for +15 and -15 volts, 12 amperes. Made by Raytheon.",
        ),
        "supply2": (
            lay.PS2,
            440,
            "15 V supply, PS2",
            "One of two alike for +15 and -15 volts, 12 amperes. Made by Raytheon.",
        ),
        "supply3": (lay.PS3, 480, "12 V supply, PS3", "12 volts, 15 amperes. Made by Raytheon."),
    }
    for i, (key, (box, up, name, note)) in enumerate(ups.items()):
        way = [move(9, (0, 0, up), (0.2 - 0.1 * i, 0.8 - 0.1 * i))]
        if i == 0:  # its front end stands under the top sheet: back first, once the next one is out of the way
            way = [move(9, (0, 26, 0), (0.6, 0.7)), move(9, (0, 0, up), (0.7, 1))]
        elif i == 1:
            way.insert(0, move(9, (0, 14, 0), (0, 0.1)))
        parts.append(P(key, name, kit(key, lambda k, box=box: ap.rayt(k, box)), way, "chassis",
                       note=note))  # fmt: skip
    parts.append(
        P(
            "supply4",
            "5 V supply, PS4",
            kit("supply4", ap.lhr),
            [move(9, (0, 10, 0), (0, 0.15)), move(9, (0, 0, 400), (0.15, 0.9))],
            "chassis",
            note="Made by LH Research: 75 amperes for the logic.",
        )
    )
    return {
        "parts": parts,
        "steps": STEPS,
        "replaces": ["cabinet"],
        "cables": [],
        "at": (0, -319.0, -alto_cabinet.FLOOR),
    }
