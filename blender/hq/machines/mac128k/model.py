"""Macintosh 128K desk set; the model is in desk.py, its insides in inside.py."""

from machines.mac128k.desk import mac128k as build
from machines.mac128k.desk import mac128k_art as art
from machines.mac128k.inside import open_art, open_kit

__all__ = ["art", "build", "open_art", "open_kit"]
