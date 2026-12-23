"""Philips NMS 8250: the wires inside. The loom lies where the photographs show it, round the front end of the partition and
back along it; every wire keeps to one part, so nothing stretches when the machine comes apart. ESTIMATED: which pin each
wire goes to, and the leads of the two switch boards."""

import bits
from machines import nms8250_layout as lay

ZB, ZV = lay.ZB, lay.ZV


class Kit(bits.Kit):
    """bits.Kit with simpler leads, resistors and soldered chips: three boards full of them are in the picture at once."""

    def wire(self, pts, r=0.35, col="pin", n=4):
        super().wire(pts, r, col, 3 if r <= 0.32 else n)  # hair-thin leads need no more

    def soldered(self, pins, wide, label):
        """Chip that never leaves its board: the body of `dip` with simpler legs."""
        super().dip(pins, wide, label)
        del self.v[-10 * pins :], self.f[-4 * pins :], self.t[-4 * pins :]
        self.legs(pins, wide)

    def legs(self, pins, wide, foot=-0.2):
        """Legs of a chip that stays soldered in: shoulder, broad part and tip."""
        z, a = 2.17, wide / 2 - 0.75
        for s in (-1, 1):
            b = s * (wide / 2 + 0.25)
            for i in range(pins // 2):
                y = (i - (pins / 2 - 1) / 2) * 2.54
                n = self._add(
                    [
                        (s * a, y - 0.7, z),
                        (s * a, y + 0.7, z),
                        (b, y + 0.7, z),
                        (b, y - 0.7, z),
                        (b, y + 0.28, foot),
                        (b, y - 0.28, foot),
                    ]
                )
                self.poly([n, n + 3, n + 2, n + 1][:: 1 if s > 0 else -1], "pin")
                self.poly([n + 3, n + 5, n + 4, n + 2][:: 1 if s > 0 else -1], "pin")

    def axial(self, length, r, span, col="resistor", strip=None, z=None, n=6):
        return super().axial(length, r, span, col, strip, z, n)


def smooth(pts, per=5):
    """Even curve through the points (Catmull-Rom)."""
    v = [bits.Vector(p) for p in pts]
    v = [v[0] * 2 - v[1], *v, v[-1] * 2 - v[-2]]
    out = []
    for a, b, c, d in zip(v, v[1:], v[2:], v[3:], strict=False):
        for i in range(per):
            t = i / per
            out.append(
                0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3)
            )
    return [*out, v[-2]]


def wire(k, pts, r, col, n=5, per=5):
    k.at()
    k.wire(smooth(pts, per), r, col, n)


def place(plug):
    n, p, x, y, c, pitch, along = plug
    return (*lay.PAGE[p](x, y), c, pitch, along)


def pick(name):
    return place(next(q for q in lay.PLUGS + lay.V_PLUGS if q[0] == name))


def shell(k, name, z):
    """The cable's half of a wire connector, pushed on its header."""
    x, y, c, pitch, along = pick(name)
    k.at(x, y, z, 0 if along else 90)
    k.box(c * pitch + 1.2, 4.6, 9.4, "nylon", y=0.6, z=1.9, floor=True)
    return [
        (x + (i - (c - 1) / 2) * pitch * along, y + (i - (c - 1) / 2) * pitch * (not along), z + 11) for i in range(c)
    ]


def housing(k, name):
    """The cable's half of a connector of the power supply."""
    _, x, y, n, pitch, along = next(q for q in lay.P_PLUGS if q[0] == name)
    k.at(*lay.E(x, y), lay.ZP, 0 if along else 90)
    k.box(n * pitch - 1, 6.0, 11, "nylon", z=4.05, floor=True, taper=0.3)


def switch_leads(m, uv):
    """Leads of the mains switch: they stay with the supply board and slip off the switch behind the front."""
    k = Kit(uv)
    housing(k, "PO")
    x, y = lay.E(*lay.P_PLUGS[4][1:3])
    for i, col in enumerate(("wblue", "brown")):
        wire(k, [(-166.6 + i * 10, 34, 20), (-170 + i * 5, 39, 29), (-182.6, 52, 30 + i * 2.6), (-183, 120, 32 + i * 2.6), (-182.6, 184, 31 + i * 2.6), (x - 6, y - 4 + i * 6, 33), (x, y - 4 + i * 6, lay.ZP + 14.5)],
             1.1, col, 5, 3)  # fmt: skip
    return [k.make("bits_switchleads", m["bits"], 60)]


def transformer_plugs(m, uv):
    k = Kit(uv)
    for n in ("PA", "PB"):
        housing(k, n)
    return [k.make("bits_trafoplugs", m["bits"], 60)]


