"""SGI Indy desk set; the model is in desk.py, what is inside the case in inside.py."""

from machines.indy.desk import indy as build
from machines.indy.desk import indy_art as art
from machines.indy.inside import indy_open as open_kit
from machines.indy.inside import indy_open_art as open_art

__all__ = ["art", "build", "open_art", "open_kit"]
