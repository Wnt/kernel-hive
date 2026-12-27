"""Drawn artwork of the SPARCstation Voyager set: names, port marks, contact faces, legends. Everything is drawn here; no photo is copied."""

import art
import keyboard as kb
import ports as pt
import sun
import sun_mark
import sun_ports as sp
from machines import voyager_layout as L

INK = (48, 40, 84)
RELIEF = (108, 106, 118)  # moulded marks, seen as a thin shade
SWATCH = {"dark": "#1b1b1d", "black": "#0f0f11", "gold": "#a8853c", "cable": "#b4ae9f", "acwhite": "#c9cacb", "button": "#8c898f", "metal2": "#9b9ca0",
          "leddim": "#4d5c3a", "keylens": "#26282a", "lens": "#221c20", "bezel": "#a8a294", "cage": "#77777a", "rubber": "#beb8a9", "blank": "#c6bfa6", "eject": "#8d9fb2", "brown": "#7d6d4c", "shade": "#8d897f"}  # fmt: skip


def word(text, spec, w, k=26, ink=INK, weight=0.0):
    """`text` w mm wide in ink on nothing, cut to its own box."""
    px = 420
    f = art.font(spec, px)
    im = art.Image.new("L", (px * len(text), px * 2))
    art.ImageDraw.Draw(im).text((px // 3, px // 3), text, font=f, fill=255, stroke_width=round(weight * px))
    im = im.crop(im.getbbox())
    im = im.resize((round(w * k), round(im.height * w * k / im.width)), art.Image.LANCZOS)
    out = art.Image.new("RGBA", im.size, (*ink, 0))
    out.putalpha(im)
    return out


def station(k=26):
    """The word SPARCstation: Sun's own lettering with the A on a bolt, off the SPARCstation 5's badge, without its plate."""
    im = sp.badge("5", k).convert("L")
    im = im.crop((round(5.6 * k), round(1.6 * k), round(43.3 * k), round(10.8 * k)))
    lo, hi = im.getextrema()
    a = im.point(lambda v: max(0, min(255, round((hi - 6 - v) * 255 / (hi - 6 - lo)))))
    a = a.point(lambda v: 0 if v < 70 else min(255, round((v - 70) * 1.4)))
    a = a.crop(a.getbbox())
    out = art.Image.new("RGBA", a.size, (*INK, 0))
    out.putalpha(a)
    return out


def marks(put):
    """Moulded marks over the ports, after figure 1-5 and photo B."""
    k = 20

    def pic(name, w, h, fn, t=0.36):
        s = 3
        im = art.Image.new("RGBA", (round(w * k * s), round(h * k * s)), (*RELIEF, 0))
        q = k * s
        fn(art.ImageDraw.Draw(im), q, {"fill": (*RELIEF, 255), "width": round(t * q)})
        put(name, im.resize((round(w * k), round(h * k)), art.Image.LANCZOS))

    def line(d, q, a, *pts):
        d.line([(x * q, y * q) for x, y in pts], joint="curve", **a)

    def power(d, q, a):
        d.ellipse((0.3 * q, 0.3 * q, 5.3 * q, 5.3 * q), outline=a["fill"], width=a["width"])
        line(d, q, a, (2.8, 1.5), (2.8, 4.1))

    def scsi(d, q, a):
        line(d, q, a, (4.0, 1.5), (2.8, 0.4), (0.4, 2.8), (2.8, 5.2), (4.0, 4.1))
        line(d, q, a, (1.9, 2.8), (5.6, 2.8))
        line(d, q, a, (2.9, 1.7), (1.8, 2.8), (2.9, 3.9))

    def net(d, q, a):
        line(d, q, a, (1.7, 0.3), (0.3, 1.5), (1.7, 2.7))
        line(d, q, a, (4.7, 0.3), (6.1, 1.5), (4.7, 2.7))
        for x in (2.1, 3.2, 4.3):
            d.ellipse(((x - 0.27) * q, 1.23 * q, (x + 0.27) * q, 1.77 * q), fill=a["fill"])

    def par(d, q, a):
        for x in (0.3, 1.8):
            line(d, q, a, (x, 4.0), (x + 1.3, 0.2))

    def video(d, q, a):
        d.rounded_rectangle((1.2 * q, 0.3 * q, 5.0 * q, 3.3 * q), 1.1 * q, outline=a["fill"], width=a["width"])
        for x in (0.3, 5.9):
            line(d, q, a, (x, 0.2), (x, 3.4))

    def kbd(d, q, a):
        d.rectangle((0.2 * q, 0.2 * q, 7.2 * q, 2.9 * q), outline=a["fill"], width=a["width"])
        for x in (1.6, 5.8):
            line(d, q, a, (x, 0.2), (x, 2.9))

    def dc(d, q, a):
        line(d, q, a, (0.2, 0.5), (6.8, 0.5))
        for x in (0.2, 2.6, 5.0):
            line(d, q, a, (x, 1.9), (x + 1.8, 1.9))

    def tri(d, q, a):
        line(d, q, a, (0.4, 0.4), (3.6, 2.0), (0.4, 3.6), (0.4, 0.4))

    def ac(d, q, a):
        line(
            d,
            q,
            a,
            *[
                (0.3 + i * 0.25, 1.2 - 0.8 * [0, 0.6, 0.95, 0.95, 0.6, 0, -0.6, -0.95, -0.95, -0.6, 0][i])
                for i in range(11)
            ],
        )

    def lock(d, q, a):
        for x in (0.2, 2.6):
            d.rectangle((x * q, 0.3 * q, (x + 1.5) * q, 1.7 * q), outline=a["fill"], width=round(0.25 * q))
        d.polygon([(1.4 * q, 4.6 * q), (2.2 * q, 3.0 * q), (3.0 * q, 4.6 * q)], outline=a["fill"])

    def card(d, q, a):  # 1 | 2
        a = {**a, "fill": (128, 124, 114, 255)}
        line(d, q, a, (0.7, 1.3), (1.4, 0.7), (1.4, 3.3))
        line(d, q, a, (3.8, 0.3), (3.8, 1.8))
        line(d, q, a, (3.8, 2.4), (3.8, 3.7))
        line(d, q, a, (5.7, 1.3), (6.0, 0.8), (6.7, 0.7), (7.1, 1.2), (6.9, 1.9), (5.7, 3.3), (7.2, 3.3))

    for n, w, h, fn in (("i_card", 7.6, 4.0, card), ("i_power", 5.6, 5.6, power), ("i_scsi", 5.8, 5.6, scsi), ("i_net", 6.4, 3.0, net), ("i_par", 3.4, 4.2, par), ("i_video", 6.2, 3.6, video),
                        ("i_kbd", 7.4, 3.1, kbd), ("i_dc", 7.0, 2.3, dc), ("i_tri", 4, 4, tri), ("i_ac", 3.2, 2.4, ac), ("i_lock", 4.4, 4.9, lock)):  # fmt: skip
        pic(n, w, h, fn)
    put("i_isdn", word("NT - ISDN - TE", "Helvetica", 21.0, k, RELIEF, 0.006))
    put("i_a", word("A", "Helvetica", 2.9, k, RELIEF, 0.01))


def cross(k=30):
    s = 3
    im = art.Image.new("RGBA", (4 * k * s, 4 * k * s), (24, 24, 26, 0))
    d = art.ImageDraw.Draw(im)
    for a in ((1.7, 0.4, 2.3, 3.6), (0.4, 1.7, 3.6, 2.3)):
        d.rounded_rectangle([v * k * s for v in a], 0.2 * k * s, fill=(24, 24, 26, 255))
    return im.resize((4 * k, 4 * k), art.Image.LANCZOS)


def service(k=13, w=69.0, h=6.6):
    """The model strip under the SCSI port. No serial number."""
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (158, 154, 168))
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=(132, 128, 142), width=3)
    d.text(
        (6.0 * k, 4.4 * k), "SvCd: S240   Ser #:", font=art.font("Helvetica", 2.7 * k), fill=(56, 54, 66), anchor="ls"
    )
    return im


