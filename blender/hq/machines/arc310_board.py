"""Main board of the Archimedes 310 with its chips, the ROM carrier and the two-way expansion backplane.

Places come from arc310_layout.py, prints from arc310_inart.py. ESTIMATES: heights of the small parts, everything on the
solder sides, height of the ROM carrier above the board.
"""

import math

import geo
from machines import arc310_inart as inart
from machines import arc310_layout as lay
from machines import iigs_boards
from machines.iigs_boards import printed, rect

Z = lay.BZ


class Kit(iigs_boards.Kit):
    """The IIGS kit on this board: `on` takes pixels of its own photo."""

    def on(self, p, z=Z, rz=0.0):
        return self.at(*lay.mm(*p), z, rz)

    def tray(self, w, d, h, wall, col, floor=1.4, x=0, y=0, z=0):
        """Open box of four walls round a floor."""
        self.box(w - 2 * wall, d - 2 * wall, floor, col, x, y, z)
        for s in (-1, 1):
            self.box(wall, d, h, col, x + s * (w - wall) / 2, y, z)
            self.box(w - 2 * wall, wall, h, col, x, y + s * (d - wall) / 2, z)

    def spot(self, r, x, y, z, col="hole", n=8, axis="z", sign=1):
        """Flat disc just over a surface: a hole, a rivet, a pad."""
        pts = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]
        out = [{"z": (x + a, y + b, z), "x": (x, y + a, z + b), "y": (x + b, y, z + a)}[axis] for a, b in pts]
        k = self._add(out)
        self.poly([k + i for i in (range(n) if sign > 0 else reversed(range(n)))], col)

    def carrier_socket(self, outer, side, n):
        """Socket of a square chip: thick walls with a contact slot for every lead."""
        self.tray(outer, outer, 5.4, (outer - side - 0.8) / 2, "socket")
        e = side / 2 + 1.1
        for i in range(n):
            q = (i - (n - 1) / 2) * 1.27
            for s in (-1, 1):
                self.label_flat("tin", 0.6, 1.5, q, s * e, 5.43)
                self.label_flat("tin", 1.5, 0.6, s * e, q, 5.43)

    def lens(self, r, th, col, n=9):
        """Small ceramic capacitor standing on its edge."""
        self.tube([(r * 0.45, -th / 2), (r, -th / 5), (r, th / 5), (r * 0.45, th / 2)], col, "y", n)

    def transistor(self, z=2.4, r=2.5, h=4.8):
        """TO-92 on three legs: round, with one flat side."""
        a = [math.radians(-40 + 260 * i / 9) for i in range(10)]
        n = self._add([(r * math.cos(q), r * math.sin(q), v) for v in (z, z + h) for q in a])
        for i in range(10):
            j = (i + 1) % 10
            self.poly([n + i, n + j, n + 10 + j, n + 10 + i], "transistor")
        self.poly([n + 10 + i for i in range(10)], "transistor")
        self.poly([n + i for i in reversed(range(10))], "transistor")
        for s in (-1, 0, 1):
            self.box(0.5, 0.5, z + 0.2, "tin", x=s * 1.27)

    def crystal(self, p, turn):
        """Tin can lying flat, held by a wire with a blob of solder."""
        self.on(p, rz=turn).box(12.8, 10.6, 3.9, "can", z=0.4, taper=0.6)
        self.wire([(0, -5.8, 0), (0, -5.5, 4.5), (0, 5.5, 4.5), (0, 5.8, 0)], 0.3)
        self.tube([(1.9, 4.2), (1.5, 4.8), (0.6, 5.2)], "solder", "z", 10)


def ic(n):
    _, _, c, _, _, rows = lay.DIPS[n]
    return f"ic:{'/'.join(rows)}:{c}"


