"""What works on the 8010's processor cabinet: the flap over the maintenance panel with the four digits behind it, and on the
8-inch diskette drive the door and the push bar that opens it (docs/lab/HQ-LIVE-PARTS.md). Sources: star8010.sources.md, "Lamps
and parts that open". The keyboard, the mouse and the display have no lamps.

The drive is a Shugart SA850 as in the PERQ, so its door comes from perq_live; here it stands behind a face of Xerox's own.
"""

import geo
from machines import perq_live as sa
from machines.ibm_live import gather, tag

DIGIT = (11.0, 7.4, 11.6)  # height and width of a digit between the middles of its segments, pitch
SEGMENTS = "abcdefg"
RED = "#ff1c18"
LAMPS = {f"lamp_mp_{i}": {"on": RED} for i in range(4 * len(SEGMENTS))}
FOOT = 2.0  # of the flap's axle over the foot of the panel
PARTS = {
    "flap_panel": {"name": "Maintenance panel", "open": {"axis": (1, 0, 0), "deg": 94, "time": 0.4}},
    "door_fd0": sa.PARTS["door_fd0"],
    "button_fd0": {"press": (0, 2.0, 0), "works": "door_fd0"},
}
WIDE = 217.0  # drive's face
UP = 35.1  # height of perq_live's drive frame in that of star8010_unit.floppy


def controls(parts, unit, panel, drive):
    """Where the cabinet stands on the floor, and in the cabinet the panel's foot and the drive's origin."""

    def at(*points):
        return tuple(map(sum, zip(unit, *points, strict=True)))

    hinges = {"flap_panel": at(panel, (0, 0, FOOT)), "door_fd0": at(drive, (0, 0, UP), sa.AXLE)}
    return gather({"processor": parts}, LAMPS | PARTS, hinges)


def segments(mat, x, z, y):
    """Four digits of seven dark segments round x, z on the window at y; numbered digit by digit from the left, a to g."""
    dh, dw, pitch = DIGIT
    out = []
    for i in range(4):
        x0, x1 = x + (i - 1.5) * pitch - dw / 2, x + (i - 1.5) * pitch + dw / 2
        lo, hi = z - dh / 2, z + dh / 2
        lines = {"a": (x0, hi, x1, hi), "b": (x1, z, x1, hi), "c": (x1, lo, x1, z), "d": (x0, lo, x1, lo)}
        lines |= {"e": (x0, lo, x0, z), "f": (x0, z, x0, hi), "g": (x0, z, x1, z)}
        for j, s in enumerate(SEGMENTS):
            a, b, c, d = lines[s]
            t, e = 0.75, 0.35  # half the stroke; gap at the pointed ends
            if b == d:
                pts = [
                    (a + e, b),
                    (a + e + t, b - t),
                    (c - e - t, b - t),
                    (c - e, b),
                    (c - e - t, b + t),
                    (a + e + t, b + t),
                ]
            else:
                pts = [
                    (a, b + e),
                    (a + t, b + e + t),
                    (a + t, d - e - t),
                    (a, d - e),
                    (a - t, d - e - t),
                    (a - t, b + e + t),
                ]
            out += tag(f"lamp_mp_{7 * i + j}", geo.prism("segment", pts, "y", y - 0.25, y, mat))
    return out


def flap(m):
    """Cover of the maintenance panel, shut: a plate that stands in front of digits, buttons and power switch."""
    pts = [(0, FOOT + 0.6), (0, 35.4), (-1.0, 35.8), (-2.2, 35.0), (-2.2, FOOT + 1.4), (-1.4, FOOT + 0.6)]
    return tag("flap_panel", geo.prism("flap", pts, "x", -110.5, 110.5, m["dark"], 0.3, 1))


def drive(m):
    """Slot, door and push bar round the origin of star8010_unit.floppy; the lower plate is there."""
    k = m["black"]
    parts = [*sa.face({**m, "drive": k}, WIDE), *sa.door({**m, "drive": k}, WIDE)]
    for ob in parts:
        geo.move(ob, (0, 0, UP))

    def box(name, x, y, z, mat=k, r=0.0):
        return geo.box(
            name, (x[1] - x[0], y[1] - y[0], z[1] - z[0]), ((x[0] + x[1]) / 2, (y[0] + y[1]) / 2, z[0]), mat, r, 1
        )

    for s in (-1, 1):
        parts.append(box("fill_cheek", sorted((s * 102, s * 108.5)), (4.6, 45), (26, 92)))
    parts.append(box("fill_head", (-102, 102), (4.0, 45), (87.4, 91)))
    parts.append(box("fill_sill", (-102, 102), (8.2, 44), (18, 35.6)))
    parts.append(box("fill_slot", (-102, 102), (42.4, 43.4), (35, 88), m["void"]))
    parts.append(box("latch", (-25, 25), (2.8, 8.4), (32, 39), m["grey"], 0.8))
    return parts


def push(m, plate):
    """The push bar in its opening with round corners in the lower plate."""
    geo.cut(plate, [geo.prism("s", geo.rrect(56, 17, 4, 3, 0, 12.5), "y", -6, 6.5, None)], m["void"])
    return tag("button_fd0", geo.box("pushbar", (50, 6.0, 12.4), (0, 3.4, 6.3), m["dark"], 0.9, 1))
