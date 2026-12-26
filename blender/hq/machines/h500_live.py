"""The lamps of the H500 build (docs/lab/HQ-LIVE-PARTS.md): the ring of the power button and the drive lamp of the case, the
coloured lights of the builder's fans, memory and pump, the lamp of the monitor and the lock lamps of the keyboard. Nothing on
this machine opens: the case has no drive bay to the outside. Sources: h500.sources.md, "Lamps".

A coloured light runs through many colours and a lamp has only one, so it is cut into short lengths, a lamp each. They are named
lamp_<what>_<n>_power, since they are lit as long as the machine is on.
"""

import math

try:
    import geo
    from machines.h500_art import MARK, MARK_W
except ImportError:  # the art stage needs none of this
    geo = None

WHITE = "#f2f4ff"
PINK, LILAC, BLUE, SKY, PALE = (232, 96, 214), (170, 140, 255), (60, 96, 255), (90, 200, 250), (214, 226, 250)
RINGS = {
    "rearfan": (LILAC, PINK, LILAC, PALE, BLUE, SKY, BLUE, LILAC, LILAC),
    "topfan": (LILAC, BLUE, SKY, BLUE, LILAC, PINK, LILAC, BLUE, LILAC),
}
RAMS = [(0.93, 0.86), (0.56, 0.42), (0.17, 0.10), (0.24, 0.13)]  # colours of the four sticks, top and bottom
RING_N, RAM_N, PUMP_N = 10, 5, 15


def hue(t):
    """The colour wheel of the photo's rings: 0..1 -> bright, slightly washed RGB."""
    r = [0.5 + 0.5 * math.cos(2 * math.pi * (t - q)) for q in (0, 1 / 3, 2 / 3)]
    return tuple(round(255 * (0.16 + 0.84 * x**0.8)) for x in r)


def ramp(stops, t):
    t *= len(stops) - 1
    i = min(int(t), len(stops) - 2)
    return tuple(round(p + (q - p) * (t - i)) for p, q in zip(stops[i], stops[i + 1], strict=True))


def _lamps():
    out = {"lamp_power": "#b0b8ff", "lamp_hd": WHITE, "lamp_monitor": WHITE}
    out |= {f"lamp_{q}": WHITE for q in ("num", "caps", "scroll")}
    more = {}
    for fan, stops in RINGS.items():
        more |= {f"{fan}_{i}": ramp(stops, (i + 0.5) / RING_N) for i in range(RING_N)}
    for s, (a, b) in enumerate(RAMS):
        more |= {f"memory{s + 1}_{i}": hue(a + (b - a) * (i + 0.5) / RAM_N) for i in range(RAM_N)}
    more |= {f"pump_{i}": hue(0.36 + 0.62 * (((i + 0.5) / PUMP_N + 0.12) % 1)) for i in range(PUMP_N)}
    more["pumpmark"] = (240, 92, 56)
    return out | {f"lamp_{k}_power": "#{:02x}{:02x}{:02x}".format(*c) for k, c in more.items()}


LAMPS = _lamps()


def tag(name, *obs):
    """These objects are (part of) the control `name`."""
    for ob in obs:
        ob["control"] = name
    return list(obs)


def controls(groups, lamps, parts=None, hinges=None):
    """The kit's "controls" from the tagged objects of {group: objects}: `lamps` {name: colour, or its words}, `parts` {name: words},
    `hinges` {name: point}; without a hinge `at` is the middle. Every name must be there, and no tag may be left over."""
    found = {}
    for group, obs in groups.items():
        for ob in obs:
            if name := ob.pop("control", None):
                found.setdefault(name, (group, []))[1].append(ob)
    words = {k: v if isinstance(v, dict) else {"on": v} for k, v in lamps.items()} | (parts or {})
    if found.keys() != words.keys():
        raise ValueError(f"controls without objects or words: {sorted(found.keys() ^ words.keys())}")
    out = {}
    for name, about in words.items():
        group, obs = found[name]
        co = [ob.matrix_world @ v.co for ob in obs for v in ob.data.vertices]
        middle = tuple((min(c[i] for c in co) + max(c[i] for c in co)) / 2 for i in range(3))
        out[name] = {"of": group, "parts": obs, "at": (hinges or {}).get(name, middle), **about}
    return out


def lengths(ob, name, n, along):
    """Cut `ob` by its faces into n lamps lamp_<name>_<i>_power: along(point) runs 0..1 over the whole light."""
    out = []
    for i in range(n):
        p = ob.copy()
        p.data = ob.data.copy()
        geo.bpy.context.collection.objects.link(p)
        bm = geo.bmesh.new()
        bm.from_mesh(p.data)
        far = [f for f in bm.faces if min(int(along(f.calc_center_median()) * n), n - 1) != i]
        geo.bmesh.ops.delete(bm, geom=far, context="FACES")
        bm.to_mesh(p.data)
        bm.free()
        out += tag(f"lamp_{name}_{i}_power", p)
    geo.bpy.data.objects.remove(ob)
    return out


def fan_ring(ob, fan):
    return lengths(ob, fan, RING_N, lambda c: (math.atan2(c.y, c.x) / (2 * math.pi)) % 1.0)


def stick(ob, i, top, long):
    """The light bar of memory stick i, cut across at equal lengths from its upper end."""
    bm = geo.bmesh.new()
    bm.from_mesh(ob.data)
    for k in range(1, RAM_N):
        geo.bmesh.ops.bisect_plane(
            bm, geom=[*bm.verts, *bm.edges, *bm.faces], plane_co=(0, 0, top - long * k / RAM_N), plane_no=(0, 0, 1)
        )
    bm.to_mesh(ob.data)
    bm.free()
    return lengths(ob, f"memory{i + 1}", RAM_N, lambda c: min(1, max(0, (top - c.z) / long)))


def pump(x, centre, paint_ring, paint_mark):
    """The ring and the mark under the pump's dark mirror at depth x, seen from the glass; the painters give them their
    unlit paint. The drawing has 80 mm on 78."""
    k, out = 39 / 40, []
    cy, cz = centre

    def at(u, v):  # u to the viewer's right, v up
        return geo.Vector((x, cy - u * k, cz + v * k))

    for i in range(PUMP_N):
        a = [math.radians(200 - 360 * (i + j / 2) / PUMP_N) for j in range(3)]
        pts = [at(28.2 * math.cos(q), 28.2 * math.sin(q)) for q in a]
        pts += [at(26.9 * math.cos(q), 26.9 * math.sin(q)) for q in reversed(a)]
        out += tag(f"lamp_pump_{i}_power", paint_ring(geo.face("pumplight", pts, (-1, 0, 0), None)))
    s = 26.4 / MARK_W
    for g in MARK:
        pts = [at(-13.2 + a * s, 3.4 - b * s) for a, b in g]
        out += tag("lamp_pumpmark_power", paint_mark(geo.face("pumplight", pts, (-1, 0, 0), None)))
    return out


__all__ = ["LAMPS", "controls", "fan_ring", "lengths", "pump", "stick", "tag"]
