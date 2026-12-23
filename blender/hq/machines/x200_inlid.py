"""Inside the display half of the ThinkPad X200, in the standing frame of x200_lid.py (bezel to -Y, z -105 hinge end to 105 lip).
Panel, side brackets, inverter, Bluetooth card, aerial foils and hinges follow three photos of the display taken apart.
ESTIMATE: the back of the panel and the inside of the rear cover, which no photo shows, and all depths.
"""

import geo

CZ = -0.6  # middle of the picture


def kit(w, y=0.0, back=False):
    """Bench whose x, y are the display's x and height; its z comes out of the screen at depth y (or goes to the rear)."""
    k = w.kit()
    f = 1 if back else -1
    frame = geo.Matrix([[-f, 0, 0, 0], [0, 0, f, y], [0, 1, 0, 0], [0, 0, 0, 1]])
    at = k.at

    def place(*a, **q):
        at(*a, **q)
        k.m = frame @ k.m
        return k

    k.at = place
    return k.at()


def split(shell, w):
    """The closed lid is one piece: saw it into the bezel and the rear cover and hollow the cover."""
    c = w.c
    cover, bezel = geo.part(shell, geo.box("c", (320, 20, 240), (0, 2.6 - 10, -120), None, 0), c["black"])
    room = geo.loft("c", [geo.xz(geo.rrect(b, h, r, 3), y) for b, h, r, y in ((290.6, 205.6, 3, -2), (290.6, 205.6, 3, 7.4), (285.0, 200.0, 2, 9.3))], None)  # fmt: skip
    geo.cut(cover, [room], c["magdark"])
    bezel.name, cover.name = "bezel", "lidshell"
    return cover, bezel


def cover_ribs(w):
    """Ribs and screw posts of the rear cover. ESTIMATE."""
    k = kit(w, 9.3)
    for x in (-141, 141):
        for z in (-60, 0, 60):
            k.at(x, z, 0).tube([(2.4, 0), (2.4, 5.6), (1.0, 5.7)], "blackp", "z", 10)
    for z in (-93, 96.5):
        k.at(0, z, 0).box(262, 1.0, 2.0, "magdark")
    return k.make("bits_ribs", w.m)


def panel(w, edge):
    """Flat panel in its steel frame, with the brackets that hold it to the hinges; `edge` is the dark border of the glass."""
    k = kit(w, 7.4)
    h = 7.4 - 2.75
    for x, z, a, b in (
        (0, CZ + 86.4, 276, 5.6),
        (0, CZ - 86.9, 276, 6.6),
        (-134.6, CZ, 6.8, 168),
        (134.6, CZ, 6.8, 168),
    ):
        k.at(x, z, 0).box(a, b, h, "steel", taper=0.2)
    k.at(0, CZ, 0).box(264, 168, 3.6, "lcdgrey")
    for x in (-139.6, 139.6):  # bracket and its screws, from the side
        k.at(x, -6, -0.2).box(1.6, 176, 4.4, "steel", floor=True)
        for z in (-76, -4, 66):
            k.at(x - 0.6 * (1 if x > 0 else -1), z, 4.2).box(5.6, 7.0, 0.4, "steel")
            k.at(x - 0.6 * (1 if x > 0 else -1), z, 4.6).screw(1.7, 0, 0.4)
    # lead to the system board along the lower edge
    k.at(-20, -91.6, 0.2).box(120, 3.6, 0.5, "orange")
    k.at(-58.4, -96.0, 0.2).box(17, 9, 0.5, "black")
    k.at(18.0, -91.5, 0.8).label("flextag", 22, 3.4)
    b = kit(w, 7.4, True)
    b.at(0, CZ, 0).label("lcdback", 274, 176, z=0.02)
    return [edge, k.make("bits_lcd", w.m), b.make("bits_lcdback", w.m)]


def inverter(w):
    """Inverter for the lamp behind the panel: a narrow board under the picture, with its wound transformer."""
    k = kit(w, 8.4)
    k.at(74, -96.2, 0).box(98, 9.0, 1.0, "cardgreen", top="inverter")
    k.box(17, 7.6, 3.4, "tape", x=-12, z=1.0, taper=0.3)
    k.box(9, 7.7, 3.5, "orange", x=-12, z=1.0, taper=0.3)
    k.box(6, 6, 3.0, "white", x=45, z=1.0)
    k.box(6, 5, 2.4, "white", x=-45, z=1.0)
    k.box(5, 5, 1.6, "chip", x=8, z=1.0)
    k.box(4, 3, 1.4, "tant", x=22, z=1.0)
    k.at(0, 0, 0)
    for i, col in enumerate(("wwhite", "wblue")):
        k.wire([(119, -96 + i, 3), (128, -95 + i, 3), (132, -92 + i, 3)], 0.6, col, 5)
    return [k.make("bits_inverter", w.m)]


def bluetooth(w):
    k = kit(w, 8.4)
    k.at(-104, -96.2, 0).box(38, 9.6, 1.0, "teal", top="bt")
    k.box(10, 8, 1.6, "steel", x=-8, z=1.0)
    k.box(6, 5, 2.4, "white", x=14, z=1.0)
    return [k.make("bits_bt", w.m)]


def antennas(w):
    """Three aerial foils along the upper edge and one at each side, with their leads down to the hinges."""
    k = kit(w, 8.9)
    for x, b, foil in ((-96, 62, "alu"), (0, 48, "alu"), (96, 62, "alu")):
        k.at(x, 94.6, 0).box(b, 7.0, 0.5, "black")
        k.box(b * 0.62, 5.0, 0.3, foil, z=0.5)
        k.label("anttag", min(30, b * 0.5), 4.2, z=0.83)
    k.at(0, 0, 0)
    for s, cols in ((-1, ("wgrey", "wblack")), (1, ("wgrey", "wblue"))):
        for i, col in enumerate(cols):
            x = s * (142.6 + 0.9 * i)
            k.wire([(s * (70 - 40 * i), 91.0 - i, 0.8), (s * 128, 90.4 - i, 0.8), (x, 84, 0.8), (x, 20, 0.8), (x, -88, 0.8), (s * (136 - i), -92.5, 0.8)], 0.5, col, 5)  # fmt: skip
    return [k.make("bits_antennas", w.m)]


def hinge_arms(w):
    """Steel arms of the hinges, screwed to the side brackets; the knuckles are the closed machine's own."""
    k = kit(w, 7.6)
    for s, x in ((-1, -128.5), (1, 130.0)):
        k.at(x, -98.4, 0.2).tube([(2.3, -6.0), (2.3, 6.0)], "steel", "x", 14)
        k.at(x + s * 6.6, -91.0, 0.2).box(12.0, 4.0, 1.2, "steel")
        k.at(x + s * 3.0, -95.4, 0.2).box(7.0, 9.6, 1.2, "steel")
        k.at(x + s * 13.0, -71.0, -0.8).box(1.2, 42.0, 5.6, "steel", floor=True)
        for z in (-82, -58):
            k.at(x + s * 11.4, z, 1.0).box(3.6, 6.0, 0.8, "steel")
            k.screw(1.6, 0.8, 0.4)
    return [k.make("bits_arms", w.m)]


__all__ = ["antennas", "bluetooth", "cover_ribs", "hinge_arms", "inverter", "panel", "split"]
