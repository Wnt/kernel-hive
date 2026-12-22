"""DECSYSTEM-2020 without its terminal: the KS10 cabinet with a table beside it (ks10.py). The hall sets the
VT100 from its own file on the table, at the place given in ks10_racks.json, "with"; the console cable ends
in that terminal's COMM. connector. No picture tube here, so the kit has no `glass`."""

from machines import ks10, ks10_art
from machines.ks10_racks_inside import open_art, open_kit

__all__ = ["art", "build", "open_art", "open_kit"]


def art(a):
    return ks10_art.artwork(a)


def build(a, arts):
    return ks10.cabinet(a, arts)
