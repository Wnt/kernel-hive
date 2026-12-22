"""Commodore 64 desk set; the model is in c64.py, its insides in c64_inside.py."""

from c64 import c64 as build
from c64 import c64_art as art
from c64_inside import c64_open as open_parts
from c64_inside import c64_open_art as open_art

__all__ = ["art", "build", "open_art", "open_parts"]
