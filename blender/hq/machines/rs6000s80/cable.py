"""Signal cables behind the RS/6000 S80: the remote I/O loop between the four drawers and the system rack, and the leads of the power control network
and of the service processor. IBM's guide names their ends; the routes are ESTIMATE."""

from machines.rs6000s80 import layout as lay
from machines.rs6000s80 import drawer as drw

RIO = (1561.0, 1654.0)  # middle of the two sockets
SPCN = (1635.0, 1669.0)


def _down(s, unit, x, z, r, n, col, plug):
    """From a socket at the rear of a drawer into the bundle beside the drawers and down to the floor, out towards the system rack."""
    y = drw.depth_back(unit)
    w, h = plug
    s.block(x - w / 2, x + w / 2, y - 22, y - 1, z - h / 2, z + h / 2, col)
    lane = -186.0 + (n % 3) * 8
    out = 26.0 - 9 * (n % 2)
    s.cord([(x, y - 20, z), (x - 6, y - 30, z - 5), (x - 40, y - 33, z - 34), (-120, y - 31 - n % 2 * 4, z - 60 - n * 5), (lane, out + 8, z - 130 - n * 6), (lane, out, z - 230), (lane, out, 260), (lane - 4, out + 20, 130), (lane - 20, out + 60, 40 + n % 2 * 8)], r, col, 6)  # fmt: skip


def bundle(s, unit, rows=(0, 1)):
    """The cables of one rack, in the frame of its rear."""
    for i in rows:
        z = lay.DRAWERS[i] - 10 * lay.U
        for k, x in enumerate(RIO):
            _down(s, unit, drw.qx(x), z + lay.rz(427), 4.4, 2 * i + k, "rio", (36, 11))
        for k, x in enumerate(SPCN):
            _down(s, unit, drw.qx(x), z + lay.rz(370), 2.6, 2 * i + k + 1, "cord2", (12, 30))
    if unit == lay.PRIMARY[0] and 0 in rows:  # operator panel and JTAG
        z = lay.DRAWERS[0] - 10 * lay.U
        _down(s, unit, drw.qx(1562), z + lay.rz(402), 3.6, 5, "cord2", (38, 11))
        for k, x in enumerate((1557, 1586)):  # keyboard and mouse of the console, then its display
            _down(s, unit, drw.qx(x), z + lay.rz(291), 1.9, k, "cord", (12, 12))
        _down(s, unit, drw.qx(1383), z + lay.rz(325), 3.4, 2, "cord", (14, 31))
        _down(s, unit, drw.qx(1490), z + lay.rz(329), 3.2, 4, "cord", (12, 36))


def floor(s):
    """From the feet of the racks along the floor to the system rack; in the space of the row."""
    y = lay.Y0 + 1019 - 86
    for k, (x0, n, r, col) in enumerate(((lay.UNITS["io2"] + 206, 4, 4.4, "rio"), (lay.UNITS["io2"] + 206, 2, 2.6, "cord2"), (lay.UNITS["io1"] + 206, 4, 4.4, "rio"), (lay.UNITS["io1"] + 206, 3, 2.8, "cord2"))):  # fmt: skip
        for i in range(n):
            v = y - 12 * i - 50 * (k % 2) - (62 if k > 1 else 0)
            z = r + 0.6
            s.cord([(x0 + i * 3, y - 2 * i, 46), (x0 + 24, y - 6 * i, 20), (x0 + 80, v, z), (560 + 9 * i, v, z), (640 + 12 * i, v + 6, 24), (690 + 12 * i, v + 14, 90)], r, col, 6)  # fmt: skip
