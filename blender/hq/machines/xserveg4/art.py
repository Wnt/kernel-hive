"""Artwork of the Xserve G4 and its desk set. Everything is drawn; no serial number, no name of a person.

`x4_sheet.png` holds plain colours and opaque faces, `x4_decals.png` the see-through prints, `g5_keys.png` and `cinema23_glass.png` come
from the modules of the keyboard and the display."""

import art

from machines.shared import apple_pro_input as pro
from machines.shared import cinema23_art as ca
from machines.g4 import art as g4_art
from machines.xserve import art as xserve_art
from machines.g5 import art as ga
from machines.xserveg4.kit import SWATCH

INK = xserve_art.INK
DARK = xserve_art.DARK


def grey(p):
    q = art.Image.new("RGBA", p.size, (*ga.GREY, 0))
    q.putalpha(p.getchannel("A"))
    return q


def artwork(a, outline):
    out, solid, clear = {"swatch": {}}, [], []

    def put(name, p):
        clear.append((name, p))

    for n, p in (
        ("knurl", xserve_art.knurl()),
        ("curtain", xserve_art.curtain()),
        ("dvi", ga.dvi()),
        ("vga", g4_art.vga_face()),
    ):
        solid.append((n, p))
    ca.prints(lambda n, p: solid.append((n, p)), put)
    st = art.Atlas(2048, 2048, bg=(150, 152, 155, 255), pad=6)
    for name, p in sorted(solid, key=lambda q: -q[1].height):
        out[name] = (st.add(p), p.width / p.height)
    for n, c in SWATCH.items():
        r = st.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    print("[art] sheet filled to", st.y + st.shelf, "of", st.im.height)
    st.im.convert("RGB").save(f"{a}/x4_sheet.png")
    for n, f in (("firewire_grey", ga.firewire), ("usb_grey", ga.usb), ("ethernet_grey", ga.ethernet), ("serial", xserve_art.serial), ("alert_grey", xserve_art.alert),
                 ("locked", xserve_art.padlock(True)), ("unlocked", xserve_art.padlock(False))):  # fmt: skip
        put(n, f(110, INK))
    put("usb", ga.usb(96, ga.INK))
    put("power", ga.power(120, DARK))
    put("alert", xserve_art.alert(120, DARK))
    put("phillips", xserve_art.phillips(72, (34, 34, 33)))
    put("greydot", xserve_art.dot(INK))
    put("arc", xserve_art.arc())
    put("spun", xserve_art.spun())
    put("apple_inlay", xserve_art.inlay())
    # keyboard and mouse: the prints g5_input asks for
    put("mouse_apple", ga.apple(260, (150, 153, 156)))
    put("mouse_name", ga.lines([(2.4, "Apple Mouse")], 24, ga.GREY))
    put("kbd_name", ga.lines([(4.6, "Keyboard")], 24, ga.GREY, spec="Lato:bold"))
    put(
        "kbd_low",
        ga.lines(
            [(1.5, "Designed by Apple in California   Model No. A1048"), (1.5, "Rated 5V DC, 500mA max.")],
            13,
            ga.GREY,
            step=1.3,
        ),
    )
    pro.prints(lambda n, p: put(n, grey(p)) if n in ("pro_marks", "pro_low", "pro_top") else None)
    dt = art.Atlas(2048, 2048, pad=6)
    for name, p in sorted(clear, key=lambda q: -q[1].height):
        out[name] = (dt.add(p), p.width / p.height)
    print("[art] decals filled to", dt.y + dt.shelf, "of", dt.im.height)
    dt.im.save(f"{a}/x4_decals.png")
    pro.ramp(a)
    out["keys"] = pro.kb.legends(
        ga.keys(), f"{a}/g5_keys.png", (104, 108, 112), pro.FONT, pro.TOPCUT, 11.0, (2048, 2048)
    )
    out["c23"] = ca.glass(a, outline)
    return out


__all__ = ["artwork"]
