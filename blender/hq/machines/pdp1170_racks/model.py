"""DEC PDP-11/70 without its terminal: the two racks and the empty table of pdp1170/model.py, same frame, same
panels (steps 1-6 there). The VT100 is its own model, set on the table through "with" in the .json.

Lamps and the cartridge cover that opens: live.py.

The opened version (`open_art`, `open_kit`): inside.py."""

from machines.pdp1170 import art as pdp1170_art, model as pdp1170


def art(a):
    return pdp1170_art.artwork(a)


def build(a, arts):
    return {**pdp1170.build(a, arts, desk_set=False), "far_size": 2048}


def open_art(a):
    from machines.pdp1170_racks import inside_art as pdp1170_racks_inside_art

    return pdp1170_racks_inside_art.artwork(a)


def open_kit(a, arts):
    from machines.pdp1170_racks import inside as pdp1170_racks_inside

    return pdp1170_racks_inside.open_kit(a, arts)
