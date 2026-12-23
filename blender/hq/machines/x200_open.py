"""The ThinkPad X200 opened, in the order of Lenovo's hardware maintenance manual: battery; disk and memory; keyboard; palm rest; cards,
speaker and backup battery; display; keyboard bezel; system board; cooler and fan; the display itself. One change to that order: the
manual takes the keyboard bezel off before the display, here it leaves after it, because the closed model's hinges stand on it.
Case, keys, covers, sockets and lid are the closed machine's own objects (`openable.closed`), sawn and hollowed here.
The works: x200_board.py, x200_cards.py, x200_inlid.py; places: x200_layout.py; pictures: x200_inart.py; sources: x200.sources.md, "Inside".
"""

import math

import geo
import openable as op
from commodore import swatch
from machines import x200_board as board
from machines import x200_cards as cards
from machines import x200_inart as pictures
from machines import x200_inlid as inlid
from machines import x200_layout as lay
from machines import x200_lid as lid
from machines.x200_board import hbox
from machines.x200_keys import XY

try:
    import bpy
    from mathutils import Matrix, Vector
except ImportError:
    bpy = Matrix = Vector = None


def open_art(a):
    return pictures.artwork(a)


def stem(o):
    return o.name.split(".")[0]


def middle(o):
    b = [Vector(c) for c in o.bound_box]
    return sum(b, Vector()) / 8


def take(obs, *names, where=None):
    """Remove the objects with these names (and in this place) from the list and return them."""
    out = [o for o in obs if (not names or stem(o) in names) and (where is None or where(middle(o)))]
    obs[:] = [o for o in obs if o not in out]
    return out


def inside(boxes):
    return lambda c: any(all(a <= q <= b for q, (a, b) in zip(c, box, strict=True)) for box in boxes)


# --- frames: desk, machine (lid shut, rim at z 0), lid (standing) ---------------------------------------------------


def frames():
    from machines import x200 as desk

    stand = Matrix.Translation((0, 0, desk.LIFT)) @ Matrix.Rotation(math.radians(desk.TILT), 4, "X")
    p, h = Vector(lid.PIVOT), Vector(lid.HINGE)
    swing = Matrix.Translation(h) @ Matrix.Rotation(math.radians(90 - lid.OPEN), 4, "X") @ Matrix.Translation(-p)
    return stand, stand @ swing


def turned(parts, m):
    for o in parts:
        o.data.transform(m)
    return parts


# --- case -------------------------------------------------------------------------------------------------------------

# parts of the side walls over the sockets: they leave with the bezel, the card cage or the card, so that the sockets come out upwards
OVER = {
    "frame": [((-150, -143.4), (17.4, 33.0), (-10.0, 4)), ((-150, -143.4), (-18.6, 14.6), (-12.5, 4)), ((-150, -143.4), (-39.4, -23.6), (-11.7, 4))],
    "cage": [((-150, -143.4), (-59.2, -43.8), (-12.8, 0)), ((-150, -143.4), (-97.0, -40.6), (-5.5, 0))],
    "io_card": [((143.4, 150), (-82.0, -17.6), (-8.4, 0))],
}  # fmt: skip
RIM = -2.2  # the bezel is the part of the case above this height


def box_of(b):
    return hbox(*b[0], *b[1], *b[2])


