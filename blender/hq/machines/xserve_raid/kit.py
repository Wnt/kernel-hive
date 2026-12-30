"""Measures and small parts shared by the modules of the Xserve RAID (SFP version of January 2004).

Frame: middle x = 0, front of the bezel y = F, underside z = 0, millimetres; `d` is the distance behind the bezel's front. The frame is
that of the Xserve modules, so that both stand in one rack with one offset. x and z of the front were read from a straight photo squared to
482.6 mm over the ears, those of the rear from the photo and the drawing in Apple's guides; rear places are given as `u`, to the viewer's right."""

import math

import geo

from machines.dl380g9.kit import block, disc, rect, sheet
from machines.xserve.kit import F, fix, lathe, ring, swatch_uv, well

EAR, H = 241.3, 133.0
D = 467.0
B = F + D
THICK = 8.4  # bezel
WALL, SKIN = 220.2, 1.2  # outside of the side walls, their sheet
TOP = 130.6  # of the cover
FACE = F + 451.0  # rear faces of the modules
BACK, RIGHT, UP = (-1, 0, 0), (1, 0, 0), (0, 0, 1)

SWATCH = {
    "black": "#08090a", "dark": "#141618", "sock": "#33363a", "plastic": "#42484c", "cap": "#3b4044", "lens": "#23272a", "lens_g": "#8fa695", "lens_c": "#c3c7c8",
    "nickel": "#cdc9bf", "zinc": "#aeb0af", "disk": "#c6c8c8", "tin": "#c4c7c7", "fan": "#1f2224", "lever": "#d9dcda", "claw": "#a8adae", "inlet": "#202326",
    "plate": "#d3d6d7", "white": "#e6e8e8", "field": "#d3d6d7", "latch": "#17191a", "gold": "#b99a55", "bright": "#d4d2cc", "pcb": "#1d4b36", "beige": "#cfc8b4",
}  # fmt: skip


def dep(d):
    return F + d


def seen(u0, u1, z0, z1, r=0.0, seg=2):
    """Rectangle given as one sees it from behind."""
    return rect(-u1, -u0, z0, z1, r, seg)


def slab(name, u0, u1, y0, y1, z0, z1, mat, r=0.0, seg=1):
    return block(name, -u1, -u0, y0, y1, z0, z1, mat, r, seg)


def turned(name, stations, mat, x, z, n=12, cap=True):
    """Turned part along y: [(radius, y), ...], the open end first."""
    ob = lathe(name, stations, mat, x, z, n, False, cap)
    a, b = stations[0][1], stations[-1][1]
    return fix(ob, (x, a if abs(a - b) > 0.2 else a - (0.5 if b >= a else -0.5), z))


def lens(m, arts, x, z, y, s=-1, r=0.8, colour="lens", n=8, h=0.8):
    """Lens of a lamp whose tip is at y and looks along s."""
    ob = turned("lens", [(r, y - s * h), (r, y - s * 0.12), (r * 0.65, y)], m["sheet"], x, z, n)
    return swatch_uv(ob, m, arts, colour)


def mark(m, arts, name, h, x, z, y, right=RIGHT, mat="decal"):
    r, asp = arts[name]
    return geo.decal("d_" + name, h * asp, h, (x, y, z), right, UP, m[mat], r)


def picture(m, arts, name, w, h, at, right, up=UP, mat="sheet"):
    return geo.decal("p_" + name, w, h, at, right, up, m[mat], arts[name][0])


def cross(m, arts, x, z, y, s, r=2.6, mat="nickel"):
    """Phillips screw with a round head on a face at y."""
    ob = turned("screw", [(r, y - s * 0.2), (r, y + s * 0.6), (r * 0.7, y + s * 1.1)], m[mat], x, z, 12)
    return [ob, mark(m, arts, "phillips", r * 1.3, x, z, y + s * 1.14, BACK if s > 0 else RIGHT)]


def tag(parts, name):
    """Remember with which part of the open version these objects leave."""
    for o in parts:
        o["part"] = name
    return parts


def hex_rows(us, zs):
    return [(u, z) for z in zs for u in us]


__all__ = ["B", "BACK", "D", "EAR", "F", "FACE", "H", "RIGHT", "SKIN", "SWATCH", "THICK", "TOP", "UP", "WALL", "block", "cross", "dep", "disc", "fix", "geo", "hex_rows", "lathe",
           "lens", "mark", "math", "picture", "rect", "ring", "seen", "sheet", "slab", "swatch_uv", "tag", "turned", "well"]  # fmt: skip
