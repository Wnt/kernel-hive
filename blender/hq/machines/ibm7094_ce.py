"""The customer engineer's panel at the right of the upright face, and the door that hides it."""

from machines import ibm7094_art as pic
from machines import ibm7094_layout as lay
from machines import ibm7094_live as live
from machines.ibm7094_case import face
from machines.ibm7094_kit import mark

C = lay.C


def engineer(d):
    """What the door hides: the customer engineer's panel, its lamps, toggles and two buttons."""
    x0, x1, y0, y1 = lay.CE
    w, h = x1 - x0 - 16, y1 - y0 - 16
    fr = lambda k, x=0, y=0, z=0: face(k, x0 + 8 - C + x, lay.vy(y1) + 8 + h - y, -27 + z)  # noqa: E731
    k = d.kit()
    face(k, (x0 + x1) / 2 - C, (lay.vy(y0) + lay.vy(y1)) / 2, -27)
    k.slab(0.8 - w / 2, w / 2 - 0.8, 0.8 - h / 2, h / 2 - 0.8, -2, 0, "dark")
    k.label("engineer", w - 1.6, h - 1.6, 0, 0, 0.1)
    for x, y, up in (
        (24, 197, 0),
        (62, 197, 0),
        (102, 197, 0),
        (24, 245, 0),
        (62, 245, 0),
        (198, 49, 0),
        (144, 98, 1),
        (198, 189, 1),
    ):
        fr(k, x, y)
        k.tube([(6, 0), (6, 1.8), (4.6, 2.4), (3.6, 2.6), (3.6, 6)], "steel", "z", 8)
        keep = k.m.copy()
        k.m = k.m @ k.m.Rotation(0.42 if not up else -0.42, 4, "X")
        k.tube([(1.3, 5), (2.2, 17), (1.6, 18.6)], "steel", "z", 6)
        k.m = keep
    for x, y in ((156, 192), (156, 237)):
        fr(k, x, y)
        k.slab(-11, 11, -11, 11, 0, 12, "black", 2)
    for x, y in ((102, 245), (198, 242)):
        fr(k, x, y)
        k.tube([(7, 0), (7, 2.2), (5, 3), (4, 1)], "steel", "z", 10)
    for x in (124, 144):
        for y in (45.5, 64, 139, 163) if x == 144 else (45.5, 64, 91, 114, 139, 163):
            fr(k, x, y)
            k.tube([(4, 0), (4, 0.4)], "void", "z", 8)
    d.add(k, "engineer")
    for y, names in zip(pic.CEY, live.CE, strict=True):
        for x, n in zip(pic.CEX, names, strict=True):
            d.lamp(lambda kk, x=x, y=y: fr(kk, x, y), n)


def door(d):
    """The plain grey door over it, hinged at its right edge."""
    x0, x1, y0, y1 = lay.CE
    k = d.kit()
    face(k, (x0 + x1) / 2 - C, (lay.vy(y0) + lay.vy(y1)) / 2)
    w, h = (x1 - x0) / 2, (y1 - y0) / 2
    k.slab(-w, w, -h, h, 0.6, 8, "dark", 0.8)
    for a, b, c, e in (
        (-w + 10, w - 10, -h + 10, -h + 13),
        (-w + 10, w - 10, h - 13, h - 10),
        (-w + 10, -w + 13, -h + 13, h - 13),
        (w - 13, w - 10, -h + 13, h - 13),
    ):
        k.slab(a, b, c, e, -8, 0.6, "gate")
    mark(d.add(k, "cedoor"), "door_ce")
