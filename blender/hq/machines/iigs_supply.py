"""Board of the Apple IIGS power supply (Astec), with its wires up to the bushing in the side of the box.

Places: `V/internals/virtalahde-piirilevy`, turned into millimetres by iigs_layout.psu. ESTIMATE: heights of the parts.
"""

import geo
from machines import iigs_layout as lay
from machines.iigs_boards import Kit, printed

try:
    from mathutils import Matrix
except ImportError:
    Matrix = None

GROMMET, X_SIDE = (-39.0, 177.0, 87.0), lay.PSU[1]


def supply_board(m, arts, z):
    x0, x1, y0, y1 = -122.5, -40.5, 62.0, 331.0
    out = [
        (x0, y0),
        (x1 - 12, y0),
        (x1 - 12, y0 + 6),
        (x1 - 3, y0 + 6),
        (x1 - 3, y0 + 11),
        (x1, y0 + 11),
        (x1, y1),
        (x0, y1),
    ]
    slab = printed(
        "bits_psub",
        out,
        z - 1.6,
        z,
        m,
        arts,
        ("psub", "psub_b"),
        (x0, y0, x1, y1),
        "phenoledge",
        [geo.rrect(4.4, 4.4, 2.19, 3, *lay.psu(510, 885))],
    )
    k = Kit(arts)

    def on(px, py, rz=0.0):
        """Turned so that the part's x runs along the photo's x, to the front of the machine."""
        return k.at(*lay.psu(px, py), z, -90 + rz)

    for px, py, d, h, col in lay.PSU_CANS:
        on(px, py).elco(d, h, "cap" if col == "black" else col, 0.4)
    for i, (px, py) in enumerate(lay.PSU_RES):
        on(px, py, 90).axial(6.0, 1.2, 10.4, "resistor", ("r1", "r2", "r3")[i % 3], n=8)
    for px, py in lay.PSU_FLAT:
        on(px, py).axial(6.0, 1.3, 11.0, "resistor", "r3" if px == 425 else "r1", n=8)
    for px, py in lay.PSU_DIODES:
        on(px, py, 90).axial(5.2, 1.4, 11.0, "greydark", n=8)
    # mains side: choke, bridge capacitor, fuse
    on(170, 440).box(21, 21, 3, "lamin", z=0.2)
    for y in (-8.6, 8.6):
        k.box(21, 3.6, 17, "lamin", y=y, z=0.2)
    for w, h in ((15, 1.2), (13, 0)):
        k.box(w, 13.0, 13.0 - h, "amber" if h else "black", z=3)
    for y in (-6.2, 0, 6.2):
        k.box(15.6, 1.2, 14.6, "tape", y=y, z=2.4)
    on(77, 455).box(3.6, 11, 11, "redfilm", z=0.8, taper=0.6)
    on(105, 712).box(14.5, 5.2, 10.5, "bluecap", z=1.0, taper=0.8)
    on(215, 750).tube([(2.0, 1.4), (4.0, 2.2), (4.0, 3.6), (2.0, 4.4)], "phenlug", "z", 14)
    on(127, 812).box(25, 8, 1.4, "black", z=0.1)
    for s in (-1, 1):
        k.box(3.0, 7.2, 6.4, "tin", x=s * 10.6, z=1.4)
    on(127, 812)
    k.m = k.m @ Matrix.Translation((0, 0, 5.0))
    k.tube(
        [(3.0, -13), (3.0, -8.0), (2.6, -7.9, "glassfuse"), (2.6, 7.9), (3.0, 8.0, "tin"), (3.0, 13)], "tin", "x", 14
    )
    on(403, 806).box(5.6, 15.6, 13, "greydark", z=0.6, taper=0.3)
    on(535, 432).box(6.6, 5.0, 7.6, "greencap", z=0.8, taper=0.6)
    on(640, 575).tube([(1.6, 1.6), (3.0, 2.6), (3.0, 4.4), (1.6, 5.4)], "greencap", "z", 12)
    on(1330, 735).tube([(1.6, 1.6), (3.0, 2.6), (3.0, 4.4), (1.6, 5.4)], "greencap", "z", 12)
    on(800, 795).box(26, 10, 9.6, "white", z=0.6)
    k.quad([(-13, -5.02, 0.9), (13, -5.02, 0.9), (13, -5.02, 9.9), (-13, -5.02, 9.9)], "cement")
    k.label("cement", 26, 10, z=10.22)
    for px in (1127, 1760):
        on(px, 822).box(4.2, 13.4, 11, "white", z=0.6)
        k.quad([(-2.12, 6.5, 2.6), (-2.12, -6.5, 2.6), (-2.12, -6.5, 9.0), (-2.12, 6.5, 9.0)], "film")
    on(1052, 845).box(3.6, 11.5, 9.6, "redfilm", z=0.8, taper=0.6)
    # transformer with its amber tape, and the small one in front of it
    on(915, 455).box(42, 36, 8, "lamin", z=0.4)
    for s in (-1, 1):
        k.box(7.4, 36, 30, "lamin", x=s * 17.3, z=0.4)
        k.box(26, 3.4, 31.6, "amber", y=s * 17.0, z=1.6)
    k.box(26.4, 31, 27, "tape", z=5.0, taper=0.6)
    k.box(11, 30.4, 0.7, "copperfoil", z=32.0)
    on(975, 740).box(20, 12, 7, "amber", z=0.6)
    k.box(14, 8.4, 4.0, "copperfoil", z=7.6, taper=0.4)
    # heat sinks: fins of the first, the tall plate of the second
    on(465, 335).box(36, 1.8, 24, "tin", y=-7.4, z=1)
    k.box(38, 15, 1.8, "tin", z=24.2)
    for i in range(6):
        k.box(4.2, 1.8, 8.4, "tin", x=-15.6 + 6.3 * i, y=-8.2, z=15.6)
    k.box(2.0, 15, 25, "tin", x=19.6, z=0.8)
    k.box(5, 11, 16, "chip", x=23.4, z=4)
    on(1245, 520).box(2.0, 56, 40, "tin", z=0.6)
    for i in range(5):
        k.box(8.6, 4.4, 1.8, "tin", x=5.0, y=-26.6 + 8.6 * i, z=30.0)
    k.box(4.8, 10.4, 15.6, "chip", x=-3.6, y=16, z=6)
    k.box(26, 2.0, 38, "tin", x=-12, y=27, z=2)
    on(1690, 470).box(3, 24, 21, "steelgrey", z=0.8)
    k.box(12, 1.6, 21, "steelgrey", x=-6, y=-12, z=0.8)
    k.box(12, 1.6, 21, "steelgrey", x=-6, y=12, z=0.8)
    k.box(4.8, 10.4, 15, "chip", x=-4.2, z=3)
    for px, py in ((1348, 818), (1565, 830), (1790, 490)):
        on(px, py).box(4.6, 3.8, 5.0, "black", z=2.0, taper=0.2)
    # output wires, from their pads to the bushing in the side of the case
    gx, gy, gz = GROMMET
    ends = ((1470, 455), (1530, 470), (1590, 455), (1650, 470), (1620, 500), (1560, 505), (1500, 500))
    for (px, py), c in zip(ends, ("wblack", "wblack", "wblack", "fuse", "wyellow", "wgreen", "bluecap"), strict=True):
        x, y = lay.psu(px, py)
        k.at().wire(
            [
                (x, y, z),
                (x, y, z + 14),
                (x + 1, y + 6, z + 24),
                (gx - 14, gy - 16, gz - 4),
                (gx - 4, gy - 2, gz),
                (gx, gy, gz),
            ],
            0.95,
            c,
            6,
        )
    k.at(X_SIDE, gy, gz).tube(
        [(4.4, -3.2), (4.4, -1.0), (6.4, -0.9), (6.4, 1.4), (5.4, 2.4), (3.6, 2.6)], "black", "x", 14
    )  # bushing
    return [slab, k.make("bits_supply", m["inside"])]
