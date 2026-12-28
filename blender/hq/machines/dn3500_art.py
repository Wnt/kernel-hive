"""Prints of the closed Apollo DN3500: badge, words at the lamps, the maker's labels, faces of the sockets, plain colours.

The word "apollo" is drawn from circles and bars, as it was traced from the photo. The serial number, its bar code and the paper with
handwriting on the photographed machine are left out."""

import math

import art
import ports

SANS = "Helvetica"
BOLD = "Helvetica:style=Bold"
WORD_INK, BLUE, GREY, INK = (112, 98, 76), (34, 48, 112), (98, 92, 68), (40, 40, 42)
SWATCH = {
    "groove": "#c2b189", "dark": "#3a3222", "void": "#070706", "black": "#1a1a1b", "cap": "#232324", "key": "#83817c", "bore": "#3b3936", "resin": "#a7a08c", "bracket": "#a3998a", "edge": "#4c4f4d", "lip": "#6c7171", "shell": "#a29f91",
    "lens_pwr": "#1b2016", "lens_a": "#24150f", "lens_floppy": "#2c9a5c", "lens_rxlk": "#2a7a30", "lens_cnct": "#8c7f22",
}  # fmt: skip
FCC = (
    "THIS EQUIPMENT COMPLIES WITH THE REQUIREMENTS IN",
    "PART 15 OF FCC RULES AND CANADIAN DEPARTMENT",
    "OF COMMUNICATIONS FOR A CLASS A COMPUTING DEVICE.",
    "OPERATION OF THIS EQUIPMENT IN A RESIDENTIAL",
    "AREA MAY CAUSE UNACCEPTABLE INTERFERENCE TO",
    "RADIO AND TV RECEPTION REQUIRING THE OPERATOR",
    "TO TAKE WHATEVER STEPS ARE NECESSARY TO",
    "CORRECT THE INTERFERENCE.",
)


def fit(im, s, spec, box, ink):
    """Word drawn to fill `box` (x0, y0, x1, y1) of the picture; x1 None keeps the letters' own width."""
    x0, y0, x1, y1 = box
    t = art.text(s, spec, 160, ink, 0)
    h = max(round(y1 - y0), 1)
    w = max(round(t.width * h / t.height if x1 is None else x1 - x0), 1)
    t = t.resize((w, h), art.Image.LANCZOS)
    im.paste(t, (round(x0), round(y0)), t)


