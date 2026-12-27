"""Rear of the DL380 Gen9 as the same unit has it (video N3AKT2ugl4A, ports/taka-virtalahde-ulkona): primary riser
with three slot covers, no secondary riser, no FlexLOM card, one 500 W supply in PS1 and the filler plate in PS2.
Over the supplies the punched plate that closes the opening of the optional serial port. Seen from behind,
left is +X; positions were read off the photos squared up over a millimetre grid (SCALED)."""

import geo
import ports
from machines import dl380g9_live as live
from machines.dl380g9_front import roundel, usb_a
from machines.dl380g9_kit import (
    BACK,
    B,
    F,
    IO,
    PCI,
    SFF,
    block,
    disc,
    hexagon,
    hook,
    hook_rim,
    ink,
    paint,
    pic,
    pill,
    rect,
    screw,
    sheet,
    turned,
)

EDGE = B - 1.2  # brackets of the riser cages
COVERS = (73.0, 53.0, 32.3)


def say(m, arts, name, h, x, z, y):
    return ink(m, arts, name, h, (x, y + 0.12, z), BACK)


def rear(m, arts, by):
    slots_primary(m, arts, by["riser"])
    middle(m, arts, by["riser"])
    upper_right(m, arts, by["case"])
    lower(m, arts, by["case"], by["ports"])
    supply(m, arts, by["psu"])
    fill = by["fill"]
    for a, b in ((60, 65), (206.5, 211.5)):  # nothing but dark behind the small holes
        by["case"].append(block("ioback", a, b, IO - 5, IO - 4, 2, 14, m["dark"]))
    fill.append(block("fill_rear", -206, 212, B - 60, B - 59, 20, 82, m["dark"]))
    fill.append(block("fill_rear", 70, 212, B - 60, B - 59, 1, 20, m["dark"]))


def cover_plate(m, z):
    """One slot cover: flat plate, pressed lozenge, bent left edge with its groove."""
    y = PCI
    p = [block("slotc", 91.4, 199.8, y - 1, y, z - 9.4, z + 9.4, m["galv"])]
    p.append(pill("lozenge", 105.5, 183, z - 4.8, z + 4.8, y, 1.5, m["galv"], 5))
    p.append(block("groove", 189.3, 189.6, y - 0.4, y + 0.05, z - 8.6, z + 8.6, m["dark"]))
    p.append(block("sfold", 190.4, 192.0, y - 0.4, y + 0.7, z - 9.2, z + 9.2, m["galv"], 0.4))
    return p


def slots_primary(m, arts, p):
    g = m["galv"]
    for z in COVERS:
        p += cover_plate(m, z)
    holes = (194, 187, 166.2, 159.2, 152.3, 145.4, 138.4, 131.5, 104.3, 97.4)
    for z in (63.1, 42.7):  # bars between the covers, with their row of square holes and two spring clips
        hs = [rect(x - 1.85, x + 1.85, z - 1.1, z + 1.1) for x in holes]
        p.append(sheet("bar", rect(91, 200, z - 3.3, z + 3.3), hs, EDGE - 1.5, EDGE - 2.7, g))
        p.append(block("barf", 91, 200, EDGE - 9, EDGE - 2, z - 3.3, z - 2.5, g))
        p.append(block("barf", 91, 200, EDGE - 9, EDGE - 2, z + 2.5, z + 3.3, g))
        p.append(block("barb", 91, 200, EDGE - 9.6, EDGE - 9, z - 3.3, z + 3.3, m["dark"]))
        for x in (177.5, 118.5):
            p.append(clip(m, x, z))
    comb = [187 - 6.95 * i for i in range(14)]
    for z0, z1, up in ((80.6, 84.6, 1), (19.0, 24.0, -1)):  # the same row where it is cut by the cage's edge
        edge = [(91, z0), (200, z0), (200, z1), (91, z1)]
        ns = [
            rect(x - 1.85, x + 1.85, z1 - 2.3 if up < 0 else z0 + 0.5, z1 - 0.5 if up < 0 else z0 + 2.2) for x in comb
        ]
        p.append(sheet("comb", edge, ns, EDGE - 1.5, EDGE - 2.7, g))
        p.append(block("barb", 91, 200, EDGE - 9.6, EDGE - 9, z0, z1, m["dark"]))
    p.append(block("cagel", 199.8, 201, EDGE - 40, EDGE, 17.4, 83, g))
    # bracket with the slot numbers
    pts = [(201, 17.4), (216, 17.4), (216, 61), (219.2, 61), (219.2, 70), (213.5, 80), *hook(208.5), (201, 83)]
    p.append(sheet("bracket", pts, [], EDGE, EDGE - 1, g))
    p.append(hook_rim(208.5, EDGE, g))
    p.append(turned("pin", [(1.7, EDGE - 3), (1.7, EDGE + 1.6), (1.1, EDGE + 2.2)], m["steel"], 208.5, 75.4, 10))
    p.append(paint(block("slab", 203.6, 214.4, EDGE - 0.1, EDGE + 0.1, 24, 70.6, None), m, arts, "white"))
    for n, z in (("slot1", 68.3), ("slot2", 52.8), ("slot3", 32.4)):
        p.append(say(m, arts, n, 3.0, 209, z - 1.4, EDGE + 0.1))


