"""Small parts every machine needs. Material keys used: decal, steel, dark."""

import geo


def mark(m, arts, name, h, at, right=(1, 0, 0), up=(0, 0, 1)):
    rect, asp = arts[name]
    return geo.decal("d_" + name, h * asp, h, at, right, up, m["decal"], rect)


def connector(m, x, z, w, h, y, inner="dark"):
    """D-sub style: steel surround, dark mating face, two jackscrews."""
    return [
        geo.box("shell", (w, 5, h), (x, y, z - h / 2), m["steel"], 1.4, 2),
        geo.box("face", (w - 4, 6, h - 4), (x, y + 0.6, z - h / 2 + 2), m[inner], 1.2, 2),
        *(geo.cylinder("j", 2.2, y - 2, y + 4.5, "y", m["steel"], (x + s * (w / 2 + 4), z), 6) for s in (-1, 1)),
    ]
