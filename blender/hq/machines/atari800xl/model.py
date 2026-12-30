"""Atari 800XL (1983) for the station atari800xl, with its 1050 disk drive (shared/atari1050.py) on the peripheral lead and a
Fidelity 14 inch colour television (shared/tv_fidelity14.py) on the aerial lead. All sizes and their sources, part by part:
sources.md.

SCALED    computer 380.4 W x 212 D x 57 H mm without keys and feet, from a camera fit held by the 19.05 mm key pitch.

How the case comes apart (group "system"):
  panel_bus   the loose cover of the expansion connector: 40 mm straight back. Not needed for the rest.
  panel_top   the upper moulding, cream with the charcoal deck, the function keys and the cartridge flaps. Six screws
              underneath, then straight up, 110 mm.
  panel_keys  the keyboard with its plate (group "keys"): then straight up, 45 mm.
The sockets and the controller panel stay with the lower moulding. The room for the board is bay "system".
"""

import functools
import math

import geo
import keyboard as kb
import pipeline as pl
from commodore import rounded, swatch
from machines.atari800xl import art as prints
from machines.atari800xl import case
from machines.atari800xl import ports
from machines.shared import atari1050 as fd
from machines import paint, place
from machines.shared import tv_fidelity14 as tv
from machines.shared import tv_fidelity14_art as tvprints

try:
    import bmesh
except ImportError:  # the artwork is drawn outside Blender
    bmesh = None

AT_PC, AT_TV, AT_FD = (20, -345, 5.8), (-80, -48, 0), (232, -60, 0)


def art(a):
    return prints.artwork(a, tvprints.pictures(), tvprints.SWATCH)