def open_case(shell, w):
    """Take the bezel and the strips over the sockets off the case, then make its rooms as wide as the real parts need them.
    Returns {part: [pieces]}."""
    c, out = w.c, {"frame": [], "cage": [], "io_card": []}
    for name, boxes in OVER.items():
        for b in boxes:
            shell, bit = geo.part(shell, box_of(b), c["black"])
            bit.name = "strip"
            out[name].append(bit)
    shell, bezel = geo.part(shell, hbox(-150, 150, -31.9, 110, RIM, 4), c["black"])
    geo.cut(bezel, [hbox(-67.6, -49.2, 93.3, 96.4)], c["black"])  # way of the display lead
    bezel.name = "bezelframe"
    out["frame"].append(bezel)
    x0, x1, y0, y1, _, _ = cards.DISK
    prof = [(-31.5, 2.0), (-96.4, 2.0), (-96.4, -9.6), (-91.0, -12.4), (-80.0, -15.2), (-70.0, -16.0), (-31.5, -16.0)]
    for cutter in (
        geo.prism("c", prof, "x", -145.3, 145.3, None),
        hbox(-143.9, -74.5, 60.0, 102.6, -8.0, RIM + 1),  # deck over the fan
        hbox(-145.3, -74.5, 34.0, 66.0, -16.6, -6.0),
        hbox(45.0, 144.6, y0 - 1.9, y1 + 1.9, -17.2, -6.0),  # disk bay, and its way out
        hbox(140.0, 146.5, y0 - 1.9, y1 + 1.9, -17.2, -4.6),
        hbox(-145.3, -130.8, -40.2, -22.8, -17.6, -10.0),  # network socket
        hbox(-64.8, -13.4, 22.6, 34.4, -30, -6.0),  # the docking connector looks out here
    ):
        geo.cut(shell, [cutter], c["mag"])
    for u0, u1 in ((21, 38), (48, 65), (75.5, 95), (105, 127)):  # windows in the roof of the battery bay
        geo.cut(
            shell,
            [geo.prism("c", geo.rrect(u1 - u0, 16.6, 3, 3, 147.5 - (u0 + u1) / 2, 75.6), "z", -9, 2, None)],
            c["mag"],
        )
    room = inside([((-145.6, 145.6), (-97, 102.8), (-17.9, -2.3))])

    def inner(f):
        q = f.center
        return room(q) and not (q.y > 64.4 and q.x > -73) and not (f.normal.z < -0.3)

    w.dress(shell, "mag", "floor", None, inner)
    w.dress(
        shell,
        "mag",
        None,
        None,
        lambda f: f.normal.z > 0.5 and f.center.y > 62 and f.center.x > -74.6 and -8 < f.center.z < RIM + 0.1,
    )
    w.dress(  # the outer walls are black plastic, also from inside
        shell,
        "black",
        None,
        None,
        lambda f: (
            (
                abs(f.normal.z) < 0.5
                and room(f.center)
                and (abs(f.center.x) > 139 or f.center.y > 96 or f.center.y < -90)
            )
            or (abs(f.center.x) > 142 and -9 < f.center.z < RIM + 0.1)
        ),
    )
    return shell, out


def bosses(w):
    """Screw posts, walls round the disk and seats of the case. ESTIMATE: places follow the holes of the board."""
    k, out = w.kit(), []
    for x, y, r, pad in lay.HOLES:
        if pad and y > lay.FRONT + 6 and (x, y) not in lay.COOLER_HOLES + lay.COOLER_LOW and y < 56:
            k.at(x, y).tube([(3.0, -16.05), (2.6, lay.LOW - 0.1), (1.1, lay.LOW - 0.1), (1.1, -13.0)], "mag", "z", 12)
    for a, b, c, d, z in (
        (42.8, 44.6, -8.0, 0.0, -9),
        (48.0, 143.0, -17.4, -16.0, -8.0),
        (84.0, 85.4, -78.0, -20.0, -13.0),
        (36.0, 84.0, -51.0, -49.8, -13.4),
    ):
        k.at((a + b) / 2, (c + d) / 2).box(b - a, d - c, z + 17.0, "mag", z=-17.0)
    for x0, x1, wx0, wx1 in (
        (-70.0, -33.0, -60, -44),
        (-28.0, 15.0, -22, 9),
    ):  # steel sheets on the roof of the battery bay
        plate = w.slab(
            "bits_roof",
            [(x0, 67.0), (x1, 67.0), (x1, 91.0), (x0, 91.0)],
            -7.1,
            -6.98,
            "steel",
            None,
            None,
            [hbox(wx0, wx1, 72, 86)] if x0 > -50 else (),
        )
        out.append(plate)
    return [*out, k.make("bits_bosses", w.m)]


