"""Commodore CBM 610 (1983), the low-profile CBM-II, with a separate 12-inch green Philips monitor and leads.

Sources and the state of every dimension: sources.md. The computer is 454 x 383 x 104 mm (ESTIMATE, solved from eleven
photographs with the 19.05 mm key pitch, the 47.04 mm screw pitch of the RS-232 socket and the 40 mm of the mains inlet as scale).

Room for the CBM 8050 disk unit, which another agent makes (machines/shared/cbm8050.py): the desk is free to the right of the computer,
x = 260..660, y = -330..60 (its middle at about x = 460, y = -135, front in line with the computer's). It would hang on the IEEE-488 edge.

How the case opens (nothing inside is modelled yet):
  order 1  panel_top      upper shell with hood, band, keyboard: 3 screws under the front edge and 2 beside the rear feet; the front
           panel_keyboard edge lifts and the whole upper half turns 75 degrees back about the rear edge. Keyboard and power supply stay
                          in it (gallery 02 and 880202953714/05, 10), so the two panels share one hinge
The connector panel stays on the tray with the main board: 3 screws from below.
"""

import commodore
import geo
import pipeline as pl
from commodore_live import named
from machines import paint, place
from machines.cbm610 import art as cbm610_art
from machines.cbm610 import case
from machines.cbm610 import keys
from machines.cbm610 import monitor as mon
from machines.cbm610 import rear

AT_PC, AT_MON = (0.0, -125.0, case.FEET), (-6.0, 142.0, 0.0)


def art(a):
    return cbm610_art.artwork(a)


def materials(a):
    g = {"grain": a}
    tex = f"{a}/cbm_prints.png"
    m = {
        "case": pl.material("case", "#d6d1c4", 0.5, normal=0.42, **g),
        "tray": pl.material("tray", "#c6c1b4", 0.5, normal=0.42, **g),
        "band": pl.material("band", "#2a2523", 0.55, normal=0.3, **g),
        "panel": pl.material("panel", "#483d3b", 0.5, normal=0.1, **g),
        "mon": pl.material("mon", "#958e82", 0.42, normal=0.12, **g),
        "monmask": pl.material("monmask", "#1c1917", 0.5),
        "steel": pl.material("steel", "#c3c4c3", 0.32, 0.9),
        "plate": pl.material("plate", "#ffffff", 0.42, tex=tex),
        "deep": pl.material("deep", "#ffffff", 1.0, tex=tex),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=tex, blend=True),
        "key": pl.material("key", "#ffffff", 0.48, tex=f"{a}/cbm_keys.png"),
        "screen": pl.material("screen", "#0f1a13", 0.14),
        "tube": pl.material("tube", "#1f2922", 0.14),
    }
    # The tray curves under into the shade of the desk. A baked shade there left dark patches with hard ends when one looks at it from
    # below, so it has none, and a tone a little darker than the upper shell instead.
    m["tray"]["noao"] = 1
    for n in ("deep", "decal"):
        m[n].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.05 if n == "deep" else 0.3
    for n, c in cbm610_art.SWATCH.items():
        m[n] = pl.material(n, c, 0.5)
    return m


def badge(m, arts):
    """Raised foil word mark on the curve of the hood: a silver edge in two layers under the blue face."""
    w = 91.5 * 77.6 / 76  # the art has 0.8 of 76 clear on every side
    out = []
    for name, lift, mat in (("mark_foot", 0.12, m["decal"]), ("mark_edge", 0.5, m["decal"]), ("mark", 0.9, m["decal"])):
        rect, asp = arts[name]
        h = w / asp

        def at(u, v, lift=lift, h=h):
            p, n = case.hood_front(11.8 + v * h)
            q = p + n * lift
            q.x = -127.6 + u * w
            return q

        out.append(geo.wrap_decal("mark", at, mat, rect, 1, 8))
    return out


def mesh(m, arts):
    """The woven screen under the slots, printed tile by tile."""
    out = []
    n = 8
    for i in range(n):
        w = 384 / n
        out.append(geo.decal("mesh", w, 63, (-192 + w * (i + 0.5), 111.8, 91.4), (1, 0, 0), (0, 1, 0), m["deep"], arts["mesh"][0]))
    return out


def lamp(m):
    ring = lambda r, d, n=16: [geo.Vector((149.5 + r * geo.math.cos(geo.math.tau * i / n), -1.0 - d, 76.0 + r * geo.math.sin(geo.math.tau * i / n))) for i in range(n)]  # noqa: E731
    return [geo.loft("led", [ring(2.4, -2), ring(2.4, 0.4), ring(1.9, 1.3), ring(1.0, 1.7)], m["ledred"])]


