"""Carriers in the Symbolics 3600 seen only when it is opened. Their shapes are ESTIMATES."""

from machines import symbolics3600_layout as lay
from machines.symbolics3600_shape import slab

SHELF_Z = 453.0


def shelf(m):
    """Carrier of the supplies over the drive, part of the frame."""
    out = [slab("supply_shelf", -240, 240, 72, 300, SHELF_Z - 3, SHELF_Z, m["zinc"])]
    return out + [slab("supply_shelf", -240, 240, 298, 300, SHELF_Z - 18, SHELF_Z - 3, m["zinc"])]


def panel_foot(m):
    """Two angles that carry the front panel on the roof of the inner cabinet."""
    y = lay.RECESS_Y
    out = []
    for x in (-235.0, 240.0):
        out += [
            slab("panel_foot", x - 14, x + 14, y + 5, y + 7, lay.DOOR + 0.2, 1530, m["zinc"]),
            slab("panel_foot", x - 14, x + 14, y + 5, y + 46, lay.DOOR + 0.2, lay.DOOR + 2.2, m["zinc"]),
        ]
    return out


__all__ = ["panel_foot", "shelf"]
