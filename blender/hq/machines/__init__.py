"""One folder a machine: machines/<id>/model.py with `art(a)` (artwork rects, runs in the system
Python) and `build(a, arts)` (the kit, runs in Blender). Nothing here lists the machines.
A machine that comes apart also has `open_art(a)` and `open_kit(a, arts)`: see openable.py.
Beside model.py stand the machine's other modules (case.py, art.py, open.py), spec.json, sources.md and its own pictures.
shared/ holds what several machines have: displays, mice, drives.
Desk frame: origin at the desk-top centre, front -Y, millimetres.
"""

import importlib
import os

import geo


def find(name):
    """The module that builds `name`: a machine's model.py, or a unit beside it (gt40_keyboard is gt40/keyboard.py)."""
    here, cut = os.path.dirname(os.path.abspath(__file__)), len(name)
    if os.path.exists(f"{here}/{name}/model.py"):
        return importlib.import_module(f"machines.{name}.model")
    while (cut := name.rfind("_", 0, cut)) > 0:
        if os.path.exists(f"{here}/{name[:cut]}/{name[cut + 1:]}.py"):
            return importlib.import_module(f"machines.{name[:cut]}.{name[cut + 1:]}")
    return importlib.import_module(f"machines.shared.{name}")


def place(parts, loc, rz=0.0):
    for p in parts:
        geo.move(p, loc, (0, 0, rz))
    return parts


def paint(mat):
    return mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value[:]


def merge(parts, swaps):
    """Fold near-identical materials together inside one group: each one is a draw call."""
    names = {old.name: new for old, new in swaps}
    for ob in parts:
        for i, mat in enumerate(ob.data.materials):
            if mat and mat.name in names:
                ob.data.materials[i] = names[mat.name]
