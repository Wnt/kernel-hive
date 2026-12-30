"""Apple Lisa 2 (A6SB100, one 3.5-inch drive) with its keyboard A6MB101 and mouse A9M0050.

Sizes MEASURED from the Lisa 2 Owner's Guide (1984), page 62: cabinet 350 x 388 x 475 mm, keyboard
68 x 165 x 475 mm, mouse 38 x 94 x 62 mm (height x depth x width). Everything else: sources.md.

How it comes apart (Owner's Guide pages 70-71 and 91-92):
  1. panel_mouse, panel_mouse_lead: unplug the mouse, straight back, 300 mm; the lead goes with it.
  2. panel_front: push the two pads under its lower edge, pull it forwards and out, 180 mm.
  3. panel_back: undo the two thumbscrews, pull it a little back and lift it off its four tabs:
     150 mm back, 60 mm up.
  4. panel_ports: the port plate is the edge of the card cage, which pulls straight back, 230 mm.
  5. panel_cover: the top cover, one sheet between the two side shells; lifted off, 160 mm
     (ESTIMATE: the guide does not cover it).
The side shells stay on the base. Bays: the upper room for tube, drive cage and card cage, and the
lower one behind the feet.
"""

import geo
from machines import paint, place
from machines.lisa import art as lisa_art, case as lisa_case, desk as lisa_desk, rear as lisa_rear
from machines.shared.apple_live import lamp
from machines.lisa.inside import open_art, open_kit

__all__ = ["art", "build", "open_art", "open_kit"]

CPU, KEYS, MOUSE, TURN = (0, -105, 0), (0, -214, 0), (300, -214, 0), -5


def art(a):
    return lisa_art.artwork(a)


def build(a, arts):
    import commodore
    from commodore_live import named

    m = lisa_case.materials(a)
    fixed, front, cover, glass = lisa_case.cabinet(m, arts)
    fixed += lisa_rear.inner(m, arts)
    back, ports = lisa_rear.panel(m, arts), lisa_rear.ports(m, arts)
    place([*fixed, *front, *cover, *back, *ports, glass], CPU)
    keys = place(lisa_desk.keyboard(m, arts), KEYS)
    mouse = place(lisa_desk.mouse(m, arts), MOUSE, TURN)
    u, v = lisa_rear.MOUSE_AT
    port = (lisa_rear.U(u), CPU[1] + lisa_rear.PLATE + 4.0, lisa_rear.V(v))
    cords = lisa_desk.cords(m, (161.0, CPU[1] + 169.4, 21.2), KEYS, port, MOUSE, TURN)
    for g in (fixed, front, cover, back, ports, keys, mouse, cords):
        commodore.swatch(g, arts["swatch"], m["flat"])

    def far():
        c = m["case"]
        w = lisa_case.HW
        prof = [(0, 109), (15, 339), (27.5, 350), (341, 325), (383, 291), (388, 280), (388, 0), (168, 0), (163, 66), (150, 79), (12, 101)]
        body = geo.prism("f", prof, "x", -w + 1, w - 1, c)
        geo.bevel(body, 5, 1, 60)
        k = 0.3306
        ox, oz, ix, iz = lisa_case.FX(501), lisa_case.FV(399), lisa_case.FX(507.5), lisa_case.FV(384.5)
        rec = [geo.xz(geo.rrect(a_ * k, b_ * k, 5, 1, x, z), y) for a_, b_, x, z, y in ((768, 584, ox, oz, -8), (766, 582, ox, oz, 0), (725, 515, ix, iz, 30))]
        rec = [lisa_case.dense(r) for r in rec]
        for p in rec[-1]:  # the walls end on the glass
            p.y = geo.tube_y(p.x - ix, p.z, iz, lisa_case.TUBE[1], lisa_case.TUBE[0]) + 0.3
        geo.cut(body, [lisa_case.lean(geo.loft("s", rec, None))], c)
        feet = [
            geo.move(geo.prism("f", [(70, 0), (70, 12), (146, 30), (152, 84), (176, 80), (176, 0)], "x", -23, 23, c), (s * 199, 0, 0))
            for s in (-1, 1)
        ]
        r = lisa_desk.KD / 2
        kw = lisa_desk.KW / 2

        def slab(x0, x1, y0, y1, z0, z1):
            return lisa_desk.deck(geo.box("f", (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), c, 0))

        kbd = lisa_desk.deck(
            geo.prism("f", [(-r - 0.5, -17), (-r + 11, 0), (r, 0), (r, -29)], "x", -kw, kw, c)
        )
        u_ = 19.05
        caps = [slab(-10.25 * u_, 4.25 * u_, 49 - 4 * u_, 49, -4, 11), slab(-9.25 * u_, 4.25 * u_ - u_, 49 - 5 * u_, 49 - 4 * u_, -4, 9.5),
                slab(6.25 * u_, 10.25 * u_, 49 - 5 * u_, 49, -4, 10.5)]  # fmt: skip
        tray = geo.box("f", (350, 130, 16), (0, 0, 1), c, 0)
        n, wm = lisa_desk.ML / 2, lisa_desk.MW / 2
        nose = geo.prism("f", [(-n - 1, 1), (-n + 14, 34), (n, 37.5), (n, 1)], "x", -wm, wm, c)
        return [*place([body, *feet], CPU), *place([kbd, *caps, tray], KEYS), *place([nose], MOUSE, TURN)]

    cy = CPU[1]
    n = next(i for i, o in enumerate(cords) if o.name.startswith("kc1")) + 1  # the keyboard's cord comes first
    unplug = {"pivot": port, "move": (0, 300, 0), "order": 1}
    return {
        "controls": {
            "lamp_power": lamp("system", named(front, "led"), "#8cf01c"),
            "lamp_switch": lamp("system", named(fixed, "btn"), "#ff9d58"),
        },
        "groups": {"system": fixed, "keyboard": keys, "mouse": [], "cables": cords[:n]},
        "panels": {
            "panel_mouse": {"of": "mouse", "parts": mouse, **unplug},
            "panel_mouse_lead": {"of": "cables", "parts": cords[n:], **unplug},
            "panel_front": {"of": "system", "parts": front, "pivot": (0, cy, 110), "move": (0, -180, 0), "order": 2},
            "panel_back": {"of": "system", "parts": back, "pivot": (0, cy + 388, 5), "move": (0, 150, 60), "order": 3},
            "panel_ports": {"of": "system", "parts": ports, "pivot": (0, cy + 376, 5), "move": (0, 230, 0), "order": 4},
            "panel_cover": {"of": "system", "parts": cover, "pivot": (0, cy + 27, 350), "move": (0, 0, 160), "order": 5},
        },
        "bays": {
            "system": ((-SEAMX, cy + 62, 108), (SEAMX, cy + 366, 284)),
            "base": ((-SEAMX, cy + 178, 6), (SEAMX, cy + 352, 108)),
        },
        "glass": glass,
        "ground": paint(m["case"]),
        "far": far,
        "noao": ("cables",),
        "ao_size": {"system": (2048, 2048), "keyboard": (2048, 1024), "mouse": (512, 512)},
        "planar": {"keyboard": ("key",)},
    }


SEAMX = 214.0
