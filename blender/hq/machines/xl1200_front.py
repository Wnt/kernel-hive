"""Front of the Symbolics XL1200: badge, the panel with its two push switches, and the 3M tape unit standing on its side in the opening.

The User's Guide names the switches (figure 98) and says a cartridge is pushed in until it clicks and let out with a button; the photo shows
a slot without any door. Four small marks beside the slot are too blurred to read and are left out."""

import geo

from machines.dim8100_live import tag
from machines.xl1200_dim import DRIVE, FRONT, MID, OPENING, SWITCHES, slab

X0, X1, Z0, Z1 = SWITCHES
KEY = 19.5
KEYS = {"reset": 14.0 + 13.0, "power": 62.0 - 13.0}
SLOT = (10.3, 27.8, 466.0, 550.0)  # of the tape unit
BEZEL = (-5.5, 38.6)
EJECT = (34.0, 460.0)


def badge(m, arts):
    rect, aspect = arts["badge"]
    w = 86.0
    return [geo.decal("d_badge", w, w / aspect, (-62.0, FRONT - 0.12, 605.0), (1, 0, 0), (0, 0, 1), m["decal"], rect)]


def switches(m):
    """Black panel, two square keys, a window in the upper part of each. The power key stays in when it is on."""
    y = MID + 1.2
    out = [slab("sw_panel", X0 + 0.3, X1 - 0.3, y, y + 5, Z0 + 0.3, Z1 - 0.3, m["black"], 0.5, 2)]
    zc = (Z0 + Z1) / 2
    wells = [
        slab("c", x - KEY / 2 - 0.4, x + KEY / 2 + 0.4, y - 3, y + 3.5, zc - KEY / 2 - 0.4, zc + KEY / 2 + 0.4, None)
        for x in KEYS.values()
    ]
    geo.cut(out[0], wells, m["void"])
    for name, x in KEYS.items():
        f = y - (1.6 if name == "reset" else -0.6)
        key = slab("key", x - KEY / 2, x + KEY / 2, f, y + 4.5, zc - KEY / 2, zc + KEY / 2, m["cap"], 0.9, 3)
        lens = slab(
            "lens",
            x - 4.2,
            x + 4.2,
            f - 0.25,
            f + 1,
            zc + 2.6,
            zc + 5.4,
            m["redoff" if name == "reset" else "greenoff"],
            0.2,
            1,
        )
        if name == "power":
            out += tag("button_power", key) + tag("lamp_power", lens)
        else:
            out += tag("button_reset", key, lens)
    return out


def tape(m):
    """Half-height tape unit on its side at the left of the opening, a blank beside it."""
    y = DRIVE
    a, b, z0, z1 = OPENING
    x0, x1 = BEZEL
    s = SLOT
    face = slab("tape_face", x0 + 0.2, x1, y, y + 9, z0 + 0.4, z1 - 0.4, m["bezel"], 0.8, 2)
    geo.cut(face, [slab("c", s[0], s[1], y - 4, y + 8, s[2], s[3], None)], m["void"])
    out = [face, slab("tape_blank", x1 + 0.4, b - 0.2, y + 1.2, y + 6, z0 + 0.4, z1 - 0.4, m["blank"], 0.6, 2)]
    # guide at the right of the slot, bright in the photo, and the ramp at its lower end
    out.append(slab("tape_guide", s[1] - 5.6, s[1] - 4.2, y - 0.2, y + 7, s[2] + 2.5, s[3] - 1, m["rail"]))
    out.append(
        geo.prism(
            "tape_ramp",
            [(y - 1.4, s[2] - 1), (y + 7, s[2] - 1), (y + 7, s[2] + 7), (y - 1.4, s[2] + 1.2)],
            "x",
            s[0] + 3,
            s[1] - 0.2,
            m["clamp"],
        )
    )
    x, z = EJECT
    out += tag("button_eject", slab("eject", x - 2.6, x + 2.6, y - 1.8, y + 2, z - 2.1, z + 2.1, m["wwhite"], 0.6, 2))
    return out


def dark(m):
    """Closes the gap between the front cover and what stands behind it."""
    a, b, z0, z1 = OPENING
    return [slab("fill_front", a - 6, b + 6, DRIVE + 9.2, DRIVE + 9.8, z0 - 6, z1 + 6, m["void"])]


def far(m):
    """Switch panel and tape unit, flat, for the view from a distance."""
    y = FRONT - 0.2
    out = [slab("f", X0, X1, y, y + 1, Z0, Z1, m["black"])]
    a, b, z0, z1 = OPENING
    out.append(slab("f", a, b, y, y + 1, z0, z1, m["bezel"]))
    out.append(slab("f", SLOT[1] - 5.6, SLOT[1] - 4.2, y - 0.3, y + 1, SLOT[2], SLOT[3], m["wwhite"]))
    return out
