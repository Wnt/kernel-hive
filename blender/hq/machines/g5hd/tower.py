"""Tower of the Power Mac G5 dual 2.5 GHz (June 2004) with the GeForce 6800 Ultra DDL: the tower of `g5_tower`, but for the card slots.

The card takes the AGP slot and the PCI slot above it (Apple, "Apple Cinema Displays, Technology Overview", June 2004, p. 22), so two
of the three PCI covers are left and one wide bracket with two dual-link DVI sockets stands behind the lower two windows (picture p. 17)."""

import geo
import ports

from machines.g5 import tower as gt

DVI = (26.1, 73.0)  # middles of the sockets from the viewer's left edge of the slot zone


def named(ob):
    return ob.name.split(".")[0]


def bracket(m, arts):
    """The wide bracket and its sockets, all named agp_*."""
    w, _h, _cx, _cz = gt.zone(gt.REAR, gt.SLOTS)
    y = gt.face(gt.REAR) - 5.0
    left = gt.off(gt.REAR, gt.SLOTS[0], 0)[0]
    high, z = (gt.off(gt.REAR, 0, v)[2] for v in gt.CARD_V[2:])
    f = y - 1.4
    tall = high - z + 13.0
    out = [geo.prism("agp_bracket", geo.rrect(91.8, tall, 0.4, 2, left - 47.5, (high + z) / 2), "y", y - 2.4, f, m["steel"])]
    dv, o = geo.rrect(24.4, 8.8, 0.9, 1), geo.rrect(25.8, 10.2, 1.4, 1)
    for q in DVI:
        x = left - q
        out.append(ports.turned("agp_dvi", [(o, f), (o, f + 4.6), (dv, f + 4.6), (dv, f + 0.6)], m["steel"], x, z))
        out.append(ports.plate("agp_dvi_face", dv, x, z, f + 3.9, m["sheet"], arts["dvi"][0], (24.4, 8.8)))
        out += [ports.standoff(m, x + s * 16.6, z, f, 4.6, 2.5) for s in (-1, 1)]
    for ob in out:
        ob.name = "agp_" + named(ob).removeprefix("agp_")
        geo.move(ob, (0, 0, gt.UP))
    return out


def socket(i):
    """Place of the mating face of DVI socket `i` on the standing tower: (x, y, z)."""
    left = gt.off(gt.REAR, gt.SLOTS[0], 0)[0]
    return left - DVI[i], gt.face(gt.REAR) - 1.8, gt.off(gt.REAR, 0, gt.CARD_V[3])[2] + gt.UP


def tower(m, arts):
    """As g5_tower.tower."""
    mesh, body, door = gt.tower(m, arts)
    keep = []
    for ob in body:
        if named(ob).startswith(("agp_", "slot_cover_3")):
            geo.bpy.data.objects.remove(ob)
        else:
            keep.append(ob)
    return mesh, keep + bracket(m, arts), door