def palm_inside(w):
    """Foils, ribs, latch and the lead of the fingerprint reader under the palm rest."""
    x0, y0, x1, y1 = board.PALM
    k = w.kit()
    foil = w.slab(
        "bits_foil",
        [(x0, y0), (x1, y0), (x1, y1), (17.5, y1), (17.5, -60.5), (-49.5, -60.5), (-49.5, y1), (x0, y1)],
        -2.72,
        -2.62,
        "black",
        None,
        "palm",
    )
    for a, b, c, d, h in (
        (-134, 134, -93.4, -92.2, 1.0),
        (-134, -52, -44.0, -42.8, 1.2),
        (20, 134, -44.0, -42.8, 1.2),
        (-60, 60, -62.6, -61.4, 0.8),
    ):
        k.low((a + b) / 2, (c + d) / 2, -2.6).box(b - a, d - c, h, "blackp")
    x, y = XY(186, 123.5)
    k.low(x, y, -2.6).box(26, 11, 0.9, "steel")
    for j in range(5):
        for s in (-1, 1):
            k.at(x - 9.6 + 4.8 * j, y + s * 2.4, -3.56).box(2.0, 2.0, 0.05, "black", floor=True)
    k.low(x - 24, y + 3, -2.7).box(24, 4.0, 0.3, "orange")
    k.low(x - 35, y + 7.6, -2.7).box(4.0, 13.0, 0.3, "orange")
    k.low(x - 35, y + 14.6, -2.7).box(8.0, 5.0, 1.0, "socket")
    k.low(66.5, -88.6, -2.6).box(50, 4.0, 0.8, "steel")  # latch slide
    for a, b, c, d in ((93.6, 96.3, 98, 121.4), (157.7, 160.4, 98, 121.4), (96.3, 157.7, 119.2, 121.4)):
        x, y = XY((a + b) / 2, (c + d) / 2)  # rim under the gap round the TrackPoint's buttons
        k.low(x, y, -2.72).box(b - a, d - c, 3.6, "black")
    return [foil, k.make("bits_palm", w.m)]


def display_lead(w, end):
    """Flat orange lead from its socket on the board over the battery bay and up behind the keyboard into the lid."""
    k = w.kit()
    k.at(-59.4, 45.9, -7.35).box(18.0, 8.0, 0.4, "orange", floor=True)
    k.box(16.0, 5.0, 0.05, "wgrey", z=0.4)
    k.at(-58.4, 71.6, -6.95, 90).box(45.0, 15.0, 0.1, "orange", top="flex", floor=True)
    k.at(-58.4, 94.2, -6.95).box(15.0, 0.15, 3.0, "orange")
    k.at(-58.4, 94.2, -4.0).box(18.2, 1.6, 7.25, "black")  # wrapped in black where it crosses into the lid, ESTIMATE
    k.at().poly_bar((-58.4, 94.2, 3.3), tuple(end), 15.0, 0.12, "black")
    return k.make("bits_lead", w.m)


def keyboard_back(w):
    """Aluminium plate under the keys (black above, as the closed keyboard shows between its caps), its flat lead with the connector and four threaded posts."""
    p = [
        (-0.4, -29.4),
        (18.6, -29.4),
        (18.6, -31.6),
        (176.0, -31.6),
        (176.0, -27.2),
        (286.0, -27.2),
        (286.0, 98.8),
        (231.8, 98.8),
        (231.8, 95.8),
        (157.4, 95.8),
        (157.4, 118.8),
        (96.6, 118.8),
        (96.6, 95.8),
        (-0.4, 95.8),
    ]
    ob = w.slab("bits_keyback", [XY(*q) for q in reversed(p)], -6.75, -6.55, "black", None, "keyback")
    k = w.kit()
    z = -6.8
    for (x0, y0), (x1, y1), b in (
        ((-14, 88), (-14, 62), 26),
        ((-14, 66), (12, 52), 9),
        ((9, 54), (9, 22), 9),
        ((9, 26), (6, 12), 11),
    ):
        k.at().poly_bar((x0, y0, z - 0.12), (x1, y1, z - 0.12), b, 0.15, "orange")
    k.at(5.0, 9.0, z - 0.4).box(6.5, 17.0, 0.35, "orange", floor=True)
    return [ob, k.make("bits_keylead", w.m)]