def chips(m, arts):
    """The chips that are parts of their own: {part: [objects]}."""
    out = {}
    for part, n in (("ic_arm", "IC43"), ("ic_memc", "IC45"), ("ic_vidc", "IC17"), ("ic_ioc", "IC21")):
        px, py, side, c, *_ = lay.SET[n]
        k = Kit(arts).on((px, py))
        k.square(side, c, c, "sq:" + n, 1.6)
        out[part] = [k.make("bits_" + part, m["inside"])]
    out["rom"] = rom(m, arts)
    return out


def rom(m, arts):
    x0, y0, x1, y1 = inart.carrier_span()
    z = 20.0
    slab = printed(
        "bits_carrier",
        [(x0, y0), (x1, y0), (x1, y1), (x0, y1)],
        z,
        z + 1.6,
        m,
        arts,
        ("carrier", "carrier_b"),
        (x0, y0, x1, y1),
        "bpedge",
    )
    k = Kit(arts)
    for i, p in enumerate(lay.ROMS):
        k.on(p, z + 1.6).dip(32, 15.24, f"rom{i + 1}", True)
        for j in range(16):  # long pins into the sockets of the main board
            for s in (-1, 1):
                k.box(0.5, 0.5, 6.4, "tin", s * 7.62, (j - 7.5) * 2.54, -7.9)
    for px in (1335, 1425, 1555):  # links beside the ROMs
        k.on((px, 868), z + 1.6).box(5.0, 2.5, 6.0, "red", taper=0.3)
    for i in range(3):  # the three leads to the board end in black sleeves
        k.on((1240 + 26 * i, 862), z + 1.6).box(7.0, 2.2, 2.6, "black", z=0.6)
    a, b = lay.mm(1240, 900), lay.mm(1600, 1000)
    for i, c in enumerate(("wyellow", "wgreen", "wwhite")):
        o = 1.5 * i
        k.at().wire(
            [
                (a[0] + 2, a[1] - 2.6 * i, 23.4),
                (a[0] - 6, a[1] - 2.6 * i, 24.5),
                (a[0] - 12 - o, a[1] - 9 - o, 22),
                (b[0] - o, b[1] + 12 - o, 18),
                (b[0] - o, b[1] - o, 13.4),
            ],
            0.6,
            c,
            6,
        )
    return [slab, k.make("bits_rom", m["inside"])]


def main_board(m, arts):
    x0, y0, x1, y1 = lay.X0, lay.Y0, lay.X1, lay.Y1
    out = [
        (x0, y0),
        (-3.0, y0),
        (-3.0, y0 + 4),
        (3.0, y0 + 4),
        (3.0, y0),
        (x1 - 9, y0),
        (x1 - 9, y0 + 7),
        (x1, y0 + 7),
        (x1, y1 - 8),
        (x1 - 2, y1 - 8),
        (x1 - 2, y1),
        (x0, y1),
    ]
    holes = [geo.rrect(4.4, 4.4, 2.19, 3, *lay.mm(*p)) for p in lay.HOLES]
    slab = printed(
        "bits_board", out, Z - lay.THICK, Z, m, arts, ("board", "board_b"), (x0, y0, x1, y1), "pcbedge", holes
    )
    k = Kit(arts)
    for n, (px, py, c, row, turned, _) in lay.DIPS.items():
        k.on((px, py), rz=turned).dip(c, row, ic(n), n in lay.SOCKETED)
    for py in lay.RAM_PY:
        k.on((lay.RAM_REAR, py)).dip(18, 7.62, f"ic:{lay.RAM_TEXT[0]}:18", True)
    for p in lay.ROMS:
        k.on(p).socket(32, 15.24)
    for px, py, side, c, outer, _ in lay.SET.values():
        k.on((px, py)).carrier_socket(outer, side, c)
    passive(k)
    plugs(k)
    rear(k)
    solder_points(k)
    return [slab, k.make("bits_main", m["inside"])]


