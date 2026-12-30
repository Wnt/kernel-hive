"""DECSYSTEM-2020 without its terminals: the KS10 cabinet with a table beside it (ks10.py). The hall sets
them from their own files, at the places given in spec.json, "with": the LA36 console on the floor and a
VT52 on the table. The console cable ends in the plug of the LA36's own cord. No picture tube here, so no `glass`."""

from machines.ks10_racks import art as ks10_art, ks10, live as ks10_racks_live
from machines.ks10_racks.inside import open_art, open_kit

__all__ = ["art", "build", "open_art", "open_kit"]


def art(a):
    return ks10_art.artwork(a) | {"live": ks10_racks_live.artwork(a)}


def build(a, arts):
    return ks10.cabinet(a, arts)
