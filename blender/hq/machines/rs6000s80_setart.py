"""Art of the console set of the RS/6000 S80: black keycaps with pale legends, IBM's mark, letters of the lock lamps, plain colours."""

import art

from machines import pc300pl_legends as prints
from machines import rs6000s80_kbd as kbd
from machines.p5550q_art import SILVER, ibm

KEY, INK, BLUE = (30, 31, 34), (206, 208, 208), (58, 100, 178)
SWATCH = {
    "black": "#1f2124", "void": "#060607", "well": "#0c0d0e", "rubber": "#101112", "cord": "#161719", "vcord": "#17181a", "side": "#54565f",
    "red": "#c4201c", "greenoff": "#2a3a2e", "dark": "#141516",
}  # fmt: skip


def caps(keys, path, ppm=11.0):
    """Every keytop in one picture, on the black of the keys."""
    at = art.Atlas(2048, 2048, bg=(*KEY, 255), pad=3)
    blank = at.add(art.Image.new("RGB", (12, 12), KEY))
    mid = ((blank[0] + blank[2]) / 2, (blank[1] + blank[3]) / 2) * 2
    rects = []
    for q in keys:
        w, h = q.w - prints.TOP[0], q.h - prints.TOP[1]
        rects.append(at.add(art.keytop(w, h, q.items, INK, "Nimbus Sans", ppm, KEY)) if q.items else mid)
    at.im.convert("RGB").save(path)
    return {"white": mid, "rects": rects}


def artwork(a):
    out = {"swatch": {}}
    dt, at = art.Atlas(1024, 512, pad=6), art.Atlas(256, 128, bg=(20, 21, 22, 255), pad=4)
    pics = {"ibm_blue": ibm(BLUE, 480), "setibm": ibm(SILVER, 200)}
    for n, s in (("l_num", "Num"), ("l_caps", "Caps"), ("l_scroll", "Scroll")):
        pics[n] = art.text(s, "Nimbus Sans", 60, (190, 192, 194))
    for n, pic in pics.items():
        out[n] = (dt.add(pic), pic.width / pic.height)
    dt.im.save(f"{a}/s80set_decals.png")
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/s80set_plates.png")
    out["s80keys"] = caps(kbd.keys()[0], f"{a}/s80set_keys.png")
    return out
