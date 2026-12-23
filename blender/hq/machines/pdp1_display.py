"""DEC PDP-1, the Type 30 display as a unit of its own: the table with the display's electronics hung under it opens, the tube in its
hood stays closed (no picture shows it bare). The closed machine: pdp1.py. The opened version: pdp1_display_inside.py."""

from machines import pdp1


def art(a):
    return pdp1.art(a)


def build(a, arts):
    return pdp1.build(a, arts)


def open_art(a):
    from machines import pdp1_display_art

    return pdp1_display_art.artwork(a)


def open_kit(a, arts):
    from machines import pdp1_display_inside

    return pdp1_display_inside.open_kit(a, arts)