# --- the kit ------------------------------------------------------------------------------------------------------------


def objects(a, arts):
    from machines import x200 as desk

    w = board.Works(a, arts)
    stand, up = frames()
    kit = desk.build(a, arts)
    kit["groups"]["screen"] = [kit.pop("glass")]  # flat glass: `closed` only looks for picture tubes
    c = op.closed(kit, "base", "lid", "keyboard", "battery", "screen")
    upper = [*c["lid"], *c["screen"]]
    turned([o for n, q in c.items() if n not in ("lid", "screen") for o in q], stand.inverted())
    turned(upper, up.inverted())
    base, keys, top = c["base"], c["panel_keyboard"], c["lid"]
    (shell,) = take(base, "shell")
    shell, off = open_case(shell, w)
    for name, boxes in OVER.items():  # prints on those strips
        off[name] += take_prints(base, boxes)
    for o in take(base, "bayplate", where=lambda q: q.x > 15) + take(base, "dock") + take(keys, "tray"):
        bpy.data.objects.remove(o)
    cage = take(base, "dummy", "eject") + take(base, "rib", where=lambda q: q.z > -9)
    stay = [o for o in base if stem(o) in STAY or stem(o).startswith(("d_", "p_"))]
    base[:] = [o for o in base if o not in stay]
    left = take(base, where=lambda q: q.x < -133 and -60 < q.y < 34)
    base += stay
    right = take(
        base,
        "usb",
        "usbt",
        "usbb",
        "usbc",
        "audio",
        "ahole",
        "rj11",
        "rjc",
        "spring",
        where=lambda q: q.x > 133 and -83 < q.y < -17,
    )
    base += take(c["panel_memory"], "d_i_s")  # the marks beside the cover are printed on the case
    cover, bezel = inlid.split(take(top, "lidshell")[0], w)
    outer = take(top, "d_lidlights", "d_lenovo_lid", "p_badge", "d_lit_lid", "feed")
    edge = take(top, "panel_edge")
    obs = {
        "battery": c["panel_battery"],
        "panel_hdd": c["panel_hdd"],
        "disk": cards.disk(w),
        "panel_memory": c["panel_memory"],
        "ram_1": cards.memory(w, 0),
        "ram_2": cards.memory(w, 1),
        "keyboard": [*keys, *keyboard_back(w)],
        "panel_palmrest": [*c["panel_palmrest"], *palm_inside(w)],
        "io_card": [*right, *off["io_card"], *cards.io_card(w)],
        "wireless": cards.wireless(w),
        "speaker": cards.speaker(w),
        "backup_battery": cards.coin_cell(w),
        "panel_frame": off["frame"],
        "shield": board.shield(w),
        "cage": [*cage, *off["cage"], *board.cage(w)],
        "mainboard": [*left, board.bare(w), board.upper(w), board.lower(w)],
        "ic_cpu": [board.processor(w)],
        "heatsink": board.heatsink(w),
        "fan": board.fan(w),
    }
    knuckles = take(base, "hinge")
    obs["base"] = [shell, *base, *bosses(w)]
    turned(knuckles, up.inverted() @ stand)
    high = {
        "panel_lid": [
            cover,
            *outer,
            inlid.cover_ribs(w),
        ],  # the cover comes first: it carries the hinge line of the lid
        "panel_bezel": [bezel, *top],
        "lcd": [
            *inlid.panel(w, edge[0]),
            *turned([display_lead(w, stand.inverted() @ up @ Vector((-58.4, 7.0, -99.0)))], up.inverted() @ stand),
        ],
        "screen": c["screen"],
        "inverter": inlid.inverter(w),
        "bluetooth": inlid.bluetooth(w),
        "antennas": inlid.antennas(w),
        "hinges": [*knuckles, *inlid.hinge_arms(w)],
    }
    for name, parts in (obs | high).items():
        if name != "screen":
            swatch(parts, w.uv, w.m)
        turned(parts, up if name in high else stand)
    return obs | high, stand, up