def clip(m, x, z):
    lp = []
    for y, w, h in ((EDGE - 1.6, 5.2, 2.6), (EDGE - 0.8, 5.0, 2.4), (EDGE - 0.4, 3.6, 1.6)):
        lp.append(geo.xz(rect(x - w / 2, x + w / 2, z - h / 2, z + h / 2, 0.4), y))
    return geo.loft("clip", lp, m["steel"], False, True)


def middle(m, arts, p):
    """Both riser brackets with their hexagons, hooks and thumb nuts, and the blank between them."""
    g = m["galv"]
    out = [(50.5, 17.3), (62, 17.3), (62, 20), (91, 20), (91, 83), *hook(84.7), *hook(56.8), (50.5, 83)]
    holes = [
        hexagon(70.7, 73.3, 5.6, 5.2, 73.0),
        *[hexagon(70.7, z, 5.6, 5.2) for z in (67.5, 61.5, 55.5, 43.3, 37.4, 31.4)],
    ]
    holes += [disc(70.7, 49.3, 1.4, 8), disc(70.7, 25.2, 1.4, 8)]
    p.append(sheet("bracket", out, holes, EDGE, EDGE - 1.2, g))
    p.append(turned("pin", [(1.5, EDGE - 3), (1.5, EDGE + 1.4), (1.0, EDGE + 2)], m["steel"], 84.7, 75.4, 10))
    p += [hook_rim(x, EDGE, g) for x in (84.7, 56.8)]
    p.append(
        turned(
            "emboss", [(3.6, EDGE - 0.1), (3.2, EDGE + 0.7), (2.1, EDGE + 0.7), (1.9, EDGE + 0.1)], g, 56.5, 67.2, 16
        )
    )
    for a, b in ((52, 90), (-70, -52)):
        p.append(block("hexb", a, b, EDGE - 7, EDGE - 6, 20.6, 82, m["dark"]))
    p.append(paint(block("slab", 52.0, 60.4, EDGE - 0.1, EDGE + 0.1, 31, 63.6, None), m, arts, "white"))
    for n, z in (("slot4", 60.7), ("slot5", 52.7), ("slot6", 35.0)):
        p.append(say(m, arts, n, 3.0, 56.2, z - 0.8, EDGE + 0.1))
    p += screw(m, arts, 56.7, 27.0, EDGE, 3.0, 1.8)
    p.append(block("cager", 90, 91, EDGE - 40, EDGE - 1, 20, 83, g))
    # blank of the secondary riser: one plain plate set back, a fold down each side
    y = B - 12
    p.append(block("blank6", -50.3, 49.5, y - 1, y, 20.4, 82.6, g))
    for a, b in ((-51.0, -49.6), (49.0, 50.6)):
        p.append(block("bfold", a, b, y - 0.5, EDGE - 0.4, 20.4, 82.8, g))
    p.append(block("bfold", -50.3, 49.5, y - 0.5, y + 4.5, 81.4, 82.6, g))
    p.append(block("bfold", -50.3, 49.5, y - 0.5, y + 3, 20.0, 21.0, g))
    out = [(-70.6, 20), (-51, 17.6), (-51, 83), *hook(-57.3), (-70.6, 83)]
    holes = [hexagon(-65, z, 5.6, 5.2) for z in (68.5, 62.6, 56.5, 50.5, 44.4, 38.4, 32.3)]
    p.append(sheet("bracket", out, holes, EDGE, EDGE - 1.2, g))
    p.append(hook_rim(-57.3, EDGE, g))
    p.append(
        turned(
            "emboss", [(3.2, EDGE - 0.1), (2.9, EDGE + 0.6), (2.1, EDGE + 0.6), (1.9, EDGE + 0.1)], g, -60.0, 25.5, 16
        )
    )
    p += screw(m, arts, -57.2, 35.2, EDGE, 3.0, 1.8)