def screen_leads(m, uv):
    """The red and white pair on AA and the long pink and white one on AB, across the analog board to its front left corner.
    ESTIMATED: where they end; here in two small plugs in front of the shelf."""
    k = Kit(uv)
    runs = (
        ("AA", ("red", "white"), [(-4, 204, 60), (-22, 203, 57), (-40, 197, 55), (-55, 186, 50)], -61),
        ("AB", ("pink", "white"), [(90, 322, 66), (79, 300, 70), (68, 270, 70), (50, 246, 68), (24, 220, 64), (0, 200, 58), (-24, 188, 53), (-44, 183, 48)], -53),
    )  # fmt: skip
    for name, cols, mid, end in runs:
        x, y, c, pitch, _ = pick(name)
        k.at(x, y, ZV).box(c * pitch + 1.2, 4.6, 9.4, "nylon", y=0.6, z=1.9, floor=True)
        k.at(end, 177, 24).box(6.2, 4.6, 9.4, "nylon", floor=True)
        for i, col in enumerate(cols):
            s = (i - 0.5) * 1.5
            wire(k, [(x + (i - 0.5) * pitch, y, ZV + 11), *((a - s * 0.7, b + s, z) for a, b, z in mid), (end + s, 178, 41), (end + s * 1.6, 177, 33)],
                 0.75, col, 5, 4)  # fmt: skip
    return [k.make("bits_screenleads", m["bits"], 60)]


def drive_power(m, uv):
    """The drive's power lead. It is plugged into the main board under the analog unit and stays there; the drive pulls out
    of its other end."""
    k = Kit(uv)
    for i in range(5):  # open on top, so the four pins show between its ribs
        k.at(42.2 + (i - 2) * 2.5, 154.6, 39.4).box(1.1, 5.2, 5.4, "nylon", floor=True)
    k.at(42.2, 154.6, 39.4).box(11, 5.2, 1.0, "nylon", floor=True)
    for i, q in enumerate(shell(k, "MQ", ZB)):
        x = 42.2 + (i - 1.5) * 2.5
        wire(k, [(x, 157, 41.6), (x - 1.6, 163, 41.6), (x - 7, 170, 39.6), (x - 11, 182, 28 + i % 2), (22 + i * 1.6, 204, 25.6), (0 + i * 1.6, 240, 26), (-11 + i * 1.6, 268, 26), (-26, 285 + i * 1.6, 27), (q[0] + 4, q[1], 28), q],
             0.7, ("red", "white")[i % 2], 5, 3)  # fmt: skip
    return [k.make("bits_drivepower", m["bits"], 60)]


def cartridge_ribbon(m, uv):
    """Fifty way ribbon from W601 on the top edge of the cartridge board, down its inner side and flat onto the main board."""
    k = Kit(uv)
    hx, hy = lay.PAGE["B"](*lay.HEADERS[0][2:4])
    way = smooth(
        [
            (153.4, 0, 61),
            (152.4, 0, 65.6),
            (148.4, 0, 67.6),
            (144.6, 0, 62),
            (143.2, 0, 50),
            (142.8, 0, 36),
            (140.6, 0, 27.4),
            (136.4, 0, 25.4),
            (hx - 1.5, 0, 25.0),
        ],
        2,
    )
    k.at()
    for i in range(50):
        y = hy + (i - 24.5) * 1.27
        ids = [k._add([(p.x, y - 0.58, p.z), (p.x, y + 0.58, p.z)]) for p in way]
        col = "rpink" if i % 10 == 4 else "rblue" if i % 10 == 9 or i == 0 else "ribbon"
        for a, b in zip(ids, ids[1:], strict=False):
            k.poly([a, a + 1, b + 1, b], col)
    k.at(hx, hy, ZB + 2.7).box(6.0, 65, 7.4, "socket", floor=True, taper=0.3)
    k.at(hx, hy, ZB + 10.1).box(5.0, 65, 2.4, "header", taper=0.3)
    return [k.make("bits_cartribbon", m["bits"], 60)]


def analog_leads(k):
    """Two six-way leads from the edge of the analog board down to the main board, in front of the shelf."""
    for a, b, cols, up in (("AX", "MX", ("orange",) * 6, 0), ("AL", "ML", ("pink", "white") * 3, 3.6)):
        x, y, c, pitch, _ = pick(a)
        k.at(x, y, ZV, 90).box(c * pitch + 1.2, 4.6, 9.4, "nylon", y=0.6, z=1.9, floor=True)
        for i in range(c):
            k.box(1.5, 0.2, 5.0, "socket", x=(i - (c - 1) / 2) * pitch, y=2.92, z=4)
        for i, q in enumerate(shell(k, b, ZB)):
            s = (i - 2.5) * 0.95
            top = (x + 0.6, y + (i - (c - 1) / 2) * pitch, ZV + 11)
            wire(k, [top, (x - 5, top[1] - 2, ZV + 15), (-77 + s, y - 22 + s, ZV + 10 + up), (-77.6 + s, 192, ZV + 4 + up), (-77.6 + s, 178, 34 + up), (-77.8 + s, q[1] + 22, 31 + up),
                     (-77 + s * 0.5, q[1] + 6, 25.6), (q[0] - 3, q[1], 25.2), q], 0.6, cols[i], 5, 3)  # fmt: skip


