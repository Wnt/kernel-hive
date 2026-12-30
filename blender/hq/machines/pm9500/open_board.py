"""Logic board of the Power Macintosh 9500 with everything soldered to it, its memory modules and its battery.
Places: layout.py. The board stands on the right of the case, its parts facing left (-x)."""

from machines.pm9500 import layout as lay
from machines.pm9500 import rear
from machines.ibm5160.boards import Kit

BOARD = ((0, 0, -1), (-1, 0, 0), (0, 1, 0))  # own x runs to the front, own y up, own z out of the board to the left


def kit(arts):
    return Kit(arts["in"], (lay.X, lay.YR, lay.ZT - lay.H), BOARD)


def mid(box):
    """(u0, v0, u1, v1) -> middle and size in the board's own frame."""
    u0, v0, u1, v1 = box
    return (u0 + u1) / 2, lay.H - (v0 + v1) / 2, u1 - u0, v1 - v0


def sheet(k, w, h, pts, front, back, edge, y0=0.0):
    """A board 1.6 mm thick, printed on both sides; its picture spans 0..w and y0..y0 + h."""
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1], strict=True)) < 0:
        pts = pts[::-1]
    for z, name in ((0.0, front), (-1.6, back)):
        n = k._add([(x, y, z) for x, y in pts])
        u0, v0, u1, v1 = k.rects[name][0]
        uv = [(u0 + (u1 - u0) * (x / w if z == 0 else 1 - x / w), v0 + (v1 - v0) * (y - y0) / h) for x, y in pts]
        idx = list(range(n, n + len(pts)))
        k.poly(idx if z == 0 else idx[::-1], uv if z == 0 else uv[::-1])
    for i, (x, y) in enumerate(pts):
        x1, y1 = pts[(i + 1) % len(pts)]
        n = k._add([(x, y, -1.6), (x1, y1, -1.6), (x1, y1, 0), (x, y, 0)])
        k.poly([n, n + 1, n + 2, n + 3], edge)


def chip(k, x, y, w, d, h, nu, nv, top):
    """Surface-mounted chip: one sloping strip of feet a side, its pins drawn."""
    k.at(x, y)
    k.box(w, d, h - 0.35, "body", z=0.35, top=top, taper=0.25)
    z = h * 0.45
    for n, side in ((nu, 0), (nv, 1)):
        if not n:
            continue
        ln, half = (d, w / 2) if side == 0 else (w, d / 2)
        p = min(1.27, (ln - 0.8) / max(n - 1, 1)) * n / 2
        u0, v0, u1, v1 = k.rects[f"pins{n}"][0]
        vm = (v0 + v1) / 2
        for s in (-1, 1):
            rows = ((half - 0.15, z), (half + 0.8, z * 0.8), (half + 1.7, 0.06))
            for (r0, z0), (r1, z1) in zip(rows, rows[1:], strict=False):
                a, b = -p * s, p * s
                q = (
                    [(s * r0, a, z0), (s * r1, a, z1), (s * r1, b, z1), (s * r0, b, z0)]
                    if side == 0
                    else [(-a, s * r0, z0), (-a, s * r1, z1), (-b, s * r1, z1), (-b, s * r0, z0)]
                )
                m = k._add(q)
                k.poly([m, m + 1, m + 2, m + 3], [(u0, vm), (u0, vm), (u1, vm), (u1, vm)])


def upwards(k, box, h, col, face, n, z=0.2):
    """Right-angled connector on the upper edge: its mouth looks up, its pins go back into the board under it."""
    x, y, w, d = mid(box)
    k.at(x, y).box(w, d, h, col, z=z)
    k.at(x, y + d / 2 + 0.04, z + h / 2, 0, 0, -90).label(face, w - 0.6, h - 0.4)
    pitch = 2.54 if n in (25, 10) else 4.2
    for i in range(n):
        for j in (0, 1):
            k.at(x + (i - (n - 1) / 2) * pitch, y - d / 2 - 1.4 - j * (1.2 if pitch < 3 else 2.4)).box(
                0.7, 2.8 + j * 2.4, 0.7, "pin", z=2.2 + j * h * 0.42
            )
            k.box(0.7, 0.7, 2.2 + j * h * 0.42, "pin", y=-1.2 - j * 1.2)


