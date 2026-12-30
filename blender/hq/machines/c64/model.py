"""Commodore 64 desk set; the model is in desk.py, its insides in inside.py."""

from machines.c64.desk import c64 as build
from machines.c64.desk import c64_art as art
from machines.c64.inside import c64_open as open_kit
from machines.c64.inside import c64_open_art as open_art

__all__ = ["art", "build", "open_art", "open_kit"]