STAY = ("slider", "radio", "rib", "foot", "screw", "pad", "plinth", "sheet", "hump", "inlet", "inletpin", "inletend")


def take_prints(base, boxes):
    here = inside(boxes)
    out = [o for o in base if stem(o).startswith("d_") and here(middle(o))]
    base[:] = [o for o in base if o not in out]
    return out


NOTES = {
    "base": ("Base", "The grid in the empty bay is the floor under the disk."),
    "battery": ("Battery", "Six lithium-ion cells in two rows; its rounded back lifts the rear of the computer."),
    "panel_hdd": ("Disk cover", "One screw holds it."),
    "disk": ("Hard disk", "A 2.5 inch SATA disk between two rubber rails that take up knocks."),
    "panel_memory": ("Memory cover", "Two screws hold it."),
    "ram_1": ("Memory module 1", "DDR3 memory on a module half as long as that of a desktop computer."),
    "ram_2": ("Memory module 2", "DDR3, of the same kind as the first module."),
    "keyboard": ("Keyboard", "The red TrackPoint moves the pointer: it feels how hard it is pushed and does not travel."),
    "panel_palmrest": ("Palm rest", "The fingerprint reader is wired to the system board; this model has no touchpad."),
    "io_card": ("Socket card", "USB, headphones, microphone, modem and the memory-card slot on a board of their own."),
    "wireless": ("Wireless network card", "The socket behind it is for a mobile-network card and is empty here."),
    "speaker": ("Loudspeaker", "There is only one."),
    "backup_battery": ("Backup battery", "A coin cell that keeps the clock running."),
    "panel_frame": ("Keyboard bezel", "The frame around the keyboard."),
    "shield": ("Steel plates", "The square one stiffens the board behind the processor, where the cooler's screws pull."),
    "cage": ("ExpressCard slot", "Expansion cards slide in from the left; the plastic dummy keeps dust out."),
    "mainboard": ("System board", "Both faces are full: the memory, the processor and the chip set hang on the underside."),
    "ic_cpu": ("Core 2 Duo P8400 processor", "Two cores at 2.26 GHz. It is soldered to the board."),
    "heatsink": ("Cooler", "The flat pipe carries the heat of the processor and of the chip beside it to the fins at the left."),
    "fan": ("Fan", "It draws air in from above and below and blows it out through the fins."),
    "panel_lid": ("Display cover", "The aerials lie along its upper edge."),
    "panel_bezel": ("Display bezel", "The frame around the picture. This one has no camera."),
    "lcd": ("Flat panel", "12.1 inches, 1280 x 800 pixels."),
    "screen": ("Picture", "The part of the flat panel that lights up."),
    "inverter": ("Inverter", "It makes the high voltage for the fluorescent lamp behind the panel."),
    "bluetooth": ("Bluetooth card", "A small radio for wireless mice and headsets."),
    "antennas": ("Aerials", "Their leads run down both sides and through the hinges to the wireless cards."),
    "hinges": ("Hinges", "Steel, screwed to both the case and the panel."),
}  # fmt: skip

STEPS = [
    "Lift the computer and slide the battery out",
    "Take off the two covers, pull the disk out and tip the memory out",
    "Lift the keyboard out",
    "Lift the palm rest off",
    "Take out the cards, the loudspeaker and the backup battery",
    "Lift the display off with its hinges",
    "Lift off the keyboard bezel and the steel plates",
    "Lift the system board out, with cooler and fan",
    "Turn the board over and unscrew the cooler",
    "Take the display apart",
]
LIFT = 175.0


