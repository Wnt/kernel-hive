"""Commodore 1541, only the version that opens: `build.py -- c1541 <dir> --open`.

The closed drive belongs to the desk set of c64/desk.py; the insides are in inside.py."""

from machines.c64.desk import c64_art as art
from machines.c1541.inside import open_art, open_kit

__all__ = ["art", "open_art", "open_kit"]
