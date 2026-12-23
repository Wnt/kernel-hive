"""DEC PDP-11/70 without its terminal: the two racks and the empty table of pdp1170.py, same frame, same
panels (steps 1-6 there). The VT100 is its own model, set on the table through "with" in the .json.

The build wants one part as `glass`, kept out of the groups. There is no tube here, so a real part takes
the place: the lit WRITE PROT key of disk unit 0, which glows by itself, needs no shading bake and moves
with no panel. Nothing is added to the scene.

The opened version (`open_art`, `open_kit`): pdp1170_racks_inside.py."""

from machines import pdp1170, pdp1170_art


def art(a):
    return pdp1170_art.artwork(a)


def build(a, arts):
    return {**pdp1170.build(a, arts, desk_set=False), "far_size": 2048}


def open_art(a):
    from machines import pdp1170_racks_inside_art

    return pdp1170_racks_inside_art.artwork(a)


def open_kit(a, arts):
    from machines import pdp1170_racks_inside

    return pdp1170_racks_inside.open_kit(a, arts)
