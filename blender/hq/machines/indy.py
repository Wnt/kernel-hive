"""SGI Indy desk set; the model is in indy.py, what is inside the case in indy_inside.py."""

from indy import indy as build
from indy import indy_art as art
from indy_inside import indy_open as open_kit
from indy_inside import indy_open_art as open_art

__all__ = ["art", "build", "open_art", "open_kit"]
