"""What works on the c3700 set: the back light of the display, the lamp and the tray of the DVD drive, the power button, the lamps of
the keyboard (docs/lab/HQ-LIVE-PARTS.md). Sources: c3700.sources.md, "Lamps and parts that open".
"""

import math

import geo

from machines import c3700_layout as lay
from machines import dl380g9_kit as kit
from machines.dim8100_live import tag
from machines.ibm_live import gather

GREEN = "#4fe04a"
ABOUT = {
    "lamp_display": {"on": "#a8e022"},
    "lamp_cd": {"on": "#d8f01e"},
    "lamp_link": {"on": "#5fe04a"},
    "lamp_net": {"on": "#5fe04a"},
    **{f"lamp_{n}": {"on": GREEN} for n in ("caps", "num", "scroll")},
    "tray_cd": {"name": "DVD tray", "open": {"move": (0, -132, 0), "time": 1.4}},
    "button_cd": {"press": (0, 1.0, 0), "works": "tray_cd"},
    "button_power": {"press": (0, 1.8, 0.4)},
}
LONG = 150.0
Y = lay.FACE


def controls(groups):
    return gather(groups, ABOUT, {})


def tray(m):
    """What slides out: door, tray with its two steps for a disc, slot of the laser from the hub to the rear."""
    x0, x1, z0, z1 = lay.DOOR
    door = kit.sheet(
        "cddoor", kit.rect(x0 + 0.4, x1 - 0.4, z0 + 0.4, z1 - 0.4, 0.6, 2), [], Y - 0.7, Y + 3.0, m["beige"], back=True
    )
    mid, top, cy = (x0 + x1) / 2, z0 + 9.6, Y + 3 + 66.0
    t = m["tray"]
    body = kit.block("fill_tray", mid - 64.5, mid + 64.5, Y + 2.9, Y + LONG, z0 + 1.6, top, t)
    geo.cut(body, [geo.cylinder("s", 60.6, top - 1.6, top + 3, "z", None, (mid, cy), 56)], t)
    geo.cut(body, [geo.cylinder("s", 40.6, top - 3.0, top + 3, "z", None, (mid, cy), 40)], t)
    slot = [(mid + 15 * math.cos(q), cy + 15 * math.sin(q)) for q in (math.pi * i / 10 for i in range(10, 21))]
    slot += [(mid + 15, cy + 58), (mid - 15, cy + 58)]
    geo.cut(body, [geo.prism("s", slot, "z", z0 - 1, top + 3, None)], t)
    return [door, body]


def drive(m, arts):
    """(what slides out, what stays) of the DVD drive in the upper bay."""
    k = m["beige"]
    x0, x1, z0, z1 = lay.CD
    d, w, lp, e = lay.DOOR, lay.WHEEL, lay.LAMP, lay.EJECT
    eject = [(e[0], e[3]), (e[0], e[2] + 0.9), (e[0] + 0.9, e[2]), (e[1] - 0.9, e[2]), (e[1], e[2] + 0.9), (e[1], e[3])]
    grown = [(a + (0.35 if a > 40 else -0.35), b + (0.35 if b > 315 else -0.35)) for a, b in eject]
    holes = [
        kit.rect(*d, 0.8, 2),
        kit.disc(*lay.JACK, 3.1, 18),
        kit.rect(*w),
        kit.rect(*lp),
        grown,
        kit.disc(*lay.PIN, 1.1, 10),
    ]
    still = [
        kit.sheet("cdface", kit.rect(x0, x1, z0, z1, 0.8, 2), holes, Y, Y + 3.4, k),
        kit.sheet(
            "cddark",
            kit.rect(x0 + 1, x1 - 1, z0 + 1, z1 - 1),
            [kit.rect(d[0] - 0.5, d[1] + 0.5, d[2] - 0.5, d[3] + 0.5)],
            Y + 3.0,
            Y + 3.6,
            m["dark"],
            rim=False,
        ),
        kit.sheet(
            "cdwall",
            kit.rect(d[0] - 1.5, d[1] + 1.5, d[2] - 1.5, d[3] + 1.0),
            [kit.rect(*d)],
            Y + 3.0,
            Y + 14,
            m["dark"],
            rim=False,
        ),
        kit.turned(
            "cdjack",
            [(3.0, Y + 3), (3.0, Y + 0.7), (1.9, Y + 0.7), (1.9, Y + 3)],
            m["dark"],
            *lay.JACK,
            16,
            False,
            False,
        ),
        wheel(m, w),
    ]
    still.append(
        kit.paint(
            kit.block("cdlamp", lp[0] + 0.1, lp[1] - 0.1, Y + 0.1, Y + 2.8, lp[2] + 0.1, lp[3] - 0.1, m["print"], 0.2),
            m,
            arts,
            "cdoff",
        )
    )
    tag("lamp_cd", still[-1])
    still += tag("button_cd", geo.loft("cdeject", [geo.xz(eject, q) for q in (Y + 3.0, Y - 0.4)], k, False, True))
    for n, cx, cz, h in (
        ("dvd", 40.3, 335.8, 9.0),
        ("disc", 12.7, 313.9, 6.7),
        ("phones", -68.6, 320.9, 4.0),
        ("wedge", -49.0, 320.0, 2.2),
        ("eject", 40.4, 321.0, 1.5),
    ):
        r, asp = arts[n]
        y = Y - 0.78 if n == "dvd" else Y - 0.08
        still.append(geo.decal("d_" + n, h * asp, h, (cx, y, cz), (1, 0, 0), (0, 0, 1), m["decal"], r))
    tag("tray_cd", next(o for o in still if o.name.startswith("d_dvd")))
    well = kit.block("fill_well", d[0] - 0.4, d[1] + 0.4, Y + 6, Y + LONG + 10, d[2] - 0.6, d[3] + 0.4, m["dark"])
    geo.cut(
        well, [kit.block("s", d[0] - 0.2, d[1] + 0.2, Y + 2, Y + LONG + 8, d[2] - 0.4, d[3] + 0.2, None)], m["dark"]
    )
    return tag("tray_cd", *tray(m)), [*still, well]


def wheel(m, at):
    """Edge of the volume wheel in its slot."""
    x0, x1, z0, z1 = at
    cx, r = (x0 + x1) / 2, 8.6
    pts = []
    for i in range(25):
        t = math.radians(-90 - 52 + 104 * i / 24)
        q = r - 0.3 * (i % 2)
        pts.append((cx + q * math.cos(t), Y + 7.8 + q * math.sin(t)))
    return geo.prism("cdwheel", [*pts, (x1, Y + 4), (x0, Y + 4)], "z", z0 + 0.4, z1 - 0.4, m["wheel"])


__all__ = ["controls", "drive", "tag"]