def sockets(k):
    xm = (lay.DIMM[0] + lay.DIMM[1]) / 2
    for v in lay.DIMMS:
        k.at(xm, lay.H - v).box(136, 8.0, 9.6, "dimm", z=0.2)
        k.label("dimmsock", 136, 8.0, z=9.84)
        k.box(4.4, 7.0, 13, "latch", -70.4, 0, 0.6, taper=0.5)  # latch at the rear end
        k.box(2.0, 5.4, 7.0, "latch", -69.2, 0, 13.4, taper=0.4)
        k.box(3.0, 7.0, 15.0, "dimm", 67.4, 0, 0.6)
    u0, u1, v = lay.ROM
    k.at((u0 + u1) / 2, lay.H - v).box(u1 - u0, 8.4, 9.0, "latch", z=0.2)
    k.label("romsock", u1 - u0, 8.4, z=9.24)
    for s in (-1, 1):
        k.box(4.0, 14.0, 8.0, "latch", s * (u1 - u0) / 2, 0, 0.2)
    k.box(22, 1.7, 0.06, "black", 85, 0)  # slot in the board beside the socket
    a, b = lay.PCI
    for v in lay.PCIS:
        k.at((a + b) / 2, lay.H - v).box(b - a, 9.2, 11.4, "pci", z=0.2)
        k.label("pci", b - a, 9.2, z=11.64)
    a, b, v = lay.CPU
    k.at((a + b) / 2, lay.H - v).box(b - a, 9.6, 11.0, "cpusock", z=0.2)
    k.label("cpusock", b - a, 9.6, z=11.24)
    upwards(k, lay.SCSI, 9.0, "latch", "header25", 25)
    upwards(k, lay.POWER22, 12.0, "latch", "molex11", 11)
    upwards(k, lay.FLOPPY, 9.0, "latch", "header20", 10)
    upwards(k, lay.POWER10, 12.0, "dimm", "molex5", 5)
    x, y, w, d = mid(lay.SCSI2)  # second, upright header
    k.at(x, y).box(w, d, 2.4, "simmdark", z=0.2)
    for i in range(25):
        for s in (-1.27, 1.27):
            k.box(0.64, 0.64, 7.4, "gold", (i - 12) * 2.54, s, 2.6)
    for q, col in ((lay.SPEAKER, "latch"), (lay.AUDIO, "dimm")):
        x, y, w, d = mid(q)
        k.at(x, y).box(w, d, 8.0, col, z=0.2)
        k.at(x, y + d / 2 + 0.05, 4.2, 0, 0, -90).box(w - 1.6, 5.4, 0.06, "black")
    x, y, w, d = mid(lay.BATTERY)  # open black holder: two ends and a floor
    k.at(x, y).box(w, d, 2.0, "dimm", z=0.2)
    for s in (-1, 1):
        k.box(3.4, d, 11, "dimm", s * (w / 2 - 1.7), 0, 0.2)
        k.box(0.5, d * 0.5, 9, "pin", s * (w / 2 - 3.8), 0, 1.6)
    x, y, w, d = mid(lay.LEDS)
    k.at(x, y).box(w * 0.3, d - 2, 2.6, "simmdark", z=0.2)
    for i in range(4):
        k.box(7, 0.64, 0.64, "gold", -2, (i - 1.5) * 2.54, 1.6)
    u, v = lay.SWITCH
    k.at(u, lay.H - v).box(6, 6, 3.6, "tantgrey", z=0.2)
    k.tube([(1.8, 3.8), (1.8, 5.0)], "black", "z", 12)
    u, v = lay.FAN
    k.at(u + 6, lay.H - v).box(10, 6, 6.4, "latch", z=0.2)
    for s in (-1.3, 1.3):
        k.at(u, lay.H - v).box(8, 0.64, 0.64, "gold", 0, s, 3.0)
        k.box(0.64, 0.64, 3, "gold", 4, s, 0)