def knockout(m, x, z, y):
    """Steel plate over the serial port's opening: two rows of seven slots, two screw holes, a lip above and below."""
    holes = [
        rect(x + 2.47 * i - 0.7, x + 2.47 * i + 0.7, z + s - 1.25, z + s + 1.25)
        for i in range(-3, 4)
        for s in (-2.0, 2.0)
    ]
    holes += [disc(x + s * 12.3, z, 1.45, 14) for s in (-1, 1)]
    p = [sheet("koplate", geo.rrect(32.2, 11.5, 2.9, 3, x, z), holes, y + 0.9, y - 0.1, m["steel"])]
    for s in (-1, 1):
        p.append(
            turned(
                "korim",
                [(2.0, y + 0.92), (1.7, y + 1.1), (1.45, y + 0.8)],
                m["steel"],
                x + s * 12.3,
                z,
                14,
                False,
                False,
            )
        )
        a, b = sorted((z + s * 5.2, z + s * 6.0))
        p.append(block("kolip", x - 5.9, x + 5.9, y - 0.1, y + 1.5, a, b, m["steel"], 0.25))
        for t in (-1, 1):  # the nicks at the lip's ends
            p.append(block("konick", x + t * 6.2 - 0.3, x + t * 6.2 + 0.3, y + 0.8, y + 0.94, a, b, m["dark"]))
    return p


def upper_right(m, arts, p):
    g, y = m["galv"], SFF
    holes = []
    for i in range(7):
        x = -78.1 - 5.15 * i
        zs = (78.7, 72.8, 66.9, 61.0) if i % 2 == 0 else (81.7, 75.75, 69.85, 63.9)
        holes += [hexagon(x, z, 5.4, 5.0, 62.0, 81.2) for z in zs]
    holes += [disc(-118, 74.6, 2.2, 14), disc(-118, 52.7, 2.2, 14)]
    holes.append(rect(-103.4, -83.8, 48.4, 57.0))  # behind the plate
    holes += [disc(x, 52.7, 1.45, 14) for x in (-105.9, -81.3)]
    p.append(sheet("sffwall", rect(-196.8, -71, 43.6, 85), [h for h in holes if len(h) > 2], y, y - 1.2, g))
    p.append(block("vback", -114, -74, y - 9, y - 8, 45, 83, m["dark"]))
    p.append(block("sffside", -206.5, -196.6, y - 0.6, y + 0.4, 43.6, 85, g))
    p.append(block("sffside", -206.6, -205.6, y, EDGE - 1, 43.6, 85, g))
    p.append(block("sffside", -71.6, -70.6, y, EDGE - 1, 43.6, 85, g))
    p.append(say(m, arts, "serial", 2.7, -93.4, 59.4, y))
    p += knockout(m, -93.6, 52.7, y)
    p.append(say(m, arts, "PS2", 2.7, -76.4, 46.0, y))
    p.append(say(m, arts, "PS1", 2.7, -143.0, 46.0, y))
    holes = [hexagon(-211.3, z, 5.4, 5.0) for z in (72.5, 66.4, 60.3, 54.4, 48.3)]
    p.append(
        sheet(
            "sffedge",
            [(-216, 43.6), (-206.2, 43.6), (-206.2, 83), (-214, 83), (-219.2, 70), (-219.2, 61), (-216, 61)],
            holes,
            EDGE,
            EDGE - 1.2,
            g,
        )
    )
    p.append(block("edgeb", -214.6, -206.6, SFF - 4, SFF - 3, 43.6, 85, m["dark"]))
    p.append(block("shelf", -215.4, -71, B - 60, EDGE - 1.4, 42.2, 43.6, g))  # floor over the supplies
    p.append(block("gapb", -71.4, -69.8, IO + 1, IO + 2, 1, 43, m["dark"]))  # dark between cage and bay
    p.append(block("gapb", -69.8, -67.6, IO + 1, IO + 2, 19.8, 43, m["dark"]))  # and over the I/O panel's end
    p.append(block("bayl", -72.4, -71.2, B - 90, IO, 1, 43, g))
    p.append(block("bayl", -142.4, -141.4, B - 90, B - 8, 1, 42.4, g))


