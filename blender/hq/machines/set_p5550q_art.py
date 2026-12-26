"""Art of the p5 550Q desk set: keycaps with white legends, the IBM marks, the letters of the lock lamps and the plain colours."""

import art

from machines import dc5800_art as hp
from machines import p5550q_art as p5

BLUEKEY = (74, 82, 118)
SWATCH = {
    "black": "#1c1d1f", "void": "#060607", "well": "#0c0d0e", "rubber": "#101112", "cord": "#161719", "vcord": "#17181a", "side": "#2b2d30", "red": "#c4201c",
    "greenoff": "#27382b", "plugblue": "#2b4a9c", "dark": "#141516",
}  # fmt: skip


def cap_atlas(groups, path, size=(2048, 2048), ppm=11.0):
    """All keycaps in one picture: {name: (keys, ground colour)}."""
    at = art.Atlas(*size, bg=(*hp.KEY, 255), pad=3)
    out = {}
    for name, (keys, bg) in groups.items():
        blank = at.add(art.Image.new("RGB", (12, 12), bg))
        mid = ((blank[0] + blank[2]) / 2, (blank[1] + blank[3]) / 2) * 2
        rects = []
        for q in keys:
            q.items = hp.placed(q)
            rects.append(
                at.add(
                    art.keytop(q.w - hp.TOP[0], q.h - hp.TOP[1], q.items, (226, 226, 222), "Helvetica Neue", ppm, bg)
                )
                if q.items
                else mid
            )
        out[name] = {"white": mid, "rects": rects}
    at.im.convert("RGB").save(path)
    return out


def art_set(a):
    from machines import set_p5550q_kbd as kbd

    out = {"swatch": {}}
    dt, at = art.Atlas(1024, 512, pad=6), art.Atlas(256, 128, bg=(20, 21, 22, 255), pad=4)

    def put(name, pic):
        out[name] = (dt.add(pic), pic.width / pic.height)

    put("setibm", p5.ibm(p5.SILVER, 420))
    put("grip", hp.grip())
    for n, s in (("l_num", "Num"), ("l_caps", "Caps"), ("l_scroll", "Scroll")):
        put(n, art.text(s, "Helvetica", 60, (190, 192, 194)))
    dt.im.save(f"{a}/p5set_decals.png")
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/p5set_plates.png")
    dark, blue, _slabs, _wells = kbd.keys()
    out["setkeys"] = cap_atlas({"dark": (dark, hp.KEY), "blue": (blue, BLUEKEY)}, f"{a}/p5set_keys.png")
    return out
