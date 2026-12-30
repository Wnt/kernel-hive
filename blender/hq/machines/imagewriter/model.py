"""Apple ImageWriter (A9M0303, December 1983), the first one with the 10 inch carriage, built for Apple by C. Itoh on its model 8510.
The printer of the Macintosh of 1984. Not the ImageWriter II of 1985, whose case is another.

Origin on the desk under the middle of the 398 x 285 mm footprint, front -Y, millimetres. Places: layout.py. Sources: sources.md.

`paper` is the printed end of the fan-fold paper: 241.3 mm wide with the strips of holes, blank white, a material of its own. It starts at the print
line on the platen, comes up through the window, turns back over the clear fingers and lies on the ribbed rest behind them. First UV set: u from left
to right, v = 0 at the print line in Blender, which is v = 1 in the glTF file; it grows evenly with the length. The rest of the same paper, `web`,
goes round the platen and over the tractors and leaves at the rear. Without holes on `paper`: the hall draws them.

What opens: the clear lid over the carrier (hinged in front), the release lever, four buttons that go down. Lamps: power, paper error, select.
"""

import math

import bits
import geo
import openable
import pipeline as pl
from machines import paint, place
from machines.imagewriter import art as imagewriter_art, inart as imagewriter_inart, open as imagewriter_open
from machines.imagewriter import case
from machines.imagewriter import layout as lay
from machines.imagewriter import mech
from machines.imagewriter import rear


def art(a):
    return imagewriter_art.artwork(a)


def open_art(a):
    return imagewriter_inart.open_art(a)


def open_kit(a, arts):
    kit = build(a, arts)
    kit["groups"]["paper"] = [kit.pop("glass")]  # a part like any other here
    return imagewriter_open.kit(a, arts, openable.closed(kit, "printer", "paper"))


def materials(a):
    g = {"grain": a}
    m = {
        "case": pl.material("case", "#c9bf9f", 0.56, normal=0.55, **g),
        "grey": pl.material("grey", "#6d6961", 0.55, normal=0.5, **g),
        "dark": pl.material("dark", "#141413", 0.75),
        "black": pl.material("black", "#1c1c1e", 0.5),
        "steel": pl.material("steel", "#c9c6bb", 0.32, 0.85),
        "gold": pl.material("gold", "#c4a45a", 0.35, 0.8),
        "cable": pl.material("cable", "#8f897c", 0.55),
        "ivory": pl.material("ivory", "#d9d3bf", 0.5),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/iw_decals.png", blend=True),
        "bits": pl.material("bits", "#ffffff", 0.45, tex=f"{a}/iw_print.png"),
        "paper": pl.material("paper", "#ffffff", 0.8, tex=f"{a}/iw_paper.png"),
        "clear": pl.material("clear", "#dcdad0", 0.12),
        "lens_power": pl.material("lens_power", "#3c5a40", 0.3),
        "lens_select": pl.material("lens_select", "#3c5a40", 0.3),
        "lens_paper": pl.material("lens_paper", "#6e2a24", 0.3),
    }
    m["print"] = m["bits"]
    m["clear"].node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.24
    m["clear"].blend_method = "BLEND"
    return m


def run(path):
    """Length of the path up to each of its points."""
    s = [0.0]
    for a, b in zip(path, path[1:], strict=False):
        s.append(s[-1] + math.dist(a, b))
    return s


def sheet(m):
    path = lay.paper_path()
    s = run(path)

    def at(u, v):
        t = (v + 0.5) * (len(path) - 1)
        y, z = path[round(t)]
        return (lay.PAPER_X + u * lay.PAPER_W, y, z)

    ob = geo.wrap_decal("paper", at, m["paper"], (0, 0, 1, 1), 1, len(path) - 1)
    uv = ob.data.uv_layers["art"].data
    for lp in ob.data.loops:  # evenly by length, not by point
        i = round(uv[lp.index].uv[1] * (len(path) - 1))
        uv[lp.index].uv[1] = s[i] / s[-1]
    ob.data["length"] = s[-1]
    print(f"[hq] paper {lay.PAPER_W} mm wide, {s[-1]:.1f} mm along the curve", flush=True)
    return ob


def web(m, arts, name="web", part=slice(None)):
    """The unprinted paper with its holes, both sides."""
    k = mech.kit(arts)
    u0, v0, u1, v1 = arts["iw"]["rects"]["web"][0]
    path = lay.supply_path()
    s, x0, x1 = run(path), lay.PAPER_X - lay.PAPER_W / 2, lay.PAPER_X + lay.PAPER_W / 2

    def band(p, q, a, b):
        va, vb = v1 - (v1 - v0) * a / lay.PAGE, v1 - (v1 - v0) * b / lay.PAGE
        n = math.dist(p, q)
        ny, nz = -(q[1] - p[1]) / n * 0.06, (q[0] - p[0]) / n * 0.06
        for t in (1, -1):
            i = k._add([(x0, p[0] + t * ny, p[1] + t * nz), (x1, p[0] + t * ny, p[1] + t * nz), (x1, q[0] + t * ny, q[1] + t * nz), (x0, q[0] + t * ny, q[1] + t * nz)])
            idx, uv = [i, i + 1, i + 2, i + 3], [(u0, va), (u1, va), (u1, vb), (u0, vb)]
            k.poly(idx[:: t], uv[:: t])

    for i, (p, q) in list(enumerate(zip(path, path[1:], strict=False)))[part]:
        a, b = s[i] % lay.PAGE, s[i] % lay.PAGE + s[i + 1] - s[i]
        if b > lay.PAGE:  # the fold between two pages falls inside this piece
            f = (lay.PAGE - a) / (b - a)
            mid = tuple(c + (d - c) * f for c, d in zip(p, q, strict=True))
            band(p, mid, a, lay.PAGE)
            band(mid, q, 0, b - lay.PAGE)
        else:
            band(p, q, a, b)
    ob = k.make(name, m["bits"], 60)
    bm = geo.bmesh.new()  # one smooth sheet; its two sides stay apart
    bm.from_mesh(ob.data)
    geo.bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.02)
    bm.to_mesh(ob.data)
    bm.free()
    geo.shade(ob, math.radians(60))
    return [ob]


