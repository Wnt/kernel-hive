"""Prints of the closed Symbolics XL1200: badge, the words the User's Guide gives to the lights, faces of the sockets, plain colours."""

import art
import ports

from machines import symbolics3600_marks as marks

INK = (74, 74, 72)
SANS = "Helvetica"
SWATCH = {
    "black": "#18181a", "void": "#060607", "dark": "#26272a", "bezel": "#1e1f21", "blank": "#131315", "cap": "#28292c", "field": "#8b837c", "bridge": "#c9cbca", "clamp": "#999b99",
    "redoff": "#7a3a2a", "greenoff": "#7f9688", "ledred": "#6e2320", "ledgreen": "#2b5a35", "ledyellow": "#8a7a2c", "rocker": "#8c2320", "nylon": "#cfcab8", "label": "#3c3d46",
    "cable": "#1a1a1c", "pcb": "#1f4a35", "rail": "#c4c8c8", "amber": "#c98a1d", "yellow": "#c79a2c", "copper": "#94623a", "wred": "#a3261f", "wblue": "#30509a", "wwhite": "#d9d7cf", "grey": "#6d7276", "floor": "#8b867e",
}  # fmt: skip
WORDS = ("RESET", "FAULT", "RUN", "U1", "U0", "+12V", "RCV", "CD", "XMT", "SCSI")


def cross(n=64):
    im = art.Image.new("RGBA", (n, n), (20, 20, 20, 0))
    d = art.ImageDraw.Draw(im)
    a, b = n * 0.42, n * 0.58
    d.rectangle((n * 0.1, a, n * 0.9, b), fill=(22, 22, 24, 255))
    d.rectangle((a, n * 0.1, b, n * 0.9), fill=(22, 22, 24, 255))
    return im


def badge(px=0.42):
    """The maker's word and the model beside it, in one line as on the photo."""
    w = marks.word(INK, px)
    t = art.text("XL1200", SANS, 226 * px, INK, 0)
    foot = round(234 * px)  # base line of the word
    im = art.Image.new("RGBA", (w.width + round(90 * px) + t.width, w.height), (*INK, 0))
    im.paste(w, (0, 0))
    im.alpha_composite(t, (w.width + round(90 * px), foot - t.height))
    return im


def artwork(a):
    out = {"swatch": {}}
    dt = art.Atlas(1024, 512, pad=5)
    pt = art.Atlas(2048, 512, bg=(24, 24, 26, 255), pad=4)

    def put(name, pic, atlas=dt):
        out[name] = (atlas.add(pic), pic.width / pic.height)

    b = badge()
    put("badge", b.resize((980, round(b.height * 980 / b.width)), art.Image.LANCZOS))
    put("cross", cross())
    for w in WORDS:
        put("w_" + w, art.text(w, SANS + ":style=Bold", 40, (60, 62, 66), 0))
    dt.im.save(f"{a}/xl_decals.png")
    for pins in (9, 15, 25):
        w, h, _s = ports.DSUB[pins]
        put(f"d{pins}", ports.face_art(w + 0.4, h + 0.4, ports.rows(pins)), pt)
    ring = [(2.6 * art_cos(i, 9), 2.6 * art_sin(i, 9), 0.42) for i in range(9)] + [
        (1.0 * art_cos(i, 3), 1.0 * art_sin(i, 3), 0.42) for i in range(3)
    ]
    put("hirose", ports.face_art(9.0, 9.0, ring, bg=(38, 38, 40)), pt)
    put(
        "scsi",
        ports.face_art(
            64.0,
            9.0,
            slots=[
                (0, 0, 56.0, 3.4, (92, 92, 96)),
                *[((i - 12) * 2.16, z, 0.9, 1.1, (168, 146, 84)) for i in range(25) for z in (2.5, -2.5)],
            ],
        ),
        pt,
    )
    for n, c in SWATCH.items():
        r = pt.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    pt.im.convert("RGB").save(f"{a}/xl_prints.png")
    return out


def art_cos(i, n):
    import math

    return math.cos(math.tau * i / n)


def art_sin(i, n):
    import math

    return math.sin(math.tau * i / n)