def passive(k):
    for x, y, across, kind in inart.resistors():
        k.at(x, y, Z, 0 if across else 90).axial(6.2, 1.15, 10.2, "resistor", "r_" + kind, n=7)
    for px, py, along in lay.CAPS:
        k.on((px, py), rz=90 if along else 0).axial(4.4, 1.35, 7.6, "orange", "r_cap", n=7)
    for px, py, turn, col in lay.DISCS:
        k.on((px, py), Z + 4.0, turn).lens(2.6, 2.0, col)
        k.on((px, py), rz=turn)
        for s in (-1, 1):
            k.wire([(s * 1.6, 0, -0.2), (s * 1.4, 0, 2.0)], 0.3)
    for i, (px, py) in enumerate(lay.BLUE_FRONT):
        k.on((px, py)).box(3.6, 2.0, 4.6, "orange" if i % 2 else "bluecap", z=1.0, taper=0.5)
    for px, py, d in lay.TANT:
        r = d / 2
        k.on((px, py)).tube(
            [(r * 0.4, 1.6), (r * 0.9, 2.8), (r, 4.2), (r * 0.85, 6.4), (r * 0.4, 7.6)], "orange", "z", 12
        )
        for s in (-1, 1):
            k.wire([(s * 1.27, 0, -0.2), (s * 1.0, 0, 2.6)], 0.3)
    for px, py, col in lay.FILMS:
        k.on((px, py)).box(7.6, 2.8, 7.4, col, z=0.8, taper=0.4)
    for px, py, turn in lay.TO92:
        k.on((px, py), rz=turn).transistor()
    k.crystal((460, 1800), 90)  # XL1
    k.crystal((840, 1648), 0)  # XL2
    k.on((770, 2225), Z + 1.9).tube([(1.0, -3.9), (1.6, -3.4), (1.6, 3.2), (1.2, 3.6)], "can", "y", 12)  # XL3
    for s in (-1, 1):
        k.wire([(s * 0.5, 3.4, 0), (s * 0.6, 5.4, -0.4), (s * 0.6, 6.0, -2.0)], 0.25)
    k.wire([(-2.0, -2.2, -1.9), (-1.75, -2.2, 0.6), (0, -2.2, 1.85), (1.75, -2.2, 0.6), (2.0, -2.2, -1.9)], 0.28)
    k.on(lay.BLUE_AXIAL).axial(8.4, 1.7, 12.4, "bluecap", n=9)
    k.on(lay.SLIP[:2]).box(*lay.SLIP[2:], 0.12, "paper")
    for px in (880, 930):
        k.on((px, 2280)).axial(5.0, 1.3, 14.0, "redglass", "r_diode", n=8)
    k.on((1060, 2275)).box(8.4, 11.0, 0.3, "green", z=0.0)
    k.on((2685, 2045)).axial(15.0, 3.9, 21.0, "bluesleeve", n=12)  # C at the front left, on its side
    k.on((3010, 2045)).can(9.6, 12.0, "cap")
    k.label("cantop", 6.0, 6.0, z=12.45)


