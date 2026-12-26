"""Leads of the Indigo2 set: keyboard and mouse between the computer and the display to the rear, the display's lead behind them; far shapes."""

import geo
import keyboard as kb
import sgi_input
import sgi_rear

from machines import indigo2_layout as lay
from machines.dl380g9_kit import cord

MON = (262.0, 40.0, 0.0)  # middle of the display's foot, as in indigo2.json
SOCKET = (MON[0] + 32.0, MON[1] + 263.4, MON[2] + 197.0)  # of the display, from mon_20d11


def leads(m, at, keys, mouse):
    out = []
    c = m["cable"]
    rear = at[1] + lay.B
    ends = (((keys[0] - 110, keys[1] + 101, 22.0), 6.0, 2.5, 0.0), ((mouse[0], mouse[1] + 64, 11.0), 20.0, 2.1, 1.0))
    for (x, z), ((ex, ey, ez), lane, r, k) in zip(lay.PS2, ends, strict=True):
        x, y = x + at[0], at[1] + lay.REAR + 2.0
        out += sgi_rear.din_plug(m, (x, y, z))
        q = y + 34
        pts = [
            (x, q - 1, z),
            (x + 1, q + 12, z - 5),
            (x + 8, rear + 46 + 8 * k, 24),
            (x + 34, rear + 58 + 10 * k, r + 1),
        ]
        pts += [
            (x + 90, rear + 56 + 14 * k, r),
            (lane - 22, rear + 40 + 14 * k, r),
            (lane, rear - 4, r),
            (lane, 100, r),
            (lane, -80, r),
        ]
        if k:  # behind the keyboard to the mouse on its right
            pts += [
                (lane + 6, -190, r),
                (lane + 50, -221, r),
                (200, -226, r),
                (430, -226, r),
                (ex - 44, -232, r),
                (ex - 6, ey + 24, r + 0.8),
                (ex, ey + 9, 7),
                (ex, ey - 1, ez),
            ]
        else:
            pts += [
                (lane + 6, -160, r),
                (lane + 44, -206, r),
                (ex - 40, ey + 34, r),
                (ex - 8, ey + 22, r + 5),
                (ex, ey + 8, 17),
                (ex, ey - 3, ez),
            ]
        out.append(cord("lead", pts, r, c, 8, 9))
    x, y, z = at[0] + lay.V13W3, at[1] + lay.CAGE_Y + 2.0, sum(lay.CARDS[2]) / 2
    out += sgi_rear.video_plug(m, (x, y, z), 45.0, 13.0)
    u, v, w = SOCKET
    out += sgi_rear.video_plug(m, (u, v + 1.0, w))
    a, b, r = y + 52, v + 53, 4.6
    pts = [
        (x, a - 2, z),
        (x, a + 16, z - 3),
        (x + 3, a + 46, 30),
        (x + 22, a + 78, r + 1),
        (x + 90, a + 104, r),
        (-120, b + 46, r),
        (60, b + 56, r),
        (u - 60, b + 50, r),
    ]
    pts += [(u - 14, b + 46, 16), (u, b + 40, 60), (u, b + 32, w - 62), (u, b + 16, w - 8), (u, b - 2, w)]
    out.append(cord("video", pts, r, c, 9, 9))
    return out


def far(m, keys, mouse):
    x, y, _ = keys
    f, r = -103.5, 103.5
    prof = [(f, 2), (f, 14), (f + 9, 18.6), (r - 9, 37), (r, 31), (r, 2)]
    out = [geo.loft("f", [geo.yz([(y + a, b) for a, b in prof], x + s * 233) for s in (-1, 1)], m["kcase"])]
    ox = x - 22.5 * kb.U / 2
    top = y + f + 24.5 + 5 * kb.U
    for a, b, c, d in (
        (0, 15, 0, 5),
        (15.25, 18.25, 0, 2),
        (15.25, 18.25, 4, 5),
        (18.5, 22.5, 0, 5),
        (0, 15, -1.4, -0.4),
        (15.25, 18.25, -1.4, -0.4),
    ):
        lo = [
            (ox + a * kb.U + 1, top - d * kb.U + 1),
            (ox + b * kb.U - 1, top - d * kb.U + 1),
            (ox + b * kb.U - 1, top - c * kb.U - 1),
            (ox + a * kb.U + 1, top - c * kb.U - 1),
        ]
        t = 0.1086
        out.append(geo.hull("f", [(p, q, 14) for p, q in lo], [(p, q, 37 + (q - top) * t) for p, q in lo], m["key"], 0))
    pts = sgi_input.outline(63, 112)[::3]
    rings = [
        [geo.Vector((mouse[0] + a * k, mouse[1] + b * k, z)) for a, b in pts]
        for k, z in ((1, 1), (1, 16), (0.86, 28), (0.5, 35))
    ]
    return [*out, geo.loft("f", rings, m["gran"])]