def materials(a):
    g = {"grain": a}
    decals = f"{a}/atari800xl_decals.png"
    return {n: pl.material(n, "#%02x%02x%02x" % c, 0.55) for n, c in (prints.SWATCH | prints.INLAY).items()} | tv.materials(a, decals) | {
        "case": pl.material("case", prints.CREAM, 0.58, normal=0.2, **g),
        "cream": pl.material("cream", "#d0c8b0", 0.58, normal=0.2, **g),
        "deck": pl.material("deck", "#292624", 0.55, normal=0.18, **g),
        "brown": pl.material("brown", "#302825", 0.5, normal=0.16, **g),
        "fdface": pl.material("fdface", "#19191b", 0.5, normal=0.5, **g),
        "alu": pl.material("alu", "#c6c7c9", 0.42, 0.85),
        "smoke": pl.material("smoke", "#2d2a24", 0.16),
        "key": pl.material("key", "#ffffff", 0.62, tex=f"{a}/atari800xl_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=decals, blend=True),
        "plate": pl.material("plate", "#ffffff", 0.42, tex=decals),
        "inlay": pl.material("inlay", "#ffffff", 0.75, tex=decals),
        "screen": pl.material("screen", "#1a2420", 0.12),
        "tube": pl.material("tube", "#2b3030", 0.12),
    }  # fmt: skip


KEY_Y, SINK = 118.9, 2.1  # rear edge of the key block on the deck; how far the keys' feet lie under the deck


def keyboard(m, arts):
    keys = prints.keys()
    kb.assign(keys, arts["keys"])
    white = arts["keys"]["white"]
    sculpt = {0: (0.5, -11.5), 1: (0.5, -12.5), 2: (0.9, -12.5), 3: (1.4, -13), 4: (0.4, -12)}
    caps = kb.caps("caps", keys[:-1], {"a": m["key"]}, white, prints.TOP, 10.0, 2.0, sculpt, 1.3, seg=2, skirt=False, fine=True)
    bar = kb.caps("bar", keys[-1:], {"a": m["key"]}, white, (6.4, 6.0), 9.4, 2.2, sculpt, 1.6, seg=3, skirt=False)
    pts = [(x, (y - KEY_Y) / math.cos(math.radians(case.TILT))) for x, y in case.well()]
    grow = [(x + math.copysign(2.5, x + 21), y + (2.5 if y > -40 else -2.5)) for x, y in pts]
    plate = geo.prism("keyplate", grow, "z", -2.6, SINK - 2.7, m["black"])  # its raised rim closes the gap under the deck
    geo.cut(plate, [geo.prism("t", [(x + math.copysign(0.6, x + 21), y + (0.6 if y > -40 else -0.6)) for x, y in pts], "z", -1.0, 5, None)])
    for o in (caps, bar, plate):
        kb.tilt_onto(o, case.TILT, KEY_Y, case.deck(KEY_Y) - SINK)
    return [caps, bar, plate]


def far_pc(m):
    k = case.convex("f", case.planes(), m["case"])
    y0, y1 = 4.0, case.DECK_Y
    p = [k]
    d = lambda y, e: case.deck(y) + e  # noqa: E731
    p.append(geo.hull("f", [(-184, -0.2, 15), (184, -0.2, 15), (184, y1, d(y1, -1)), (-184, y1, d(y1, -1))], [(-184, -0.2, d(0, 0.3)), (184, -0.2, d(0, 0.3)), (184, y1, d(y1, 0.3)), (-184, y1, d(y1, 0.3))], m["deck"]))
    for q in prints.keys():
        c = q.x + q.w / 2
        y = KEY_Y - (q.y + q.h / 2) * math.cos(math.radians(case.TILT))
        w, h = (q.w - 1.5) / 2, 8.6
        k = geo.loft("f", [geo.xy([(c + u * (w - i), y + v * (h - i)) for u, v in ((1, -1), (1, 1), (-1, 1), (-1, -1))], lambda _x, yy, e=e: case.deck(yy) + e) for i, e in ((0, 0), (2.4, 7.8))], m["black"], False)
        bm = bmesh.new()
        bm.from_mesh(k.data)
        bmesh.ops.delete(bm, geom=[g for g in bm.faces if g.normal.y > 0.7], context="FACES")  # nobody sees the backs from afar
        bm.to_mesh(k.data)
        bm.free()
        p.append(k)
    a, b, c, e = case.STRIP
    p.append(geo.hull("f", [(a + 2, y0, d(y0, 0)), (b, y0, d(y0, 0)), (b, e, d(e, 0)), (a + 2, e, d(e, 0))], [(a + 2, y0, d(y0, 1)), (b, y0, d(y0, 1)), (b, e, d(e, 1)), (a + 2, e, d(e, 1))], m["alu"]))
    a, b, c, e = case.SLOT
    z = case.top(150) + 0.3
    p.append(geo.face("f", [(a, c, z), (b, c, z), (b, e, z), (a, e, z)], (0, 0, 1), m["alu"]))
    return p


def build(a, arts):
    pl.bake_ao = functools.partial(pl.bake_ao, samples=160)  # the shade under the rear lip came out streaky
    m = materials(a)
    m["inlay"]["noao"] = 1
    m["inlay"].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.1
    inlay = {n: arts["swatch"].pop(n) for n in prints.INLAY}
    cream, deck = case.upper(m)
    top = [*cream, *deck, *case.aluminium(m), *case.fittings(m, arts)]
    base = case.lower(m)
    base += [*ports.controllers(m, base[2]), *ports.rear(m, arts, base[0]), *case.underside(m, base[:2])]
    la, lb, lc, ld = case.LABEL
    base.append(rounded(m, arts, "underlabel", 69.0, 46.0, 2.0, (lb - 35.4, (lc + ld) / 2, case.LOW + 0.42), (-1, 0, 0), (0, 1, 0)))
    cover = ports.cover(m)
    keys = keyboard(m, arts)
    for g in (top, base, keys, cover):
        place(g, AT_PC)
    screen, glass, _ = tv.television(m, arts)
    place([*screen, glass], AT_TV)
    disk = place(fd.drive(m, arts), AT_FD)
    wires = ports.cables(m, AT_PC, AT_TV, AT_FD, fd)
    for g in (top, base, keys, screen, disk, wires):
        swatch(g, inlay, m["inlay"])
        swatch(g, arts["swatch"], m["plate"])

    def far():
        pl.bake_far = tv.bake_far
        return [*place(far_pc(m), AT_PC), *place(tv.far(m), AT_TV), *place(fd.far(m), AT_FD)]

    x, y, z = AT_PC
    return {
        "controls": case.controls(top, AT_PC) | fd.controls(disk, AT_FD) | tv.programme_lamp(screen, AT_TV),
        "groups": {"system": base, "keys": [], "monitor": screen, "drive": disk, "cables": wires},
        "glass": glass,
        "ground": paint(m["case"]),
        "far": far,
        "noao": ("cables",),
        "ao_size": {"system": (2048, 2048), "keys": (2048, 1024), "monitor": (1024, 1024), "drive": (1024, 1024)},
        "planar": {"keys": ("key",)},
        "panels": {
            "panel_bus": {"of": "system", "parts": cover, "pivot": (x + 49, y + 210, z + 6), "move": (0, 40, 0), "order": 1},
            "panel_top": {"of": "system", "parts": top, "pivot": (x, y + 106, z + 30), "move": (0, 0, 110), "order": 2},
            "panel_keys": {"of": "keys", "parts": keys, "pivot": (x, y + 80, z + 40), "move": (0, 0, 45), "order": 3},
        },
        "bays": {"system": ((x - 170, y + 14, z + 3.2), (x + 170, y + 188, z + 18))},
    }


from machines.atari800xl.open import open_art, open_kit  # noqa: E402

__all__ = ["art", "build", "open_art", "open_kit"]