def jack(m, arts, x, z, y, port, w=12.2, h=9.6):
    """RJ-45 opening with its latch slot upwards, lined, contacts on the floor, lamps in both upper corners."""
    a, b = w / 2, z - 5.4
    out = [
        (x - a, b),
        (x + a, b),
        (x + a, b + 6.8),
        (x + 3.2, b + 6.8),
        (x + 3.2, b + 8.3),
        (x + 1.7, b + 8.3),
        (x + 1.7, b + h),
    ]
    out += [(x - 1.7, b + h), (x - 1.7, b + 8.3), (x - 3.2, b + 8.3), (x - 3.2, b + 6.8), (x - a, b + 6.8)]
    p = [ports.plate("jhole", rect(x - a, x + a, b, b + h), 0, 0, y - 9, m["dark"])]
    p.append(
        geo.decal("d_wires", 8.6, 6.0, (x, y - 5.4, b + 1.5), BACK, (0, -0.75, 0.66), m["decal"], arts["wires"][0])
    )
    for s in (-1, 1):
        lamp = block("jlamp", x + s * 3.7, x + s * 6.3, y - 0.5, y + 0.12, b + 7.6, b + 9.7, None)
        p += live.tag("lamp_" + port.format("link" if s > 0 else "active"), paint(lamp, m, arts, "green"))
    return out, p