def plugs(k):
    k.on(lay.SK7).box(94.0, 10.6, 4.4, "cream")  # expansion bus, a card stands here in the A305
    k.box(84.4, 8.8, 9.9, "cream", top="din")
    for s in (-1, 1):
        k.box(7.0, 9.0, 7.4, "cream", x=s * 43.4)
        k.spot(1.5, s * 44.8, 0, 7.44)
    k.on(lay.SK11).tray(50.0, 9.0, 9.2, 1.2, "black")
    for x, y in inart.grid(0, 0, 17, 2, turned=1):
        k.box(0.64, 0.64, 7.2, "gold", x, y, 1.0)
    k.on(lay.SK5).box(2.6, 43.4, 8.4, "black")
    for i in range(17):
        k.spot(0.45, 0, (i - 8) * 2.54, 8.43, "contact", 4)
    k.on(lay.SK6).box(8.6, 12.7, 8.4, "black", taper=0.3)
    k.on((405, 45)).tray(9.0, 16.0, 9.0, 1.0, "black")
    k.pins(5, 2.54, "gold", 7.6, (-1.27, 1.27), 0.8)
    for px in lay.PL3[0]:  # PL3: two links on their pins, the rest is bare pads
        k.on((px, lay.PL3[2])).box(5.2, 2.5, 8.2, "black", z=0.2, taper=0.2)
    k.on((1255, 1035)).box(2.6, 7.8, 5.2, "brown")
    for px, py, *_, n in lay.TAGS:  # blades for push-on tags
        k.on((px, py), rz=90 if n == "PL8" else 0).box(6.3, 0.8, 8.6, "tin")
    for (px, py), n, col in ((lay.PL9, 6, "brown"), (lay.PL11, 2, "brown"), (lay.PL12, 3, "nylon")):
        k.on((px, py)).box(6.0, n * 2.5 + 0.8, 3.2, col)
        k.box(1.2, n * 2.5 + 0.8, 8.0, col, x=2.6)
        k.pins(n, 2.5, "tin", 7.6)
    for i in range(5):
        k.on((2265 + 25 * i, 2335)).pins(1, 2.54, "tin", 6.0)
    k.on(lay.RP1).box(23.0, 2.4, 5.4, "black", z=0.6)  # resistor pack
    # keyboard socket at the front edge: metal can with a dark face
    k.on((3370, 205)).box(16.4, 13.4, 13.4, "zinc", taper=0.3)
    x, y = lay.mm(3370, 205)
    k.at(x, y - 6.8, Z + 6.0).spot(5.6, 0, 0, 0, "black", 16, "y", -1)
    for i in range(6):
        a = (i - 2.5) * 1.6
        k.spot(0.5, a, -0.05, 2.0 if i % 2 else -2.0, "contact", 5, "y", -1)


def rear(k):
    """Bodies of the rear connectors behind the closed model's shells."""
    for x, w, pins, deep in ((93.8, 18.0, 9, 9.5), (43.6, 16.4, 9, 9.5), (-17.6, 38.0, 25, 14.5)):
        k.at(x, 0, Z)
        k.box(w, deep, 13.6, "black", y=402.0 - deep / 2, z=0.4, taper=0.0)
        for i in range(pins):  # leads bend down to the board
            q = (i - (pins - 1) / 2) * (2.77 if pins > 9 else 1.38) * (0.5 if pins > 9 else 1)
            r = 5.5 if i % 2 else 3.0
            k.wire(
                [
                    (q, 402.4 - deep, 5.0 if i % 2 else 8.0),
                    (q, 402 - deep - r, 5.0 if i % 2 else 8.0),
                    (q, 402 - deep - r - 0.4, -0.2),
                ],
                0.35,
            )
        for s in (-1, 1):  # bright brackets with an eyelet
            k.box(7.4, 11.0, 1.0, "tin", x=s * (w / 2 + 6.4), y=393.0, z=0.05)
            k.spot(1.7, s * (w / 2 + 6.4), 391.5, 1.12, "hole")
            k.box(7.4, 1.0, 13.0, "tin", x=s * (w / 2 + 6.4), y=401.5, z=0.05)
    k.at(139.6, 0, Z).box(14.0, 11.6, 12.6, "black", y=392.6, taper=0.4)
    k.at(121.2, 0, Z).box(1.0, 9.4, 13.0, "tin", x=-6.4, y=393.6)
    k.box(1.0, 9.4, 13.0, "tin", x=6.4, y=393.6)
    k.box(11.6, 1.0, 14.4, "tin", y=390.0)
    k.at(*lay.mm(0, 2235), Z).box(19.0, 13.0, 18.6, "black", y=-7.2, taper=0.5)
    k.spot(6.6, 0, -0.65, 9.4, "greydark", 18, "y", 1)


def solder_points(k):
    """Leads on the solder side: seen from below and from the side."""
    k.at()
    z = Z - lay.THICK - 0.9
    for n in ("IC9", "IC47"):
        px, py, c, row, *_ = lay.DIPS[n]
        for x, y in inart.dip_pins(*lay.mm(px, py), c, row):
            k.box(0.9, 0.9, 0.9, "solder", x, y, z, taper=0.0, floor=True)
    for x, y in [*inart.grid(*lay.mm(*lay.SK7), 32, 3, turned=1), *inart.grid(*lay.mm(*lay.SK11), 17, 2, turned=1)]:
        k.box(0.8, 0.8, 0.9, "solder", x, y, z, floor=True)


