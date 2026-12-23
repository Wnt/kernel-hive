"""Printed matter of the Onyx granite keyboard, drawn after the photo named in set_onyx.sources.md."""

import art
import keyboard as kb
import sgi_art

INK = (26, 27, 31)
PATCH = {"dark": "#1a1b1d", "steel": "#c4c4be", "gold": "#c99a34", "cable": "#a1a3a5", "video": "#a3a29b", "well": "#8f9698", "kpanel": "#858e93", "led": "#1a3f39", "seam": "#5d5d59"}
LAMPS = ("Num", "Caps", "Scroll")
FRONTS = {"Print\nScreen": "Sys Rq", "Pause": "Break"}  # second legend, on the front of the cap


def keys():
    """The AT-101 set of sgi_art, its groups set apart as on this keyboard (measured in the photo by the key pitch)."""
    out, u = sgi_art.at101_keys(), kb.U
    for k in out:
        k.front = next((FRONTS[q[4]] for q in k.items if q[0] == "t" and q[4] in FRONTS), None)
        if any(q[4] == "Tab" for q in k.items):  # its arrows stand clear of the word
            k.items = [(q[0], q[1] + 2.2, *q[2:]) if q[0] == "fn" else q for q in k.items]
        if k.y > 0 and k.x > 18 * u and [q[4] for q in k.items] == ["5"]:
            k.items = [*k.items, ("dot", 6.6, 6.6, 0.8, None)]
        c = k.x / u
        if k.y < 0:
            k.y = -1.91 * u
            k.x += 0.08 * u if c < 1.5 else 0.07 * u if c < 6 else 0.13 * u if c < 15 else 0
        if c > 18.4:
            k.x += 0.2 * u
        elif c > 15.2:
            k.x += 0.1 * u
        # the photo's letters fill about a third of a cap; the lower sign of a pair is as large as a letter
        def size(q, k=k, two=k.tone == "a" and len(k.items) == 2 and k.items[1][0] == "t" and len(k.items[1][4]) == 1):
            if k.tone != "a" or (q[3] < 2.7 and k.y >= 0):
                return 1.12
            if k.y < 0:
                return 1.75
            return 1.35 if not two else 1.6 if q[2] > 6 else 1.3

        k.items = [(q[0], q[1], q[2] * 1.05 + (0.7 if k.tone == "a" else 0), q[3] * size(q), q[4]) if q[0] == "t" else q for q in k.items]
    return out


def lamp(word):
    """Two oblique lines on the lamp panel."""
    im = art.Image.new("RGBA", (420, 220), (*INK, 0))
    d = art.ImageDraw.Draw(im)
    f = art.font("Nimbus Sans:italic", 100)
    for i, s in enumerate((word, "Lock")):
        d.text((8, 88 + 104 * i), s, font=f, fill=(*INK, 255), anchor="ls")
    return im.resize((105, 55), art.Image.LANCZOS)


def artwork(a):
    at, out = art.Atlas(1024, 512), {}

    def put(name, pic):
        out[name] = (at.add(pic), pic.width / pic.height)

    put("sgw", sgi_art.wordmark("SiliconGraphics", 90, INK))
    put("cube", sgi_art.cube_flat(200, INK))
    for s in LAMPS:
        put(s, lamp(s))
    for s in FRONTS.values():
        put(s, art.text(s, "Nimbus Sans:italic", 60, INK, 2))
    at.im.save(f"{a}/set_onyx_decals.png")
    sh = art.Atlas(256, 64, (60, 60, 62, 255))
    out["patch"] = {}
    for name, col in PATCH.items():
        q = sh.add(art.Image.new("RGBA", (10, 10), (*bytes.fromhex(col[1:]), 255)))
        out["patch"][name] = ((q[0] + q[2]) / 2, (q[1] + q[3]) / 2)
    sh.im.convert("RGB").save(f"{a}/set_onyx_print.png")
    sgi_art.specks(f"{a}/speck_gran.png", (226, 226, 226), [(96, 104, 128), (120, 118, 116), (80, 84, 110)], [(255, 255, 255), (250, 250, 240)], seed=9, dens=1.5)
    out["keys"] = kb.legends(keys(), f"{a}/set_onyx_keys.png", (16, 17, 24), "Nimbus Sans:italic", sgi_art.TOPCUT)
    return out
