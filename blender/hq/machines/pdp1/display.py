"""DEC PDP-1, the Type 30 display as a unit of its own: the table with the display's electronics hung under it opens, the tube in its
hood stays closed (no picture shows it bare). The closed machine: model.py. The opened version: display_inside.py."""

from machines.pdp1 import model as pdp1


def art(a):
    return pdp1.art(a)


def build(a, arts):
    return pdp1.build(a, arts)


def open_art(a):
    from machines.pdp1 import display_art as pdp1_display_art

    return pdp1_display_art.artwork(a)


def open_kit(a, arts):
    from machines.pdp1 import display_inside as pdp1_display_inside

    return pdp1_display_inside.open_kit(a, arts)