def smalls(k):
    for u, v in lay.CANS:
        k.at(u, lay.H - v).box(6.8, 6.8, 1.0, "tantgrey", z=0.1)
        k.tube([(3.0, 1.0), (3.0, 5.6), (2.6, 6.2, "white")], "captop", "z", 12)
        k.box(4.4, 1.6, 0.04, "tantgrey", 0, 1.2, 6.2)
    for col, u, v, a, b, h in lay.SMALL:
        k.at(u, lay.H - v).box(a, b, h, col, z=0.1, taper=0.25)
    for u, v in lay.COILS:
        k.at(u, lay.H - v).box(11, 10, 6.4, "latch", z=0.2, taper=0.4)
        k.box(6, 0.6, 0.05, "black", z=6.6)
    u, v = lay.CUDA
    k.at(u, lay.H - v).box(6, 6, 3.4, "alu", z=0.2)
    k.tube([(1.75, 3.6), (1.75, 4.8), (1.5, 5.0)], "red", "z", 14)
    k.at(24, lay.H - 99.5).box(16, 29, 10, "latch", z=0.2, taper=0.6)  # Ethernet transformer in its frame
    k.box(10, 14, 0.05, "cream", z=10.2)


def rears(k):
    """Bodies of the connectors behind the rear panel: the closed panel gives their heights."""
    z0 = lay.ZT - lay.H
    for port, w, h, col, deep in (("scsi", 47, 12.6, "simmdark", 12), ("ether", 24, 12, "simmdark", 11), ("tp", 17, 14, "simmdark", 11), ("printer", 14, 29, "simmdark", 12), ("adb", 14, 13.4, "simmdark", 12), ("mic", 12, 28, "simmdark", 12)):  # fmt: skip
        _x, z = rear.at(*rear.PORTS[port])
        k.at(4 + deep / 2, z - z0).box(deep, w, h, col, z=0.2)
        n = {"scsi": 13, "ether": 7}.get(port, 0)
        for i in range(n):
            k.box(3.4, 0.7, 0.7, "pin", deep / 2 + 1.4, (i - (n - 1) / 2) * 2.76, 3.0)
        if port in ("printer", "adb", "tp"):  # tinned cover
            k.box(deep - 2, w + 0.8, h, "alu", 0.6, 0, 0.35)


def main_board(m, arts):
    k = kit(arts)
    k.at()
    sheet(k, lay.W, lay.H, [(u, lay.H - v) for u, v in lay.OUTLINE], "board", "board_b", "edge")
    for c in lay.CHIPS:
        x, y, w, d = mid(c[1:5])
        chip(k, x, y, w, d, c[5], c[6], c[7], "ic:" + c[0])
        if c[0].startswith("rom"):  # feet at the short ends only
            for s in (-1, 1):
                k.box(w * 0.9, 1.6, 0.5, "pin", 0, s * (d / 2 + 0.7), 0.05)
    sockets(k)
    smalls(k)
    rears(k)
    return k.make("bits_logicboard", m["inside"])


def dimms(m, arts, rows, name):
    """Memory modules in the sockets `rows`, 168 contacts each, chips on both sides."""
    k = kit(arts)
    xm = (lay.DIMM[0] + lay.DIMM[1]) / 2 + 0.6
    for v in rows:
        y = lay.H - v
        k.at(xm, y, 3.6).box(133.35, 1.27, 25.4, "cardedge", floor=True)
        for s in (-1, 1):
            k.at(xm, y, 3.6 + 12.7, 0 if s < 0 else 180, 0, 90).label("dimm", 133.35, 25.4, z=0.66)
            for i in range(9):
                q = -57.6 + 14.4 * i
                k.box(10.6, 16.4, 2.2, "chip", q, 2.6, 0.7, taper=0.2)
    return [k.make("bits_" + name, m["inside"])]


def cell(m, arts):
    k = kit(arts)
    x, y, _w, _d = mid(lay.BATTERY)
    k.at(x, y, 9.6)
    k.tube(
        [
            (6.6, -12.0, "pin"),
            (7.1, -11.6),
            (7.1, 11.0, "pin"),
            (6.6, 11.8, "pin"),
            (2.6, 11.9, "pin"),
            (2.6, 12.6, "pin"),
        ],
        "battery",
        "x",
        20,
        "l_battery",
    )
    return [k.make("bits_battery", m["inside"])]
