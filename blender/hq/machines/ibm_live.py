"""Gathers what lights and opens on the IBM desk sets (docs/lab/HQ-LIVE-PARTS.md): used by pc300pl_live, ps2m77_live and
valuepoint_live. The drawing code marks the objects of a control with `tag`; `gather` collects the marks when everything
stands in its place."""

import math

import geo

from machines import valuepoint_modelm as kbd
from machines.dim8100_live import tag


def gather(groups, about, hinges):
    """The kit's "controls" from the tagged objects of {group: objects}. `about` {name: what the hall reads}; `hinges`
    {name: point}, the others get the middle of their own objects."""
    found = {}
    for group, obs in groups.items():
        for ob in obs:
            if name := ob.pop("control", None):
                found.setdefault(name, (group, []))[1].append(ob)
    if set(found) != set(about):
        raise ValueError(f"tagged and listed controls differ: {sorted(set(found) ^ set(about))}")
    out = {}
    for name, what in about.items():
        group, obs = found[name]
        co = [v.co for o in obs for v in o.data.vertices]
        middle = tuple((min(c[i] for c in co) + max(c[i] for c in co)) / 2 for i in range(3))
        out[name] = {"of": group, "parts": obs, "at": hinges.get(name, middle), **what}
    return out


def lock_lamps(m, arts):
    """Lenses over the three windows printed on the lamp panel of the Model M (valuepoint_art.lock_panel), in the colour of
    the print. In the frame of kbd.keyboard, to be placed with its parts."""
    u0, v0, u1, v1 = arts["vp_locks"][0]
    dark = u0 + (u1 - u0) * 5.5 / 76, v0 + (v1 - v0) * (1 - 17.25 / 21.5)
    x, y = kbd.FX + 21 * kbd.U, kbd.row_y(0) - kbd.U / 2
    z, up, a = kbd.on_deck(y)
    down = 21.5 / 2 - 17.25  # from the middle of the panel to the middle of the windows, along its slope
    out = []
    for i, name in enumerate(("num", "caps", "scroll")):
        ob = geo.box("klamp", (4.6, 1.9, 0.5), (0, 0, -0.35), m["plate"], 0.12, 1)
        kbd.uv(ob, dark)
        at = (x + 25.33 * i + 5.5 - 38, y - math.sin(math.radians(a)) + up[1] * down, z + 1.0 + up[2] * down)
        geo.move(ob, at, (a, 0, 0))
        out += tag(f"lamp_{name}", kbd.rise(ob))
    return out


__all__ = ["gather", "lock_lamps", "tag"]