def build(a, arts):
    m = materials(a)
    top, slab, tray = case.shells(m)
    lid = [top, slab, case.hood(m), *case.band(m), *lamp(m), *badge(m, arts), *mesh(m, arts)]
    lid.append(geo.box("fill_hood", (380, 110, 0.8), (0, 100, 84), m["void"], 0))
    system = [tray, *case.underside(m), *rear.panel(m, arts), *rear.behind(m)]
    system.append(geo.decal("p_warn", 53, 23.5, (-92, 128, -0.12), LEFT, (0, 1, 0), m["plate"], arts["label_bottom"][0]))
    system.append(geo.box("fill_under", (366, 96, 0.8), (0, -88.6, 6.2), m["void"], 0))
    caps = keys.keyboard(m, arts)
    screen_parts, glass = mon.monitor(m, arts)
    leads = rear.leads(m, AT_PC, AT_MON, mon.VIDEO, mon.CORD)
    for s in (lid, system, caps):
        place(s, AT_PC)
    place([*screen_parts, glass], AT_MON)
    sw = {k: tuple(v) for k, v in arts["swatch"].items()}
    for s in (lid, system, caps, screen_parts, leads):
        commodore.swatch(s, {k: sw[k] for k in ("void", "pcb", "shield", "gold")}, m["deep"])
        commodore.swatch(s, {k: v for k, v in sw.items() if k not in ("void", "pcb", "shield", "gold")}, m["plate"])

    def far():
        c = m["case"]
        pc = case.far(m)
        for x0, x1, v0, v1 in ((keys.X0, keys.X0 + 10 * keys.U, keys.V0, keys.V0 + keys.U), (keys.XA, keys.XA + 4 * keys.U, keys.V0, keys.V0 + keys.U),
                               (keys.XO, keys.XO + 4 * keys.U, keys.V0, keys.V0 + keys.U), (keys.X0, keys.X0 + 14.9 * keys.U, keys.V1, keys.V1 + 2 * keys.U), (keys.X0 + 4.8, keys.X0 + 14.75 * keys.U, keys.V1 + 2 * keys.U, keys.V1 + 4 * keys.U),
                               (keys.X0 + 28.6, keys.X0 + 12 * keys.U, keys.V1 + 4 * keys.U, keys.V1 + 5 * keys.U), (keys.XP, keys.XP + 4 * keys.U, keys.V1, keys.V1 + 4 * keys.U), (keys.XP - 9.5, keys.XP + 4 * keys.U, keys.V1 + 4 * keys.U, keys.V1 + 5 * keys.U)):  # fmt: skip
            low = [(x0, -v1, -1), (x1, -v1, -1), (x1, -v0, -1), (x0, -v0, -1)]
            top_ = [(x0 + 2, -v1 + 3, 10), (x1 - 2, -v1 + 3, 10), (x1 - 2, -v0 - 1.5, 10), (x0 + 2, -v0 - 1.5, 10)]
            pc.append(case.on_deck(geo.hull("f", low, top_, c)))
        return [*place(pc, AT_PC), *place(mon.far(m), AT_MON)]

    x, y, z = AT_PC
    hinge = {"pivot": (x, y + case.REAR - 6, z + 30), "axis": (1, 0, 0), "deg": -75, "order": 1}
    mx, my, mz = AT_MON
    return {
        "controls": {
            "lamp_power": {"of": "system", "parts": named(lid, "led"), "at": (x + 149.5, y - 2, z + 76), "on": "#ff2436"},
            "lamp_monitor": {"of": "monitor", "parts": named(screen_parts, "mled"), "at": (mx + 141.5, my - 0.5, mz + 60), "on": "#4dff3a"},
        },
        "groups": {"system": system, "keyboard": [], "monitor": screen_parts, "cables": leads},
        "glass": glass, "ground": paint(m["case"]), "far": far, "noao": ("cables",), "under": 9.8, "far_size": 2048,
        "ao_size": {"system": (2048, 2048), "keyboard": (2048, 1024), "monitor": (1024, 1024)},
        "planar": {"keyboard": ("key",)},
        "panels": {"panel_top": {"of": "system", "parts": lid, **hinge}, "panel_keyboard": {"of": "keyboard", "parts": caps, **hinge}},
        "bays": {"board": ((x - 180, y - 150, z + 8), (x + 180, y + 150, z + 20)), "supply": ((x - 180, y + 24, z + 26), (x + 180, y + 144, z + 86))},
    }  # fmt: skip


LEFT = (-1, 0, 0)


from machines.cbm610.open import open_art, open_kit  # noqa: E402,F401