def dc_face(w=15.6, h=7.0):
    """DC input: a tongue with six small and two large contacts (figure B-1)."""
    s = [(0, 0, w - 1.4, h - 1.6, (8, 8, 9)), (0, 0, w - 4.6, 1.9, (46, 46, 49))]
    s += [((i - 1) * 2.1, z, 0.9, 0.8, (170, 142, 78)) for i in range(3) for z in (0.75, -0.75)]
    s += [(q * 4.6, 0, 1.3, 2.0, (170, 142, 78)) for q in (-1, 1)]
    return pt.face_art(w, h, slots=s)


def artwork(a):
    at, out = art.Atlas(2048, 1024), {}

    def put(name, pic):
        out[name] = (at.add(pic), pic.width / pic.height)

    put("station", station())
    put("voyager", word("Voyager", "Futura:medium", 26.8))
    put("sun", sun_mark.brand(240, INK, sub=False))
    put("diamond", sun_mark.brand(200, INK, part="diamond"))
    put("cross", cross())
    marks(put)
    for c in sorted({c for c, *_ in L.fronts()}):
        put("f_" + c, art.text(c, "Lato:medium", 70, INK))
    at.im.save(f"{a}/voy_decals.png")

    at = art.Atlas(1024, 1024, (0, 0, 0, 255), 6)
    out["swatch"] = {}
    put("service", service().convert("RGBA"))
    put("db25", pt.face_art(39.3, 8.7, pt.rows(25)))
    pins = [(-8.4 + 2.77 * i, 1.5, 0.62) for i in range(5)] + [(-7.0 + 2.77 * i, -1.3, 0.62) for i in range(5)]
    put("13w3", pt.face_art(39.3, 8.7, pins, coax=[(x, 0, 2.7) for x in (-13.9, 8.7, 15.8)]))
    put("hd50", pt.scsi50_art())
    x = [(i - 6) * 1.27 for i in range(13)]
    put(
        "hd26",
        pt.face_art(
            18.0,
            5.4,
            [(q, z, 0.42) for q in x for z in (0.6, -1.5)],
            [(q, z, 0.42, 0.42, (206, 200, 184)) for q in x for z in (0.6, -1.5)],
        ),
    )
    put("minidin", pt.minidin_art(9.6))
    put("dc", dc_face())
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGBA", (20, 20), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/voy_print.png")

    ks = L.keys()
    for k in ks:  # the four media keys wear the Type 5's icons: photo A shows the same ones
        k.items = [
            ("fn", x, y, s, sun.icon(v)) if kind == "media" else (kind, x, y, s, v) for kind, x, y, s, v in k.items
        ]
    out["keys"] = kb.legends(ks, f"{a}/voy_keys.png", INK, "Lato:medium", sun.TOPCUT)
    return out