def loom(m, uv):
    """Power from the supply board to the main and the analog board, the lamp's lead and the two flat leads between the
    boards."""
    k = Kit(uv)
    analog_leads(k)
    pc = lay.E(*lay.P_PLUGS[5][1:3])
    housing(k, "PC")
    cols = ("yellow", "wblue", "red", "black", "white")
    start = [(pc[0] + (i - 2) * 5.08, pc[1], lay.ZP + 14.5) for i in range(5)]
    for n, plugs in enumerate(("MO", "MP")):
        for i, q in enumerate(shell(k, plugs, ZB)):
            s, a = (i - 1.5) * 1.7, start[i + n if i + n < 5 else 4]
            z = 27 + n * 2.6
            y = min(q[1] - 22, 250)
            wire(k, [a, (a[0] + 3, a[1] - 9, a[2] + 5), (a[0] + 12, 26 - i, 24), (-96, 20 - i * 1.2, 21 + n * 2), (-87 + s, 34, z), (-86.4 + s, 90, z + 1), (-86.4 + s, 180, z), (-86.4 + s, y, z),
                     (q[0] - 2, q[1] - 3, 28.4), q], 0.8, cols[i], 5, 3)  # fmt: skip
    x, y, c, pitch, _ = pick("AP")
    k.at(x, y, ZV).box(c * pitch + 1.0, 5.4, 9.4, "nylon", y=0.6, z=1.9, floor=True)
    for i in range(3):
        a = start[i + 1]
        q = (x + (i - 1) * pitch, y, ZV + 11)
        wire(k, [a, (a[0] + 4, a[1] - 11, a[2] + 6), (-100, 22 - i, 29), (-88 + i * 1.7, 38, 33.4), (-88 + i * 1.7, 110, 33.4), (-88 + i * 1.7, 150, 34), (-83 + i * 1.7, 165, 40), (-77.8 + i * 1.7, 176, 49), (-73.6 + i * 1.7, 186, 61), (-68, 192 + i * 1.7, 65.6), (-59, 194 + i, 64.6), (q[0], q[1] - 1, 61), q],
             0.8, ("wblue", "yellow", "black")[i], 5, 3)  # fmt: skip
    for i, q in enumerate(shell(k, "NB", ZB)):
        wire(
            k,
            [
                (-138 + i * 2, 15, 19),
                (-134 + i * 2, 24, 22),
                (-98, 24 + i, 16),
                (-88 - i, 36, 23.6),
                (-88 - i, 120, 23.6),
                (-87 - i, 200, 24),
                (q[0] - 3, q[1], 27.4),
                q,
            ],
            0.7,
            ("red", "black")[i],
            5,
            3,
        )
    for y in (70, 130):  # ties round the bundle
        k.at(-86.7, y, 29.4).tube([(4.6, -1.2), (4.6, 1.2)], "nylon", "y", 10)
    return [k.make("bits_loom", m["bits"], 60)]


def drive_leads(m, uv):
    """The drive's 34 way ribbon in ten colours with its plug."""
    k = Kit(uv)
    cols = ("brown", "red", "ceramic", "yellow", "darkgreen", "wblue", "bead", "grey", "white", "black")
    hx, hy = lay.PAGE["A"](*lay.HEADERS[2][2:4])
    k.at(hx, hy, ZB + 2.7).box(45, 5.6, 8.0, "socket", floor=True, taper=0.3)
    way = smooth(
        [
            (72, 157, 35),
            (72, 163, 36),
            (77, 170, 43),
            (90, 177, 39),
            (99, 183, 31),
            (hx, hy - 1, 25.4),
            (hx, hy, ZB + 10.4),
        ],
        3,
    )
    turn = [0, 0, 8, 6, 2, 0, 0]
    for i in range(34):
        s = (i - 16.5) * 1.27
        rows = []
        for j, p in enumerate(way):
            t = j / (len(way) - 1) * (len(turn) - 1)
            a = turn[int(t)] + (turn[min(int(t) + 1, 6)] - turn[int(t)]) * (t - int(t))
            c = bits.Vector((p.x, p.y, p.z + s * a * 0.017))
            rows.append([c + bits.Vector((q, 0, 0)) for q in (s - 0.56, s + 0.56)])
        k.at()
        ids = [k._add(r) for r in rows]
        for a, b in zip(ids, ids[1:], strict=False):  # both sides show in the hall
            k.poly([a, a + 1, b + 1, b], cols[i % 10])
    return [k.make("bits_driveleads", m["bits"], 60)]
