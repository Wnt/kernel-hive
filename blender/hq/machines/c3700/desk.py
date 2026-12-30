"""Keyboard, mouse and leads of the c3700 set. The keyboard and the mouse are HP's C3346 set of the museum's B160L (hp.py) as a
stand-in: the c3700 has no PS/2 sockets, so ours end in USB plugs. Both plugs and the video plug sit in real sockets.
"""

import geo
import hp
import ports
from machines.ultra20 import ports as up

from machines.c3700 import layout as lay
from machines.dim8100.live import tag
from machines.dl380g9.kit import cord

KCORD, MCORD = (180.0, 91.0, 14.0), (0.6, 62.0, 11.0)  # where the leads leave keyboard and mouse


def keyboard(m, arts):
    obs = hp.keyboard(m, arts)
    for ob in obs:
        if ob.name.startswith("live_lamp_"):
            tag(ob.name.split(".")[0].removeprefix("live_"), ob)
    return obs


def mouse(m, arts):
    return hp.mouse(m, arts)


def usb_plug(m, x, y, z):
    """Plug standing on its long side in one of the two sockets; `y` is the face of the socket."""
    out = [o for o in up.usb_plug(m, {"grip": ((0, 0, 0.001, 0.001), 1)}, 2.0) if not o.name.startswith("grip")]
    for ob in out:
        geo.move(ob, (0, 0, 0), (0, 90, 0))
        geo.move(ob, (x, y, z))
    return out


def leads(m, arts, at, keys, desk_mouse, monitor):
    """`at`, `keys`, `desk_mouse`: places of the three; `monitor`: its video socket on the desk."""
    out = []
    ax, ay, az = at
    y = lay.R + ay + 1.0
    r = 2.7
    lane = ax - lay.HALF - 17  # between the display and the computer
    behind = lay.REAR + ay
    for (ux, uz), start, rad, dx in (
        (lay.USB[0], [keys[i] + KCORD[i] for i in range(3)], r, 0.0),
        (lay.USB[1], [desk_mouse[i] + MCORD[i] for i in range(3)], 2.1, 8.0),
    ):
        x, z = ax + ux, az + uz
        out += usb_plug(m, x, y, z)
        sx, sy, sz = start
        end = y + 46
        pts = [(sx, sy - 2, sz), (sx, sy + 14, sz * 0.55), (sx + (3 if dx else 6), sy + 34, rad)]
        if not dx:
            pts += [(lane - 40, sy + 48, rad), (lane - 6, sy + 84, rad)]
        else:
            pts += [(lane + 14, sy + 62, rad)]
        pts += [
            (lane + dx, 0.0, rad),
            (lane + dx, 150.0, rad),
            (lane + dx + 8, behind + 24, rad),
            (lane + 70, behind + 78 - 2 * dx, rad),
            (x - 60, behind + 96 - 2 * dx, rad),
        ]
        pts += [
            (x - 12, behind + 92 - 1.5 * dx, 26),
            (x + 2, end + 52 - dx, 110),
            (x, end + 34, z - 34),
            (x, end + 12, z - 4),
            (x, end - 1, z),
        ]
        out.append(cord("cord", pts, rad, m["cable"], 9 if not dx else 8))
    # video: 15-way plugs at both ends
    vx, vz = ax + lay.VGA, az + sum(lay.CARD) / 2
    vy = lay.POCKET + ay - 1.0
    mx, my, mz = monitor
    for x, z, face in ((vx, vz, vy), (mx, mz, my)):
        out += ports.dsub_plug(m, x, z, face, 31.4, 15.0, 32, "vcable", ports.DSUB[9][2], 8.0, 2.4, 12)
    r, a, b = 3.9, my + 47, vy + 47
    pts = [
        (mx, a - 1, mz),
        (mx, a + 14, mz - 3),
        (mx + 6, a + 34, mz - 56),
        (mx + 30, a + 40, 16),
        (mx + 90, a + 34, r),
        (lane - 6, behind + 118, r),
        (lane + 90, behind + 150, r),
        (vx - 50, behind + 132, 14),
    ]
    pts += [
        (vx - 14, behind + 116, 120),
        (vx - 2, behind + 100, 270),
        (vx, b + 48, vz - 40),
        (vx, b + 16, vz - 3),
        (vx, b - 1, vz),
    ]
    out.append(cord("video", pts, r, m["vcable"], 10))
    return out


def far(m, keys, desk_mouse):
    from machines import place

    return [*place(hp.far_keyboard(m), keys), *place(hp.far_mouse(m), desk_mouse)]
