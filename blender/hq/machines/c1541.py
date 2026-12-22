"""Commodore 1541, only the version that opens: `build.py -- c1541 <dir> --open`.

The closed drive belongs to the desk set of c64.py; the insides are in c1541_inside.py."""

from c64 import c64_art as art
from c1541_inside import open_art, open_kit

__all__ = ["art", "open_art", "open_kit"]