def far_shell(m):
    """Simple shells; the covers keep their step, the paper is the real one."""
    s = case.slab
    a, b = lay.CH
    top, lo = lay.H, lay.FLOOR
    out = [
        s(m, "f", 0, a, 0, lay.D, 0, top), s(m, "f", b, lay.W, 0, lay.D, 0, top), s(m, "f", a, b, 0, 278, 0, lay.LIP[0]), s(m, "f", a, b, lay.BAND, 278, lay.LIP[0], 96),
        s(m, "f", a, b, lay.JOINT, lay.D, 38, lo), s(m, "f", a, b, 70, 82, 96, 103), geo.cylinder("f", lay.KNOB[2], lay.W, lay.W + lay.KNOB[3], "x", m["case"], lay.KNOB[:2], 16),
        s(m, "f", 60, lay.W - 60, 60, 220, -lay.FEET, 0, "dark"),
    ]  # fmt: skip
    path = lay.supply_path()[-10:]
    x0, x1 = lay.PAPER_X - lay.PAPER_W / 2, lay.PAPER_X + lay.PAPER_W / 2
    k = bits.Kit({"p": (0.5, 0.5)})
    for p, q in zip(path, path[1:], strict=False):
        i = k._add([(x0, *p), (x1, *p), (x1, *q), (x0, *q)])
        k.poly([i, i + 1, i + 2, i + 3], "p")
        j = k._add([(x0, p[0], p[1] - 0.8), (x1, p[0], p[1] - 0.8), (x1, q[0], q[1] - 0.8), (x0, q[0], q[1] - 0.8)])
        k.poly([j + 3, j + 2, j + 1, j], "p")
    return [*out, k.make("f", m["paper"], 60)]


def build(a, arts):
    m = materials(a)
    pan, buttons, lamps = case.control_panel(m, arts)
    lid, lever = case.lid(m), case.lever(m)
    parts = [
        *case.top_cover(m, arts), *case.carrier_cover(m), *case.paper_cover(m), *case.rest(m), *case.knob(m), *rear.bottom_cover(m, arts),
        *pan, *lid, *lever, *(b for v in buttons.values() for b in v), *(b for v in lamps.values() for b in v),
        *mech.mechanism(m, arts), *web(m, arts, "web_platen", slice(None, lay.TORN)), *web(m, arts, "web_rear", slice(lay.TORN, None)), case.slab(m, "fill_floor", 38, 343, 20, 265, 3, 13, "dark"),
    ]  # fmt: skip
    leads = rear.cables(m)
    paper = sheet(m)
    place([*parts, *leads, paper], lay.SHIFT)

    def at(x, y, z):
        return tuple(p + q for p, q in zip((x, y, z), lay.SHIFT, strict=True))

    fall = math.radians(lay.PANEL[5])
    down = (0, -2.0 * math.sin(fall), -2.0 * math.cos(fall))
    names = {"power": "On/off button", "select": "Select button", "linefeed": "Line feed button", "formfeed": "Form feed button"}
    on = {"power": "#46ff5a", "paper": "#ff3a20", "select": "#46ff5a"}
    of = {"of": "printer"}
    controls = {f"lamp_{n}": {**of, "parts": lamps[n], "at": at(*case.spot(*lay.LAMPS[n], 0.5)), "on": on[n]} for n in lay.LAMPS}
    controls["lid_carrier"] = {**of, "parts": lid, "at": at(lay.W / 2, *lay.HINGE), "name": "Clear lid", "open": {"axis": (1, 0, 0), "deg": 100, "time": 0.7}}
    controls["lever_release"] = {**of, "parts": lever, "at": at(23.5, *lay.LEVER_PIVOT), "name": "Paper release lever", "open": {"axis": (1, 0, 0), "deg": 28, "time": 0.3}}
    for n, (u, v, *_) in lay.BUTTONS.items():
        controls[f"button_{n}"] = {**of, "parts": buttons[n], "at": at(*case.spot(u, v)), "name": names[n], "press": down}
    return {
        "groups": {"printer": parts, "cables": leads}, "glass": paper, "ground": paint(m["case"]), "far": lambda: place(far_shell(m), lay.SHIFT),
        "ao_size": {"printer": (2048, 2048), "cables": (512, 512)}, "far_size": 2048, "controls": controls,
    }  # fmt: skip
