"""Measures shared by the modules of the Xserve G4 (Slot Load, early 2003).

Server frame as in xserve_kit.py: middle x = 0, front of the bezel y = F, underside z = 0, millimetres. x and z were read from the
straight photos of the front and the rear in Apple's data sheet of March 2003 (SCALED); the front shares its row of controls with the
later Xserve within half a millimetre, so xserve_front's places hold. Rear places are given as `u`, to the viewer's right: x = -u."""

import math

import geo

from machines import cinema23_art
from machines.g5_art import SWATCH as DESK
from machines.xserve_kit import SWATCH as OLD
from machines.xserve_kit import (
    F,
    block,
    disc,
    fix,
    hexagon,
    knurled,
    lathe,
    rect,
    ring,
    rounded_u,
    sheet,
    swatch_uv,
    well,
)

W, D, H = 447.0, 711.0, 44.0
B = F + D
FLOOR = B - 1.6  # the chassis' own rear plate, just inside the edge of the cover
SX = 220.4  # outside of the chassis walls
BACK, RIGHT, UPW = (-1, 0, 0), (1, 0, 0), (0, 0, 1)

SWATCH = OLD | DESK | cinema23_art.SWATCH | {
    "shell": "#c9cdd0", "arm": "#bcc1c4", "gasket": "#1a1b1d", "lip": "#1b1c1e", "cup": "#8e9496", "spring": "#e3e4e1", "blade": "#d9d8d2",
    "fcage": "#cfcfc9", "svid": "#15161a", "fccable": "#1d1e21", "hub": "#d8dadb", "dimple": "#c6c4b4", "slotgrey": "#8f9698",
}  # fmt: skip


def seen(u0, u1, z0, z1, r=0.0, seg=2):
    """Rectangle given as one sees it from behind, counter-clockwise in x."""
    w, h, cx, cz = u1 - u0, z1 - z0, -(u0 + u1) / 2, (z0 + z1) / 2
    return geo.rrect(w, h, r, seg, cx, cz) if r else rect(-u1, -u0, z0, z1)


def slab(name, u0, u1, y0, y1, z0, z1, mat, r=0.0):
    return block(name, -u1, -u0, y0, y1, z0, z1, mat, r)


def screw_head(m, arts, name, x, z, y, s, r, ln, neck=2.6):
    """Captive screw with a knurled head of any size; s = -1 looks to the front, 1 to the rear."""
    a, b = y + s * neck, y + s * (neck + ln)
    out = [
        lathe(name + "_neck", [(r * 0.8, y), (r * 0.8, a)], m["nickel"], x, z, 20, False, False),
        knurled(name + "_knurl", m, arts, x, z, r, a, b),
    ]
    out.append(lathe(name + "_foot", [(r * 0.75, a), (r, a)], m["nickel"], x, z, 20, False, False))
    out.append(lathe(name + "_face", [(r, b), (r - 0.5, b + s * 0.6)], m["steel"], x, z, 24, False, True))
    for o in out:
        fix(o, (x, (a + b) / 2, z))
    for n, w in (("spun", 1.72), ("phillips", 0.62)):
        out.append(
            geo.decal(
                "d_" + n,
                w * r,
                w * r,
                (x, b + s * (0.64 if n == "spun" else 0.67), z),
                (-s, 0, 0),
                UPW,
                m["decal"],
                arts[n][0],
            )
        )
    return out


__all__ = ["B", "BACK", "D", "F", "FLOOR", "H", "RIGHT", "SWATCH", "SX", "UPW", "W", "block", "disc", "fix", "geo", "hexagon", "lathe", "math", "rect", "ring",
           "rounded_u", "screw_head", "seen", "sheet", "slab", "swatch_uv", "well"]  # fmt: skip