def lower(m, arts, p, q):
    """The I/O panel under the slots."""
    g, y = m["galv"], IO
    holes = [rect(208.0, 210, 8.6, 12.3), rect(208.0, 210, 3.0, 6.6), rect(135, 192.5, 3.4, 17, 1.2)]
    holes += [
        rect(102.2, 115.4, 11.0, 17.0, 0.4),
        rect(102.2, 115.4, 2.5, 8.4, 0.4),
        disc(62.6, 9.2, 1.7, 10),
        rect(39.6, 59.0, 3.6, 16.0, 0.4),
    ]
    holes += [
        rect(-23.4, 34.9, 2.8, 16.0, 0.4),
        rect(118.4, 121.2, 6.2, 8.5, 0.2),
        [(-29.4, 5.6), (-57.8, 5.6), (-57.8, 15.6), (-29.4, 15.6)],
    ]
    edge = [(-70, 0.6), (213.6, 0.6), (213.6, 17.2), (62, 17.2), (62, 19.6), (-70, 19.6)]
    p.append(sheet("iopanel", edge, holes, y, y - 1.2, g))
    film = [(-34.6, 0.8), (212.6, 0.8), (212.6, 17.0), (62, 17.0), (62, 19.4), (-34.6, 19.4)]
    p.append(paint(sheet("film", film, holes[:-1], y + 0.08, y, m["print"], rim=False, walls=False), m, arts, "white"))
    p += screw(m, arts, 202, 9.3, y + 0.1, 3.0, 1.8)
    q.append(say(m, arts, "net4", 8.2, 195.3, 9.0, y))
    q.append(say(m, arts, "net1", 8.2, 132.0, 9.0, y))
    # blank of the FlexLOM bay: set back, pressed out, four screw lobes above
    p.append(block("flex", 135, 192.5, y - 3, y - 2, 3, 17.4, g))
    p.append(pill("flexp", 141, 186.6, 6.0, 14.6, y - 2, 1.6, g, 3, 1.6))
    p.append(block("lobeb", 134, 193.5, y - 9, y - 8, 16.6, 20.4, m["dark"]))
    for x in (187.6, 173.0, 154.6, 140.0):
        p.append(pill("lobe", x - 3.6, x + 3.6, 15.6, 20.0, y - 0.2, 0.9, g, 3))
    # UID button, black USB label and both USB 3.0 sockets
    uid = paint(block("uidb", 118.6, 121.0, y - 1, y + 0.7, 6.4, 8.3, None, 0.2), m, arts, "off")
    q += live.tag("lamp_uid", uid)
    q.append(say(m, arts, "uid", 2.1, 119.8, 3.9, y))
    q.append(paint(block("usblab", 90.5, 101.9, y, y + 0.12, 1.7, 17.0, None), m, arts, "ink"))
    q.append(paint(block("usblab", 101.9, 116.6, y, y + 0.12, 8.6, 10.8, None), m, arts, "ink"))
    for z in (14.0, 5.5):
        q += usb_a(m, arts, 108.8, z, y + 0.6, True)
        q.append(say(m, arts, "ss", 2.5, 97.0, z, y + 0.12))
    # folded bracket that holds the riser cage, with its two nuts
    p.append(sheet("hanger", [(68.5, 5), (89.7, 5), (89.7, 19.8), (68.5, 19.8)], [], y + 6, y + 5, g, back=True))
    p.append(block("hangerf", 68.5, 89.7, y, y + 5.4, 5, 6.0, g))
    for x in (83.4, 74.2):
        p.append(
            turned(
                "nut",
                [(2.7, y + 5.9), (2.7, y + 7.4), (2.2, y + 7.8), (1.3, y + 7.8), (1.3, y + 6.2)],
                m["steel"],
                x,
                12.4,
                12,
            )
        )
    p.append(block("hanger2", 66.6, 68, y, y + 9, 5, 19.8, g))
    # iLO and the four network ports in one shell
    for a, b, cs, n in ((39.8, 58.8, (49.4,), "ilo"), (-23.2, 34.7, (26.9, 12.8, -1.4, -15.5), None)):
        hs, extra = [], []
        for i, x in enumerate(cs):
            o, e = jack(m, arts, x, 9.3, y + 0.8, "ilo_{}" if n else "nic_{}_" + str(i))
            hs.append(o)
            extra += e
        q.append(sheet("rjshell", rect(a, b, 3.8, 15.8, 0.3), hs, y + 0.8, y - 8.5, m["steel"], inner=m["dark"]))
        q += extra
    q.append(say(m, arts, "ilo", 2.5, 35.4, 17.5, y))
    q.append(say(m, arts, "net1r", 8.2, 37.1, 8.6, y))
    q.append(say(m, arts, "net4l", 2.5, -31.0, 2.9, y) if "net4l" in arts else say(m, arts, "net4", 6, -25, 9, y))
    # VGA on its blue label
    label = [(-34.4, 1.4), (-69, 1.4), (-69, 19.2), (-25.4, 19.2), (-25.4, 5.8), (-34.4, 5.8)]
    q.append(
        paint(
            sheet("vlabel", label, [rect(-58.6, -28.8, 5.2, 15.8)], y + 0.14, y, m["print"], rim=False, walls=False),
            m,
            arts,
            "blue",
        )
    )
    q.append(
        sheet(
            "vflange",
            rect(-59.4, -27.6, 4.4, 16.4, 5.9, 5),
            [ports.at(ports.dshape(18.6, 10.0, 2.0), -43.6, 10.5)],
            y + 0.8,
            y,
            m["steel"],
        )
    )
    q += ports.dsub(m, arts, 9, -43.6, 10.5, y + 0.4, "vga")
    q.append(say(m, arts, "screen", 2.6, -43.6, 2.9, y + 0.14))


def ps2edge():
    """Outline of the filler plate with the notches of its spring tongues."""
    p = [(-137, 2.6), (-119, 2.6), (-118, 4.4), (-117, 2.6), (-96, 2.6), (-95, 4.4), (-94, 2.6), (-75.5, 2.6), (-73, 5)]
    p += [
        (-73, 14),
        (-74.8, 14.6),
        (-74.8, 15.4),
        (-73, 16),
        (-73, 27),
        (-74.8, 27.6),
        (-74.8, 28.4),
        (-73, 29),
        (-73, 38.8),
        (-75.5, 41.2),
    ]
    p += [
        (-110, 41.2),
        (-111.4, 39.4),
        (-131, 39.4),
        (-132.4, 41.2),
        (-137, 41.2),
        (-139.6, 38.8),
        (-139.6, 29),
        (-137.8, 28.4),
        (-137.8, 27.6),
        (-139.6, 27),
    ]
    return [*p, (-139.6, 16), (-137.8, 15.4), (-137.8, 14.6), (-139.6, 14), (-139.6, 5)]


