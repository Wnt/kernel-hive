"""What works on the Indigo2 set: the power light, the door, power button, CD-ROM drive with its light, button and tray, the lamps of
the keyboard (docs/lab/HQ-LIVE-PARTS.md). Sources: indigo2.sources.md, "Lamps and parts that open".
"""

import math

import geo

from machines import dl380g9_kit as kit
from machines import indigo2_layout as lay
from machines.dim8100_live import tag
from machines.ibm_live import gather

GREEN, AMBER = "#6fdc3c", "#ffa31a"
ABOUT = {
    "lamp_power": {"on": GREEN, "amber": AMBER},
    "lamp_cd": {"on": "#ffb020"},
    **{f"lamp_{n}": {"on": "#b4e61e"} for n in ("num", "caps", "scroll")},
    "door_front": {"name": "Drive door", "open": {"axis": (1, 0, 0), "deg": 108, "time": 1.0}},
    "tray_cd": {"name": "CD tray", "open": {"move": (0, -132, 0), "time": 1.4}, "behind": "door_front"},
    "button_cd": {"press": (0, 1.0, 0), "works": "tray_cd"},
    "button_power": {"press": (0, 1.6, 0)},
}
Y = lay.CD_Y
LONG = 150.0


def controls(groups, at):
    y, z = lay.HINGE
    return gather(groups, ABOUT, {"door_front": (at[0], at[1] + y, at[2] + z)})


def tray(m):
    """What slides out: door with its long finger dish, tray with two steps for a disc and the slot of the laser."""
    x0, x1, z0, z1 = lay.CD_DOOR
    cx = (x0 + x1) / 2
    dish = kit.rect(cx - 25, cx + 25, z0 + 7.2, z0 + 11.4, 2.0, 3)
    face = kit.rect(x0 + 0.3, x1 - 0.3, z0 + 0.3, z1 - 0.3, 0.6, 2)
    door = [kit.sheet("cddoor", face, [dish], Y - 1.4, Y + 2.0, m["cddoor"])]
    door.append(kit.block("cddish", cx - 26, cx + 26, Y + 0.6, Y + 2.0, z0 + 6.6, z0 + 12.0, m["cddoor"]))
    mid, top, cy = cx, z0 + 9.0, Y + 2 + 66.0
    t = m["tray"]
    body = kit.block("fill_tray", mid - 64.0, mid + 64.0, Y + 1.9, Y + LONG, z0 + 1.4, top, t)
    geo.cut(body, [geo.cylinder("s", 60.6, top - 1.6, top + 3, "z", None, (mid, cy), 56)], t)
    geo.cut(body, [geo.cylinder("s", 40.6, top - 3.0, top + 3, "z", None, (mid, cy), 40)], t)
    slot = [(mid + 15 * math.cos(q), cy + 15 * math.sin(q)) for q in (math.pi * i / 10 for i in range(10, 21))]
    slot += [(mid + 15, cy + 58), (mid - 15, cy + 58)]
    geo.cut(body, [geo.prism("s", slot, "z", z0 - 1, top + 3, None)], t)
    return [*door, body]


def drive(m, arts):
    """(what slides out, what stays) of the CD-ROM drive behind the door."""
    k = m["cdface"]
    x0, x1, z0, z1 = lay.CD
    d, w, lp, e = lay.CD_DOOR, lay.WHEEL, lay.LAMP, lay.EJECT
    holes = [
        kit.rect(*d, 0.8, 2),
        kit.disc(*lay.JACK, 2.9, 18),
        kit.rect(*w),
        kit.rect(*lp),
        kit.rect(e[0] - 0.3, e[1] + 0.3, e[2] - 0.3, e[3] + 0.3),
        kit.disc(*lay.PIN, 1.0, 10),
    ]
    still = [
        kit.sheet("cdface", kit.rect(x0, x1, z0, z1, 0.8, 2), holes, Y, Y + 3.4, k, back=True),
        kit.sheet(
            "cdwall",
            kit.rect(d[0] - 1.5, d[1] + 1.5, d[2] - 1.5, d[3] + 1.0),
            [kit.rect(*d)],
            Y + 3.0,
            Y + 14,
            m["dark"],
            rim=False,
        ),
        kit.block("cddark", d[0] - 2, d[1] + 2, Y + 3.0, Y + 3.4, z0 + 1, d[2] - 1.6, m["dark"]),
        kit.turned(
            "cdjack",
            [(2.8, Y + 3), (2.8, Y + 0.4), (1.8, Y + 0.4), (1.8, Y + 3)],
            m["dark"],
            *lay.JACK,
            16,
            False,
            False,
        ),
        wheel(m, w),
    ]
    lamp = kit.block("cdlamp", lp[0] + 0.1, lp[1] - 0.1, Y + 0.1, Y + 2.8, lp[2] + 0.1, lp[3] - 0.1, m["print"], 0.2)
    still += tag("lamp_cd", kit.paint(lamp, m, arts, "cdoff"))
    still += tag("button_cd", kit.block("cdeject", e[0], e[1], Y - 0.7, Y + 3.0, e[2], e[3], k, 0.4))
    still += tag(
        "button_cd", kit.ink(m, arts, "m_eject", 2.4, ((e[0] + e[1]) / 2, Y - 0.78, (e[2] + e[3]) / 2), (1, 0, 0))
    )
    logo = kit.ink(m, arts, "m_disc", 4.6, (d[0] + 11.0, Y - 1.48, d[3] - 6.0), (1, 0, 0))
    well = kit.block("fill_well", d[0] - 0.4, d[1] + 0.4, Y + 6, Y + LONG + 10, d[2] - 0.6, d[3] + 0.4, m["dark"])
    geo.cut(
        well, [kit.block("s", d[0] - 0.2, d[1] + 0.2, Y + 2, Y + LONG + 8, d[2] - 0.4, d[3] + 0.2, None)], m["dark"]
    )
    around = kit.sheet(
        "fill_around",
        kit.rect(lay.CD_HOLE[0] - 4, lay.CD_HOLE[1] + 4, 73.0, 123.5),
        [kit.rect(x0, x1, z0, z1)],
        Y + 6,
        Y + 6.4,
        m["dark"],
        rim=False,
    )
    out = tag("tray_cd", *tray(m), logo)
    return out, [*still, around, *under(m, arts), well]


def under(m, arts):
    """Yellow lever of the drive's sled, seen below the drive."""
    lever = [(4.0, Y + 6.0), (8.0, Y - 0.6), (22.0, Y - 2.4), (30.0, Y - 0.6), (32.0, Y + 6.0)]
    return [kit.paint(geo.prism("lever", lever, "z", 77.6, 79.4, m["print"], 0.4), m, arts, "sled")]


def wheel(m, at):
    """Edge of the volume wheel in its slot."""
    x0, x1, z0, z1 = at
    cx, r = (x0 + x1) / 2, 7.4
    pts = []
    for i in range(25):
        t = math.radians(-90 - 54 + 108 * i / 24)
        q = r - 0.35 * (i % 2)
        pts.append((cx + q * math.cos(t), Y + 5.4 + q * math.sin(t)))
    return geo.prism("cdwheel", [*pts, (x1, Y + 4), (x0, Y + 4)], "z", z0 + 0.4, z1 - 0.4, m["wheel"])


__all__ = ["controls", "drive", "tag"]