def open_kit(a, arts):
    obs, stand, up = objects(a, arts)

    def at(p, m=stand):
        return tuple(m @ Vector(p))

    def way(p, m=stand):
        return tuple(m.to_3x3() @ Vector(p))

    def path(step, *legs):
        return [op.move(step, by, (a0, a1)) for by, a0, a1 in legs]

    def to(ref, spot, *done):
        """What is left to go so that `ref` (machine frame) ends at `spot` (over the desk) after the moves `done`."""
        p = Vector(at(ref))
        for d in done:
            p += Vector(d)
        return tuple(Vector((spot[0], spot[1], spot[2] - LIFT)) - p)

    def leave(step, ref, spot, *first, span=(0.0, 1.0)):
        """First legs, then above or below everything, across, and down or up to the spot."""
        s0, s1 = span
        d = s1 - s0
        out, t = [], s0
        for by, share in first:
            out.append(op.move(step, by, (t, t + share * d)))
            t += share * d
        rest = Vector(to(ref, spot, *(by for by, _ in first)))
        out.append(op.move(step, (rest.x, rest.y, 0), (t, s1 - 0.12 * d)))
        out.append(op.move(step, (0, 0, rest.z), (s1 - 0.3 * d, s1)))
        return out

    y1 = way((0, 1, 0))
    z1 = way((0, 0, 1))
    x1 = (1, 0, 0)

    def n(v, k):
        return tuple(q * k for q in v)

    m = {}
    m["battery"] = [
        op.move(1, n(y1, 62), (0.4, 0.62)),
        *leave(1, (32, 86, -13), (-150, -196, 16), (n(y1, 62), 0.0), ((0, 0, -118), 0.4), span=(0.6, 1.0))[1:],
    ]
    m["panel_hdd"] = leave(
        2, (146.6, 21, -11), (112, -186, 10), (n(x1, 46), 0.35), ((0, 0, -120), 0.25), span=(0.0, 0.45)
    )
    m["disk"] = leave(2, (95, 21, -12), (42, -190, 8), (n(x1, 122), 0.45), ((0, 0, -120), 0.2), span=(0.12, 0.8))
    m["panel_memory"] = leave(2, (-18, -23, -18), (-204, -296, 4), (n(z1, -60), 0.35), span=(0.2, 0.7))
    for i, (x, sgn) in enumerate(lay.MEMORY):
        px = x + sgn * 2.6
        tip = 24
        ang = math.radians(tip)
        slide = way((sgn * math.cos(ang) * 9, 0, -math.sin(ang) * 9))
        m[f"ram_{i + 1}"] = [
            op.hinge(2, at((px, 0, -12.0)), y1, sgn * tip, (0.45, 0.55)),
            op.hinge(2, at((px, 0, -12.0)), y1, sgn * (180 - tip), (0.8, 0.97)),
            op.move(2, slide, (0.55, 0.6)),
            op.move(2, (0, 0, -86), (0.6, 0.76)),
        ]
        spot = ((-33, -290, 26), (-143, -290, 26))[i]  # side by side as they sat, so that their ways do not cross
        out = Vector(to((px, -24, -12.0), spot, slide, (0, 0, -86)))
        m[f"ram_{i + 1}"] += [op.move(2, (out.x, out.y, 0), (0.74, 0.94)), op.move(2, (0, 0, out.z), (0.9, 1.0))]
    m["keyboard"] = leave(3, (0, 20, -4), (-322, 34, 232), (n(z1, 92), 0.45))
    m["panel_palmrest"] = leave(4, (0, -65, -1), (-322, -118, 176), (n(z1, 46), 0.4))
    m["io_card"] = leave(5, (116, -52, -10), (150, -196, 16), (n(z1, 40), 0.3), ((0, -120, 0), 0.25), span=(0.0, 0.62))
    m["wireless"] = leave(
        5, (62, -68, -12), (40, -286, 10), (n(x1, 9), 0.15), (n(z1, 40), 0.25), ((0, -110, 0), 0.2), span=(0.38, 0.95)
    )
    m["speaker"] = leave(5, (59, -91, -7), (110, -272, 10), (n(z1, 36), 0.3), ((0, -80, 0), 0.2), span=(0.15, 0.7))
    m["backup_battery"] = leave(
        5, (-47, -30, -8), (162, -292, 10), (n(z1, 44), 0.3), ((0, -130, 0), 0.25), span=(0.35, 1.0)
    )
    m["panel_lid"] = [op.move(6, (0, 0, 74), (0, 0.6)), op.move(6, (0, 26, 0), (0.5, 1))]
    m["panel_frame"] = leave(7, (0, 40, -1), (-386, -250, 128), (n(z1, 64), 0.35), span=(0.0, 0.75))
    m["shield"] = leave(7, (-40, 20, -7), (250, -124, 176), (n(z1, 46), 0.4), span=(0.25, 1.0))
    m["cage"] = leave(8, (-111, -67, -6), (408, -150, 150), (n(z1, 60), 0.35), span=(0.0, 0.8))
    rise = Vector(n(z1, 48))
    m["mainboard"] = [op.move(8, tuple(rise), (0.15, 0.6))]
    go = Vector(to((-54, -18, -9), (262, 8, 236), rise))
    m["mainboard"] += [op.move(8, (go.x, go.y, 0), (0.5, 0.95)), op.move(8, (0, 0, go.z), (0.7, 1.0))]
    m["mainboard"].append(op.hinge(9, at((-54, -18, -9)), y1, 180, (0, 0.45)))
    # after that turn the board's own up is down and its left is right
    m["heatsink"] = [
        op.move(9, n(z1, -46), (0.5, 0.7)),
        op.move(9, (-100, 0, 0), (0.65, 0.95)),
        op.move(9, (0, -4, 34), (0.8, 1.0)),
    ]
    m["fan"] = [
        op.move(9, n(z1, 24), (0.8, 0.88)),
        op.move(9, n(y1, -162), (0.86, 1.0)),
        op.move(9, n(z1, -16), (0.96, 1.0)),
    ]
    front, along = way((0, -1, 0), up), way((0, 0, 1), up)
    m["panel_bezel"] = [op.move(10, n(front, 90), (0, 0.3)), op.move(10, (-326, 0, 0), (0.25, 0.8))]
    m["lcd"] = [op.move(10, n(front, 44), (0.2, 0.42)), op.move(10, (326, 0, 0), (0.42, 1.0))]
    for name, dx, dz, a0 in (("inverter", 0, -34, 0.45), ("bluetooth", 0, -34, 0.5)):
        m[name] = [op.move(10, n(front, 34), (a0, a0 + 0.2)), op.move(10, n(along, dz), (a0 + 0.2, 0.95))]
    m["antennas"] = [op.move(10, n(front, 24), (0.45, 0.65)), op.move(10, n(along, 40), (0.65, 1.0))]
    m["hinges"] = [op.move(10, n(front, 12), (0.75, 0.85)), op.move(10, n(along, -66), (0.82, 1.0))]

    parents = {"ic_cpu": "mainboard", "heatsink": "mainboard", "fan": "heatsink", "screen": "lcd"}
    parents |= {k: "panel_lid" for k in ("panel_bezel", "lcd", "inverter", "bluetooth", "antennas", "hinges")}
    ao = {"base": (1024, 1024), "keyboard": (1024, 512), "panel_lid": (1024, 1024), "panel_bezel": (1024, 512), "battery": (512, 512), "panel_palmrest": (512, 512), "mainboard": (1024, 1024), "panel_frame": (512, 256), "io_card": (256, 256),
          "cage": (256, 256), "heatsink": (512, 512), "fan": (256, 256), "lcd": (512, 256), "shield": (256, 256), "panel_memory": (256, 256)}  # fmt: skip
    parts = [
        op.Part(
            k,
            NOTES[k][0],
            q,
            m.get(k, []),
            parents.get(k),
            ao.get(k),
            note=NOTES[k][1],
            planar=("key",) if k == "keyboard" else (),
        )
        for k, q in obs.items()
    ]
    return {
        "parts": parts,
        "steps": STEPS,
        "replaces": ["base", "lid", "keyboard", "battery"],
        "cables": [],
        "motions": [op.move(1, (0, 0, LIFT), (0, 0.42))],
        "at": (0, 0, 0),
    }