def supply(m, arts, p):
    """500 W Flex Slot supply in the outer bay, the pressed filler in the inner one."""
    g, k = m["galv"], m["black"]
    # filler
    y = B - 14
    holes = [disc(x, 21.6, 9.1, 28) for x in (-92, -119.4)]
    p.append(sheet("psblank", ps2edge(), holes, y, y - 1.6, m["steel"]))
    p.append(block("psback", -138, -74, y - 30, y - 29, 3, 41, m["dark"]))
    for x in (-92, -119.4):
        lip = [(disc(x, 21.6, r, 28), y + h) for r, h in ((10.4, -0.05), (10.0, 0.5), (9.5, 0.5), (9.1, -0.1))]
        p.append(ports.turned("lip", lip, g))
    p.append(say(m, arts, "top", 7.6, -92.5, 35.2, y))
    # supply: body, face with the fan opening
    y, cx, cz = B - 15, -165.7, 21.8
    p.append(block("psbody", -209.6, -143.6, y - 60, y - 14, 2.4, 42, g))
    fan = [
        (cx - 18.6, 12),
        (cx - 10.8, 3.8),
        (cx + 10.8, 3.8),
        (cx + 18.6, 12),
        (cx + 18.6, 31.6),
        (cx + 10.8, 39.8),
        (cx - 10.8, 39.8),
        (cx - 18.6, 31.6),
    ]
    inlet = rect(-209.0, -188.0, 3.0, 33.6)
    p.append(sheet("psface", rect(-209.8, -143.6, 2.2, 42.2, 0.6), [fan, inlet], y, y - 14, g))
    p.append(block("pswell", cx - 19, cx + 19, y - 14, y - 13, 3, 41, m["dark"]))
    fan_unit(m, arts, p, cx, cz, y)
    for x, z in ((-149.6, 37.6), (-181.6, 37.6), (-149.6, 6.6), (-181.6, 6.6)):
        p.append(
            turned(
                "grommet", [(4.2, y - 0.2), (4.2, y + 0.7), (3.7, y + 1.1), (2.6, y + 1.1)], k, x, z, 14, False, False
            )
        )
        p += screw(m, arts, x, z, y + 0.4, 3.5, 1.9, 14, head="cross")
    # lamp
    p.append(
        turned("bezel", [(3.5, y - 0.1), (3.5, y + 0.5), (2.1, y + 0.6)], m["steel"], -191.3, 37.4, 14, False, False)
    )
    lens = turned("lens", [(2.1, y), (2.0, y + 0.9), (1.2, y + 1.3)], m["dark"], -191.3, 37.4, 14)
    p += live.tag("lamp_supply", paint(lens, m, arts, "green"))
    # C14 inlet lying on its side, the chamfered (earth) corners to the outer wall
    ix = -199.8
    ch = [(ix + 8.2, 6.2), (ix + 8.2, 30.2), (ix - 4.6, 30.2), (ix - 8.2, 26.4), (ix - 8.2, 10.0), (ix - 4.6, 6.2)]
    p.append(sheet("inlet", rect(-208.9, -188.1, 3.1, 33.5, 0.8), [ch], y + 2.2, y + 1.0, k))
    p.append(sheet("inletw", rect(-208.4, -188.6, 3.4, 33.2), [ch], y + 1.0, y - 14, m["dark"], rim=False))
    p.append(block("inletb", -208.4, -189, y - 13, y - 12, 4, 33, k))
    for x, z in ((ix + 2.0, 25.2), (ix - 2.0, 18.2), (ix + 2.0, 11.2)):
        p.append(block("blade", x - 2.0, x + 2.0, y - 13, y - 1.2, z - 1.0, z + 1.0, m["steel"], 0.4))
    # release latch: steel strip out of the supply's top edge, maroon cap on its end
    p.append(block("strip", -206.6, -198.6, y - 2, y + 7, 37.6, 39.2, m["steel"], 0.2))
    lt = [
        (y + 4.4, 33.4),
        (y + 5.2, 32.4),
        (y + 13.6, 32.4),
        (y + 14.8, 33.4),
        (y + 14.8, 36.4),
        (y + 13.2, 38.4),
        (y + 4.4, 38.4),
    ]
    la = geo.loft("latch", [geo.yz(lt, x) for x in (-196.4, -207.0)], None)
    geo.bevel(la, 0.6, 2, 30)
    p.append(paint(la, m, arts, "maroon"))
    # pull handle across the fan: flat bow with a wider foot at each end
    y1 = y + 15.0
    bow = [(-144.6, y), (-144.6, y1 - 4), (-146.6, y1 - 1.2), (-150, y1), (-184, y1), (-187.4, y1 - 1.2), (-189.4, y1 - 4), (-189.4, y),
           (-187.2, y), (-187.2, y1 - 4.4), (-185.6, y1 - 2.6), (-183.4, y1 - 2.2), (-150.6, y1 - 2.2), (-148.4, y1 - 2.6), (-146.8, y1 - 4.4), (-146.8, y)]  # fmt: skip
    h = geo.prism("handle", bow, "z", 19.2, 23.6, k)
    geo.bevel(h, 0.6, 1, 40)
    p.append(h)
    p.append(strap(m, -173.4, y + 12.6, 20.4))
    for x in (-145.6, -188.3):
        p.append(block("hfoot", x - 1.2, x + 1.2, y - 0.2, y + 5, 15.6, 27.2, k, 0.6))


