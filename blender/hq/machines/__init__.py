"""One file a machine: machines/<id>.py with `art(a)` (artwork rects, runs in the system
Python) and `build(a, arts)` (the kit, runs in Blender). Nothing here lists the machines.
A machine that comes apart also has `open_art(a)` and `open_kit(a, arts)`: see openable.py.
Desk frame: origin at the desk-top centre, front -Y, millimetres.
"""

import geo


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