def apollo(im, box, ink, heavy=1.0):
    """The maker's word: rings, and bars that touch them. Measures are pixels of the close photo of the badge."""
    x0, y0, k = box
    big = 4
    w, h = round(150 * k * big), round(48 * k * big)
    t = art.Image.new("L", (w, h), 0)
    d = art.ImageDraw.Draw(t)
    q, half = k * big, 1.75 * heavy

    def ring(cx):
        for r, c in ((13.6, 255), (13.6 - 2 * half, 0)):
            d.ellipse([(cx - r) * q, (22 - r) * q, (cx + r) * q, (22 + r) * q], fill=c)

    rings, bars = (
        (14.0, 48.2, 81.5, 133.2),
        ((26.0, 8.4, 34.6), (36.6, 8.4, 43.6), (101.6, 0.0, 34.6), (111.4, 0.0, 34.6)),
    )
    for cx in rings:
        ring(cx)
    for x, a, b in bars:
        d.rectangle([(x - half) * q, a * q, (x + half) * q, b * q], fill=255)
    t = t.resize((w // big, h // big), art.Image.LANCZOS)
    im.paste(art.Image.new("RGB", t.size, ink), (round(x0), round(y0)), t)


def badge():
    """38.6 x 38.3 mm at 16 pixels a millimetre."""
    k = 3.5  # pixels for each pixel of the photo, 176 wide
    im = art.Image.new("RGB", (616, 612), (214, 207, 160))
    apollo(im, (13.5 * k, 33 * k, k), BLUE)
    fit(im, "DOMAIN SERIES", BOLD, (13 * k, 95 * k, 167 * k, 108.6 * k), GREY)
    fit(im, "3500", SANS, (45.5 * k, 116.4 * k, 136 * k, 145.4 * k), GREY)
    art.ImageDraw.Draw(im).rectangle((0, 0, 615, 611), outline=(58, 48, 22), width=6)
    return im


def rounded(w, h, bg, r=18):
    """Label with round corners on the colour of the zinc."""
    im = art.Image.new("RGB", (w, h), (208, 215, 218))
    art.ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=bg)
    return im


def fcc():
    im = rounded(1044, 294, (224, 227, 227))
    for i, s in enumerate(FCC):
        fit(im, s, BOLD, (52, 26 + 29.5 * i, None, 26 + 29.5 * i + 20), (52, 54, 54))
    art.ImageDraw.Draw(im).rectangle((900, 212, 985, 226), fill=(104, 105, 102))
    return im


def volts():
    """The yellow label over the voltage switch."""
    k = 5.0  # pixels for each pixel of the photo, 119 wide
    im = rounded(684, 451, (238, 230, 26), 10)
    fit(im, "100-120", BOLD, (7 * k * 1.15, 6 * k * 1.15, 51 * k * 1.15, 14 * k * 1.15), INK)
    fit(im, "/ 220-240", SANS, (56 * k * 1.15, 6 * k * 1.15, 112 * k * 1.15, 14.4 * k * 1.15), INK)
    q = [(38, 25), (56, 31), (52.5, 34), (66.5, 52), (57.5, 58.5), (43.5, 40), (40.5, 42)]
    art.ImageDraw.Draw(im).polygon([(x * 5.75, y * 5.75) for x, y in q], fill=(28, 24, 26))
    return im


def strip():
    """Paper strip with the names of the switches and sockets, 125 x 6.3 mm at 12 pixels a millimetre."""
    im = rounded(1500, 76, (250, 250, 248), 14)
    for s, x0, x1 in (("SW1", 145, 223), ("SW2", 348, 428), ("P2", 732, 774), ("P1", 1105, 1146)):
        a, b = ((x - 61) / 8.95 * 12 for x in (x0, x1))
        fit(im, s, BOLD, (a, 20, b, 56), (30, 30, 32))
    return im


def output():
    im = art.Image.new("RGBA", (560, 190), (*INK, 0))
    fit(im, "OUTPUT", BOLD, (0, 0, 400, 80), INK)
    fit(im, "V~100-120 / 220-240", SANS, (10, 106, 552, 142), INK)
    fit(im, "A 2.0 / 1.0", SANS, (10, 154, 280, 188), INK)
    return im


def hub():
    """Silver label on the hub of the supply's fan. Its small print cannot be read: grey lines."""
    n = 330
    im = art.Image.new("RGB", (n, n), (168, 166, 152))
    d = art.ImageDraw.Draw(im)
    ink = (84, 82, 74)
    for x in (62, 108, 196, 238):
        d.line((x, 40, x, 292), fill=ink, width=3)
    for x in (28, 42, 80, 92, 126, 142, 158, 176, 214, 226):
        for y in range(76, 262, 34):
            d.rectangle((x, y, x + 6, y + 20 + (x + y) % 9), fill=ink)
    d.line((62, 66, 262, 66), fill=ink, width=3)
    d.ellipse((190, 22, 226, 58), outline=ink, width=8)
    d.rectangle((92, 30, 122, 54), fill=ink)
    d.rectangle((262, 40, 330, 292), fill=(40, 40, 38))
    return im


def ring_word():
    """DOMAIN RING in two columns of standing letters, as on the bracket of the ring board."""
    im = art.Image.new("RGBA", (76, 210), (*INK, 0))
    for word, x, y0 in (("DOMAIN", 0, 0), ("RING", 46, 34)):
        for i, c in enumerate(word):
            fit(
                im,
                c,
                BOLD,
                (x + (9 if c == "I" else 0), y0 + 35 * i, x + (15 if c == "I" else 24), y0 + 35 * i + 27),
                INK,
            )
    return im


def cross(n=64):
    im = art.Image.new("RGBA", (n, n), (20, 20, 20, 0))
    d = art.ImageDraw.Draw(im)
    a, b = n * 0.42, n * 0.58
    d.rectangle((n * 0.1, a, n * 0.9, b), fill=(48, 48, 46, 255))
    d.rectangle((a, n * 0.1, b, n * 0.9), fill=(48, 48, 46, 255))
    return im


def din8(n=536):
    """Eight-pin DIN as in the photo: a ring of seven long openings and one in the middle, a bright contact in each, the key above."""
    im = art.Image.new("RGB", (n, n), (92, 93, 97))
    d, k = art.ImageDraw.Draw(im), n / 13.4
    for x, z in ((-2.3, 2.9), (2.3, 2.9), (-3.4, 0.7), (3.4, 0.7), (-2.5, -1.9), (2.5, -1.9), (0, -2.9), (0, 1.0)):
        r = math.hypot(x, z)
        ux, uz = (0, 1) if x == 0 else (x / r, z / r)
        a, b = ((x + q * ux * 1.05, z + q * uz * 1.05) for q in (-1, 1))
        for (p, q), (v, w), wide, ink in ((a, b, 1.35, (4, 4, 5)), ((x, z), b, 0.55, (246, 242, 226))):
            e = [((p + 6.7) * k, (6.7 - q) * k), ((v + 6.7) * k, (6.7 - w) * k)]
            d.line(e, fill=ink, width=round(wide * k))
            for cx, cy in e:
                t = wide * k / 2
                d.ellipse((cx - t, cy - t, cx + t, cy + t), fill=ink)
    d.rectangle((n / 2 - 1.0 * k, 0, n / 2 + 1.0 * k, 1.5 * k), fill=(4, 4, 5))
    return im.resize((n // 2, n // 2), art.Image.LANCZOS)


def coax_face(n):
    from machines import dn3500_sockets as sockets

    im = ports.face_art(sockets.W3[0] + 0.4, sockets.W3[1] + 0.4, sockets.PINS6 if n == 6 else (), bg=(52, 196, 136))
    d, k = art.ImageDraw.Draw(im), ports.PPM
    for x, z, r in sockets.COAX[n]:
        cx, cy = im.width / 2 + x * k, im.height / 2 - z * k
        for q, c in (
            (r + 0.5, (60, 70, 50)),
            (r + 0.3, (226, 158, 58)),
            (r * 0.62, (150, 88, 26)),
            (r * 0.4, (236, 176, 74)),
            (r * 0.14, (40, 26, 10)),
        ):
            d.ellipse((cx - q * k, cy - q * k, cx + q * k, cy + q * k), fill=c)
    return im


def ribbon():
    s = [(0, 0, 57.0, 3.4, (6, 6, 6))]
    s += [((i - 12) * 2.16, z, 0.8, 1.1, (206, 154, 62)) for i in range(25) for z in (2.5, -2.5)]
    return ports.face_art(64.8, 10.2, slots=s, bg=(24, 24, 24))


def zinc(path, n=512):
    """Tile for `speck`: galvanised sheet, a faint patchwork of crystals over softer clouds. No stains."""
    import numpy as np

    rng = np.random.default_rng(3500)
    tone = np.full((n, n), 238.0)
    yy, xx = np.mgrid[0:n, 0:n]
    for q, depth in ((64, 2.8), (32, 3.6)):  # crystals of 3 and 6 mm that meet at sharp edges
        px, py, patch = rng.random((q, q)), rng.random((q, q)), rng.normal(0, depth, (q, q))
        gx, gy = xx * q / n, yy * q / n
        best, pick = np.full((n, n), 9.0), np.zeros((n, n))
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                cx, cy = gx.astype(int) + i, gy.astype(int) + j
                d = (cx + px[cy % q, cx % q] - gx) ** 2 + (cy + py[cy % q, cx % q] - gy) ** 2
                best, pick = np.where(d < best, d, best), np.where(d < best, patch[cy % q, cx % q], pick)
        tone += pick
    for u, v in ((1, 2), (2, -1), (3, 2), (1, -4), (4, 1)):
        tone += 1.7 * np.sin(math.tau * (u * xx + v * yy) / n + rng.uniform(0, math.tau))
    art.Image.fromarray(np.clip(tone, 0, 255).astype("uint8")).convert("RGB").save(path)


def artwork(a):
    from machines import dn3500_label as label
    from machines import dn3500_sockets as sockets

    zinc(f"{a}/dn_zinc.png")

    out = {"swatch": {}}
    dt = art.Atlas(1024, 512, pad=5)
    pt = art.Atlas(2048, 2048, bg=(24, 24, 26, 255), pad=5)

    def put(name, pic, atlas=dt):
        out[name] = (atlas.add(pic), pic.width / pic.height)

    for w in ("PWR", "D", "C", "B", "A"):
        put("w_" + w, art.text(w, SANS, 70, WORD_INK, 0))
    for w in ("RXLK", "CNCT"):
        put("w_" + w, art.text(w, BOLD, 50, INK, 0))
    for w in ("I", "O"):
        put("w_" + w, art.text(w, SANS, 60, (222, 222, 218), 0))
    put("w_DOMAIN RING", ring_word())
    put("cross", cross())
    put("output", output())
    dt.im.save(f"{a}/dn_decals.png")
    for name, pic in (
        ("maker", label.maker()),
        ("fcc", fcc()),
        ("volts", volts()),
        ("strip", strip()),
        ("badge", badge()),
        ("hub", hub()),
    ):
        put(name, pic, pt)
    w, h, _s = ports.DSUB[25]
    put("d25", ports.face_art(w + 0.4, h + 0.4, ports.rows(25), bg=(38, 38, 40)), pt)
    w, h, _s = sockets.D37
    put("d37", ports.face_art(w + 0.4, h + 0.4, ports.rows(37), bg=(38, 38, 40)), pt)
    put("din8", din8(), pt)
    put("w3", coax_face(3), pt)
    put("w5", coax_face(6), pt)
    put("rib50", ribbon(), pt)
    for n, c in SWATCH.items():
        r = pt.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    pt.im.convert("RGB").save(f"{a}/dn_prints.png")
    return out