def strap(m, x, y, z, w=15.0):
    """Hook-and-loop strap rolled up round the handle, as the unit wears it."""
    import math

    def lap(ry, rz, n=20):
        return [
            (y + ry * math.cos(a), z + rz * math.sin(a) - 0.6 * math.cos(a))
            for a in (2 * math.pi * i / n for i in range(n))
        ]

    at = [
        (x - w / 2, 8.6, 11.0),
        (x - w / 2, 9.6, 12.2),
        (x - w / 2 + 0.6, 10.2, 12.8),
        (x + w / 2 - 0.6, 10.2, 12.8),
        (x + w / 2, 9.6, 12.2),
        (x + w / 2, 8.6, 11.0),
    ]
    o = geo.loft("strap", [geo.yz(lap(ry, rz), u) for u, ry, rz in at], m["strap"], closed=True)
    geo.shade(o, math.radians(40))
    return o


def fan_unit(m, arts, p, cx, cz, y):
    """Axial fan behind its opening: hub with the rating, swept struts, blades behind them, the loom."""
    import math

    k = m["black"]
    p.append(turned("hub", [(10.4, y - 9), (10.4, y - 2.0), (9.9, y - 1.4)], k, cx, cz, 28, False, True))
    p.append(roundel(m, arts, cx, cz, 9.9, y - 1.3, "hub", 1))

    def swept(name, r0, r1, a0, sweep, half, y0, y1, mat, lean=0.0, n=5):
        lps = []
        for i in range(n + 1):
            t = i / n
            r, a = r0 + (r1 - r0) * t, a0 + sweep * t
            w = half / r
            c = [(a - w, y1), (a + w, y1 - lean), (a + w, y0 - lean), (a - w, y0)]
            lps.append([geo.Vector((cx + r * math.cos(b), d, cz + r * math.sin(b))) for b, d in c])
        o = geo.loft(name, lps, mat, False, False)
        return o

    for i in range(4):
        p.append(swept("strut", 10, 21.5, math.radians(38 + 90 * i), -0.75, 1.0, y - 5, y - 2.2, k))
    for i in range(7):
        p.append(swept("fanb", 10, 18.6, 2 * math.pi * i / 7, 0.5, 4.6, y - 11.4, y - 10.6, k, 3.0, 3))
    for i, c in enumerate(("red", "yellow", "wire", "black")):  # loom, upper left
        x = cx + 17.6 - 1.5 * i
        p.append(
            paint(
                geo.tube(
                    "loom",
                    [(x, y - 11, 38), (x - 0.6, y - 6 - i * 0.6, 33), (cx + 15.6 - i, y - 5.4, 27)],
                    0.6,
                    m["print"],
                    5,
                    3,
                ),
                m,
                arts,
                c,
            )
        )


__all__ = ["F", "pic", "rear"]
