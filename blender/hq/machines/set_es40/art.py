"""Art of the ES40 desk set. Only what the borrowed keyboard, mouse and VGA socket show, drawn by the Deskpro EN
functions. The file names are those deskproen.materials() reads, so that its materials can be used as they are.
"""

import art
import keyboard as kb

from machines.deskproen import art as dp
from machines.deskproen import keyart


def art_set(a):
    from machines.deskproen import desk as deskproen_desk

    out = {}
    at = art.Atlas(2048, 512, bg=(205, 204, 196, 255), pad=6)
    dt = art.Atlas(1024, 512, pad=6)

    def put(name, pic, atlas):
        out[name] = (atlas.add(pic), pic.width / pic.height)

    put("kbpanel", keyart.panel(), at)
    put("vga", dp.hd15(), at)
    out["swatch"] = {}
    for n, c in dp.SWATCH.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/dp_plates.png")
    put("logogrey", dp.tinted(dp.logo_mask(760), dp.GREY), dt)
    put("kbwarn", keyart.warning(), dt)
    dt.im.save(f"{a}/dp_decals.png")
    out["keys"] = kb.legends(deskproen_desk.layout(), f"{a}/dp_keys.png", (44, 45, 48), dp.SANS, deskproen_desk.TOP, 7.4, (2048, 1024))
    return out