# --- backplane -------------------------------------------------------------------------------------------------------------------


def backplane(m, arts):
    """Upright board on a steel bar: two card sockets to the rear, a right-angled plug that sits on SK7."""
    x0, x1, y, z0, z1 = lay.BP
    ob = printed(
        "bits_back",
        [(-x1, z0), (-x0, z0), (-x0, z1), (-x1, z1)],
        0,
        1.6,
        m,
        arts,
        ("back", "back_b"),
        (-x1, z0, -x0, z1),
        "bpedge",
    )
    # drawn lying down, seen from the rear: x -> -x, y -> z, its thickness towards the rear
    for v in ob.data.vertices:
        a, b, c = v.co
        v.co = (-a, y + c, b)
    k = Kit(arts, (0, y + 1.6, 0), ((-1, 0, 0), (0, 0, 1), (0, 1, 0)))
    for z in lay.BP_SOCKETS:
        k.at(-114.1, z).box(94.0, 10.6, 5.0, "cream")
        k.box(84.4, 8.8, 11.4, "cream", top="din")
        for s in (-1, 1):
            k.box(7.0, 9.6, 8.4, "cream", x=s * 43.4)
            k.spot(1.6, s * 44.8, 0, 8.45)
    k.at(-19.5, 67.8, 0, 90).dip(16, 7.62, "bpic")
    k.at(-64.5, 74.0).box(3.0, 5.0, 4.4, "orange", z=1.0, taper=0.6)
    for x, z in ((158.4, 60.8), (45.0, 57.6)):
        k.at(-x, z).screw(2.9, 0, 1.8)
    q = Kit(arts)  # the plug hangs below the edge, in front of the board
    cx, cy = lay.mm(*lay.SK7)
    q.at(cx, cy)
    for s in (-1, 1):
        q.box(94.4, 1.3, 9.6, "cream", y=s * 6.3, z=17.6, floor=True)
        q.box(4.0, 11.4, 9.6, "cream", x=s * 49.2, z=17.6, floor=True)
    q.box(102.4, 13.9, 5.6, "cream", z=27.2, floor=True)
    for i in range(32):
        for j in range(3):
            a, zz = (i - 15.5) * 2.54, 34.4 + (j - 1) * 2.54
            q.wire([(a, (j - 1) * 2.54, 32.6), (a, (j - 1) * 2.54, zz), (a, y - cy + 0.2, zz)], 0.32)
    for x, z, *_ in lay.BP_TAGS:  # blades towards the front
        q.at(x, y - 4.2, z).box(6.3, 8.4, 0.8, "tin", z=-0.4, floor=True)
    for x, z in ((158.4, 60.8), (45.0, 57.6)):  # spacers between bar and board
        q.at(x, y - 2.6, z)
        q.tube([(3.2, -2.5), (3.2, 2.5)], "brown", "y", 10)
    bar = [geo.box("bar", (229, 13, 1.2), (43.5, 219.5, 62.0), m["sheet"], 0)]
    for x, z in ((158.4, 60.8), (45.0, 57.6)):
        bar.append(geo.box("bar", (13, 1.2, 14.0), (x, 225.2, 49.2), m["sheet"], 0))
    for x in (-78.4, 165.2):
        tab = geo.prism("bar", rect(x, 219.5, 15.0, 20.0), "z", 62.0, 63.2, m["sheet"])
        geo.cut(tab, [geo.prism("h", geo.rrect(4.2, 9.0, 2.0, 3, x, 219.5), "z", 60, 65, None)])
        bar.append(tab)
        q.at(x, 219.5, 63.2).screw(3.4, 0, 1.8)
    return [ob, k.make("bits_backplane", m["inside"]), q.make("bits_backplug", m["inside"]), *bar]
