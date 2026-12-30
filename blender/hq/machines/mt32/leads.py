"""Leads of the set, in the set's own coordinates: MIDI to the Atari ST, two audio leads, the adaptor's lead and the speakers' mains leads."""

import geo
from machines.mt32 import layout as lay
from machines.mt32.case import lathe


def ribs(r, a, b, n=4, r1=None):
    """Stations of a ribbed strain relief from distance a to b."""
    r1 = r1 or r * 0.75
    out, step = [], (b - a) / n
    for i in range(n):
        q, d = r + (r1 - r) * i / n, a + i * step
        out += [(q, d), (q, d + step * 0.6), (q * 0.82, d + step * 0.66), (q * 0.82, d + step * 0.96)]
    return out


def din_plug(m, at, out):
    """Moulded five-pin DIN plug, seated: `at` is the mouth of the socket. The lead leaves at 42 mm."""
    grip = [(6.9, 0.15), (7.5, 0.5), (7.6, 5)]
    for i in range(6):
        d = 6 + 3.2 * i
        grip += [(7.6, d), (7.1, d + 0.5), (7.1, d + 1.5), (7.6, d + 2.0)]
    grip += [(7.6, 27), (6.4, 29.5), (3.9, 30.5), *ribs(3.8, 30.6, 42, 4, 2.7)]
    return [
        lathe("plug_shell", at, out, [(6.45, -5.4), (6.6, -5.0), (6.6, 0.4)], m["steel"], 28),
        lathe("plug", at, out, grip, m["cord"], 24),
    ]


def phone_plug(m, at, out):
    """Quarter-inch plug, seated on the jack's nut. The lead leaves at 46 mm."""
    return [lathe("plug_neck", at, out, [(3.1, -2), (3.1, 0.6), (4.7, 0.6), (4.7, 2.6)], m["steel"], 18),
            lathe("plug", at, out, [(5.6, 2.4), (6.3, 3.0), (6.3, 27), (5.7, 31), (4.0, 32), *ribs(3.9, 32.2, 46, 4, 3.0)], m["cord"], 20)]  # fmt: skip


def dc_plug(m, at, out):
    return [
        lathe(
            "plug",
            at,
            out,
            [
                (2.6, -4),
                (2.6, 0.3),
                (4.5, 0.3),
                (4.8, 0.8),
                (4.8, 15),
                (4.2, 18),
                (3.0, 18.6),
                *ribs(2.9, 18.8, 30, 4, 2.1),
            ],
            m["cord"],
            18,
        )
    ]


def lead(m, r, *pts, n=8):
    return geo.tube("lead", list(pts), r, m["cord"], n, 6)


def rear(x, z):
    """A socket on the synthesizer's rear, on the desk."""
    return (x + lay.UNIT_AT[0], lay.REAR + lay.UNIT_AT[1], z)


def leads(m):
    px, py, pz = lay.PLUG
    g = 2.3
    x, y, z = rear(lay.DINS["in"], lay.DIN_Z)
    out = [*din_plug(m, (x, y, z), (0, 1, 0)), *din_plug(m, (px, py, pz), (-1, 0, 0))]
    ox, oy = lay.SET_IN_ST
    # from MIDI IN between the speakers, over the right speaker's audio lead and the left one's mains lead
    way = [(x, y + 40, z), (x, y + 47, z - 0.8), (30, 33, 17), (27, 54, 5), (23, 90, g), (22, 150, g), (22, 205, g), (22, 234, 4.5), (17, 256, 8.8), (5, 274, 5), (-10, 292, g),
           (-42, 335, g), (-72, 360, 4.6), (-101, 370, 9.8), (-130, 373, 4.6), (-160, 374, g), (-200, 372, g)]  # fmt: skip
    # behind the ST, in its own coordinates: under the monitor's hanging mains lead, behind its picture lead, over the ST's mains lead, forward along the left flank
    st = [(330, 305, g), (270, 335, g), (200, 362, g), (150, 369, g), (110, 366, g), (80, 363, g), (56, 368, g), (30, 382, g), (0, 390, g), (-100, 391, g), (-200, 392, g), (-228, 393, 4.8),
          (-251, 392, 10), (-274, 382, 4.8), (-290, 350, g), (-296, 280, g), (-297, 150, g), (-298, 40, g), (-298, -5, 3.5), (-297, -35, 12), (-291, -54, 22), (-278, lay.MIDI_OUT[1], pz)]  # fmt: skip
    out.append(lead(m, 2.2, *way, *((a - ox, b - oy, c) for a, b, c in st), (px - 40, py, pz)))
    for side, (sx, sy) in lay.SPEAKERS.items():
        jx = sx + lay.SJACKS["input"]
        jy = sy + lay.SD
        out += phone_plug(m, (jx, jy + 4.6, lay.SJACK_Z), (0, 1, 0))
        ax, ay, az = rear(lay.JACKS["l" if side == "left" else "r"], lay.JACK_Z)
        out += phone_plug(m, (ax, ay + 1.6, az), (0, 1, 0))
        start = [(ax, ay + 45, az), (ax, ay + 52, az - 1.2)]
        top = [(jx, jy + 68, 152), (jx, jy + 57, lay.SJACK_Z - 0.6), (jx, jy + 48, lay.SJACK_Z)]
        if side == "left":
            way = [
                (ax - 8, 34, 14),
                (-104, 48, 4),
                (-142, 60, 2.8),
                (-168, 88, 2.8),
                (-174, 140, 2.8),
                (-174, 200, 2.8),
                (-168, 250, 2.8),
                (-150, 278, 8),
                (-135, 283, 40),
                (jx - 1, 280, 100),
            ]
        else:
            way = [
                (ax + 7, 36, 14),
                (-26, 54, 4),
                (-8, 82, 2.8),
                (0, 130, 2.8),
                (2, 200, 2.8),
                (12, 250, 2.8),
                (32, 277, 8),
                (48, 283, 40),
                (jx - 1, 280, 100),
            ]
        out.append(lead(m, 2.7, *start, *way, *top))
        s = -1 if side == "left" else 1
        cx = sx
        out += [lathe("plug", (cx, jy + 4, lay.SCORD_Z), (0, 1, 0), ribs(5.2, 0, 16, 4, 3.9), m["cord"], 16)]
        out.append(
            lead(
                m,
                3.2,
                (cx, jy + 18, lay.SCORD_Z),
                (cx, jy + 30, 13),
                (cx + s * 2, jy + 52, 5),
                (cx + s * 6, jy + 85, 3.3),
                (cx + s * 10, 350, 3.3),
                (cx + s * 8, 420, 3.3),
                (cx + s * 8, lay.WALL, 3.3),
            )
        )
    x, y, z = rear(lay.DC[0], lay.DC[1])
    out += dc_plug(m, (x, y, z), (0, 1, 0))
    out.append(
        lead(
            m,
            1.7,
            (x, y + 29, z),
            (x + 0.5, y + 37, z - 0.5),
            (116, 26, 19),
            (134, 48, 9),
            (154, 66, 1.9),
            (167, 100, 1.9),
            (171, 170, 1.9),
            (170, 300, 1.9),
            (174, 400, 1.9),
            (172, lay.WALL, 1.9),
        )
    )
    return out
