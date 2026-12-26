"""What works on the BeBox set: the two columns of load lamps with the disk lamp under the right one, the lamps, the CD tray,
the diskette flap and the eject keys of the drives, and the lock lamps of the keyboard (docs/lab/HQ-LIVE-PARTS.md).
Sources: bebox.sources.md, "Lamps and parts that open". Frames of bebox_front.py: the tower's, and those of the two drives.
"""

import geo

from machines.dim8100_live import tag, tray
from machines.ibm_live import gather
from machines.xpst_live import slot

LIME = "#a2ee0c"  # lit bars in photos of running machines
GREEN = "#7be03a"

LAMPS = {
    **{f"lamp_load{side}_{i}": {"on": LIME} for side in (0, 1) for i in range(16)},
    "lamp_hd": {"on": "#ff8a14"},
    "lamp_cd": {"on": GREEN},
    "lamp_fd0": {"on": GREEN},
    "lamp_num": {"on": GREEN},
    "lamp_caps": {"on": GREEN},
    "lamp_scroll": {"on": GREEN},
}
PARTS = {
    "tray_cd": {"name": "CD-ROM tray", "open": {"move": (0, -122, 0), "time": 1.6}},
    "flap_fd0": {"name": "Diskette flap", "open": {"axis": (1, 0, 0), "deg": 82, "time": 0.25}},
    "button_cd": {"press": (0, 1.0, 0), "works": "tray_cd"},
    "button_fd0": {"press": (0, 1.6, 0)},
}
PITCH, TOP_LED = 8.3, 162.25  # the lamps stand in front of the LEDs of bebox_rear.board
MOUTH = (19.8, 34.0)  # opening of the CD-ROM drive, above the lower edge of its front
WELL = ((-69.5, 69.5), (21.5, 180.0), (256.0, 282.0))  # what the closed box of the tray takes out of fill_core
FLAP = (3.9, 18.3)  # axis the flap turns about: y, z in the frame of the diskette drive


def controls(groups, fd_at):
    """`fd_at` is where the diskette drive's frame stands on the desk."""
    return gather(groups, LAMPS | PARTS, {"flap_fd0": (fd_at[0], fd_at[1] + FLAP[0], fd_at[2] + FLAP[1])})


def bars(m, face, width, z, length):
    """Dark strips in the slots of the two pillars and on each a lens for every LED, from the bottom: 16 a side, and the disk
    lamp under the right column. `face` is the slanted face of the right pillar in plan: a point and the way along it."""
    (px, py), (fx, fy) = face
    nx, ny = fy, -fx  # into the pillar

    def bar(s, a, b, z0, z1, mat, name):
        q = [
            (px + fx * u + nx * v, py + fy * u + ny * v)
            for u, v in ((a[0], b[0]), (a[1], b[0]), (a[1], b[1]), (a[0], b[1]))
        ]
        q = [(s * x, y) for x, y in (q if s > 0 else reversed(q))]
        return geo.prism(name, q, "z", z0, z1, mat)

    out = []
    for s in (-1, 1):
        out.append(bar(s, (-width / 2, width / 2), (0.9, 1.4), z - length / 2, z + length / 2, m["strip"], "ledstrip"))
        for i in range(17 if s > 0 else 16):
            at = TOP_LED - PITCH * i
            name = "lamp_hd" if i == 16 else f"lamp_load{int(s > 0)}_{15 - i}"
            half = PITCH / 2 - 0.06
            out += tag(
                name,
                bar(s, (0.05 - width / 2, width / 2 - 0.05), (0.6, 1.0), at - half, at + half, m["strip"], "ledlens"),
            )
    return out


def cd_tray(m, front, moving):
    """Opens the CD-ROM drive's `front` behind its door and puts the tray there; `moving` is the door with what is on it."""
    z0, z1 = MOUTH
    geo.cut(front, [geo.box("s", (127.0, 12, z1 - z0), (0, 5, z0), None, 0)], m["well"])
    collar = geo.box("fill_collar", (130.0, 9.0, 18.0), (0, 10.4, z0 - 2), m["well"], 0)
    geo.cut(collar, [geo.box("s", (127.0, 12, z1 - z0), (0, 10.4, z0), None, 0)], m["well"])
    goes, stays = tray(m, 3.1, z0)
    return tag("tray_cd", *moving, *goes) + [collar, *stays]


def fd_flap(m, front, moving):
    """Opens the diskette drive's `front` behind its flap; `moving` is the flap with its ribs."""
    geo.cut(front, [geo.box("s", (91.2, 6, 6.6), (0.4, 8.0, 13.0), None, 0)], m["well"])
    return tag("flap_fd0", *moving) + slot(m, -45.4, 46.2, 12.9, 20.0, 6.6, 36.0)


__all__ = ["WELL", "bars", "cd_tray", "controls", "fd_flap", "tag"]
