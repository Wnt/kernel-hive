"""Printed and moulded marks of the Atari TT030, the TTM194 and their keyboard, drawn here. The Fuji mark and the
ATARI lettering are the outlines traced for the 1040STF (atarist_art.py). Pure Pillow, runs in the system Python."""

import math
import pathlib

import art
from machines import atarist_art as st
from machines.atarist_art import INK, SS, Plate, inked, mask, relief, shape, small, textmask

GREEN = (20, 92, 78)  # the ATARI of the TT badge and of the monitor

# colours that need no texture: one patch each in the atlas
SWATCH = {
    "black": "#1b1b1d", "socket": "#29292c", "void": "#0b0b0c", "rubber": "#1d1d1f", "seam": "#4a4740",
    "reset": "#a9a69a", "lens": "#4e5547", "rim": "#c9c4b0", "flap": "#7c7a71", "pin": "#cdb06a", "vme": "#d3d0c6",
    "rocker": "#a59d92", "rcawhite": "#d9d6cd", "rcared": "#a5352c", "dial": "#a7a496", "swgrey": "#b3afa1", "fkey": "#c9c4b4",
    "cord": "#bab6aa", "mcord": "#c0bcae", "kcord": "#cfcabc", "power": "#232325", "ball": "#8d8a82", "pad": "#dedcd4",
}  # fmt: skip


def screen():
    """The station's own first picture (Atari System V, monochrome desktop), written beside this file."""
    here = pathlib.Path(__file__).with_name("tt030_screen.webp")
    if not here.exists():
        raise FileNotFoundError(f"{here}: convert the station's screen capture to it")


def badge(k):
    """Silver foil strip of the front, 97 x 6.6 mm with leaning ends: Fuji in white relief, ATARI in green, TT030."""
    kk, w, h = k * SS, 97.0, 6.6
    im = art.Image.new("RGB", (round(w * kk), round(h * kk)), (166, 168, 163))
    d = art.ImageDraw.Draw(im)
    u = 4.3 / 372  # the lettering is 4.3 mm high
    y = 1.05
    fuji = shape(mask(*im.size), [[c] for c in st.FUJI], u * kk, 38 - 4.8 / u, 30 - y / u)
    word = shape(mask(*im.size), st.ATARI, u * kk, 615 - 11.2 / u, 30 - y / u)
    name = mask(*im.size)
    n = art.ImageDraw.Draw(name)
    # TT030: two heavy slab T's and round outlined figures, read off the straightened front photo
    x = 75.6
    for i in range(2):
        a = x + i * 3.9
        n.polygon(
            [
                (p * kk, q * kk)
                for p, q in (
                    (a, 1.2),
                    (a + 3.7, 1.2),
                    (a + 3.7, 2.7),
                    (a + 2.75, 2.7),
                    (a + 2.75, 5.4),
                    (a + 0.95, 5.4),
                    (a + 0.95, 2.7),
                    (a, 2.7),
                )
            ],
            fill=255,
        )
    for i, c in enumerate("030"):
        a = x + 7.95 + i * 2.75
        t = 0.52
        if c == "0":
            n.rounded_rectangle([v * kk for v in (a, 1.2, a + 2.35, 5.4)], radius=1.1 * kk, fill=255)
            n.rounded_rectangle([v * kk for v in (a + t, 1.2 + t, a + 2.35 - t, 5.4 - t)], radius=0.62 * kk, fill=0)
        else:
            for q0, q1 in ((1.2, 3.55), (3.05, 5.4)):
                n.rounded_rectangle([v * kk for v in (a, q0, a + 2.3, q1)], radius=1.0 * kk, fill=255)
            for q0, q1 in ((1.2 + t, 3.05), (3.55, 5.4 - t)):
                n.rounded_rectangle([v * kk for v in (a - 0.4, q0, a + 2.3 - t, q1)], radius=0.6 * kk, fill=0)
            n.rectangle([v * kk for v in (a - 0.4, 2.2, a + 0.35, 4.4)], fill=0)
    for m in (fuji, name):
        im.paste((112, 114, 110), (round(0.1 * kk), round(0.12 * kk)), m)
        im.paste((232, 233, 229), (0, 0), m)
    im.paste(GREEN, (0, 0), word)
    b = [(0.0, h - 0.12), (6.0, 0.12), (w - 0.1, 0.12), (w - 6.1, h - 0.12)]
    d.line([(p * kk, q * kk) for p, q in [*b, b[0]]], fill=(74, 74, 70), width=round(0.26 * kk))
    return small(im)


def rating(k):
    """Grey label under the computer, 208 x 56.4 mm. No serial number."""
    p = Plate(208, 56.4, k, (158, 158, 148), (232, 232, 226))
    p.frame(2, 2, 206, 54.4, 2.0, 0.3)
    p.mark(5, 4.4, 7.4)
    p.text(5, 19.2, "TT030", 2.3, "b")
    p.text(33, 19.2, "US", 2.3, "b")
    p.line((5, 21.2), (37, 21.2))
    for i, s in enumerate(("ATARI CORPORATION", "MADE IN TAIWAN")):
        p.text(5.4, 25.2 + i * 3.4, s, 1.8, "b")
    for y, s in ((38.4, "Memory:"), (46.6, "Hard Disk:")):
        p.text(5, y, s, 1.8)
        p.line((5, y + 2.0), (100, y + 2.0))
    for i, s in enumerate(
        (
            "THIS DEVICE COMPLIES WITH PART 15 OF THE FCC RULES.",
            "OPERATION IS SUBJECT TO THE FOLLOWING CONDITIONS:",
            "(1) THIS DEVICE MAY NOT CAUSE HARMFUL INTERFERENCE;",
            "(2) THIS DEVICE MUST ACCEPT ANY INTERFERENCE",
            "RECEIVED, INCLUDING INTERFERENCE THAT MAY CAUSE",
            "UNDESIRED OPERATION.",
        )
    ):
        p.text(40, 18.4 + i * 2.7, s, 1.35)
    p.d.ellipse([v * p.k for v in (76, 5, 83, 12)], outline=p.ink, width=round(0.35 * p.k))
    p.text(78.6, 9.2, "U", 2.6, "b", "ms")
    p.text(80.6, 10.8, "L", 2.6, "b", "ms")
    for y, a, b, c in ((8.0, "100-120V", "50/60 Hz", "3.0A"), (11.8, "200-240V", "50/60 Hz", "1.5A")):
        for x, s in ((106, a), (131, "~  " + b), (157, c)):
            p.text(x, y, s, 2.1)
    p.d.rectangle([v * p.k for v in (106, 15.4, 203, 19.0)], fill=p.ink)
    bg = (140, 140, 130)
    p.text(107, 18.1, "CAUTION", 1.9, "b", ink=bg)
    p.text(154, 18.1, "WARNING", 1.9, "b", "ms", ink=bg)
    p.text(202, 18.1, "AVIS", 1.9, "b", "rs", ink=bg)
    for i, s in enumerate(
        ("To prevent electrical shock, do not", "remove cover. Refer servicing to", "qualified service personnel.")
    ):
        p.text(106, 23.2 + i * 2.8, s, 1.5)
    for i, s in enumerate(("Risque de choc electrique", "Ne pas ouvrir")):
        p.text(203, 23.2 + i * 2.8, s, 1.5, anchor="rs")
    p.line((106, 32.0), (203, 32.0))
    p.text(106, 37.6, "ATARI CORPORATION, SUNNYVALE, CA 94089-1302", 2.0, "b", width=84)
    p.text(106, 46.4, "SERIAL NUMBER:", 2.0, "b", width=29)
    p.line((137, 46.8), (203, 46.8))
    return p.done()


def monitor_rating(k):
    p = Plate(100, 50.4, k, (190, 188, 178), (52, 51, 48))
    p.mark(5, 4.4, 7.4)
    p.text(5, 19.4, "MODEL: TTM194", 2.4, "b")
    for i, s in enumerate(("MONOCHROME MONITOR", "ATARI CORPORATION", "SUNNYVALE, CA 94089", "SERIAL NO:")):
        p.text(5, 25.4 + i * 5.2, s, 1.9)
    p.line((24, 41.6), (95, 41.6))
    return p.done()


def logo(k, h, ink):
    """ATARI alone, h mm high."""
    kk, u = k * SS, h / 372
    return inked(small(shape(mask((1240 * u + 0.4) * kk, (h + 0.5) * kk), st.ATARI, u * kk, 612, 6)), ink)


def hd15(k):
    """Face of the 15-pin high-density socket."""
    kk = k * SS
    im = art.Image.new("RGB", (round(16.3 * kk), round(7.9 * kk)), (58, 60, 68))
    d = art.ImageDraw.Draw(im)
    for r, y in enumerate((-1.98, 0, 1.98)):
        for i in range(5):
            cx, cy = (8.15 + (i - 2) * 2.29 + (0.38, -0.76, 0.38)[r]) * kk, (3.95 + y) * kk
            for q, c in ((0.78, (82, 84, 92)), (0.66, (5, 5, 6))):
                d.ellipse((cx - q * kk, cy - q * kk, cx + q * kk, cy + q * kk), fill=c)
    return small(im)


def well(k):
    """Floor of a male D connector; its pins are solid."""
    return art.Image.new("RGB", (round(16.9 * k), round(7.9 * k)), (22, 22, 24))


def minidin(k):
    """Eight-pin mini-DIN socket of the LAN port, its key way below."""
    kk, r = k * SS, 4.6
    im = art.Image.new("RGB", (round(2 * r * kk),) * 2, (38, 38, 42))
    d = art.ImageDraw.Draw(im)
    for x, y in ((-2.1, 2.0), (0, 2.3), (2.1, 2.0), (-2.7, 0.2), (0, 0.2), (2.7, 0.2), (-1.3, -1.9), (1.3, -1.9)):
        d.ellipse([v * kk for v in (r + x - 0.55, r - y - 0.55, r + x + 0.55, r - y + 0.55)], fill=(168, 150, 104))
        d.ellipse([v * kk for v in (r + x - 0.32, r - y - 0.32, r + x + 0.32, r - y + 0.32)], fill=(8, 8, 9))
    d.rectangle([v * kk for v in (r - 1.0, 2 * r - 1.3, r + 1.0, 2 * r)], fill=(8, 8, 9))
    return small(im)


def pc_icon(k):
    """Small computer with its keyboard as printed on the serial plate, 7 x 7 mm."""
    kk = k * SS
    im = mask(7 * kk, 7 * kk)
    d = art.ImageDraw.Draw(im)
    p = lambda *q, f=255: d.polygon([(x * kk, y * kk) for x, y in q], fill=f)  # noqa: E731
    p((2.6, 1.4), (4.6, 0.2), (6.6, 1.2), (6.6, 4.0), (4.6, 5.4), (2.6, 4.4))
    p((2.85, 1.85), (4.4, 2.6), (4.4, 4.9), (2.85, 4.2), f=0)
    p((3.15, 2.4), (4.1, 2.85), (4.1, 4.25), (3.15, 3.8))
    for i in range(3):
        for j in range(4):
            x, y = 0.4 + i * 0.62 + j * 0.62, 5.1 - i * 0.36 + j * 0.42
            p((x, y), (x + 0.42, y - 0.24), (x + 0.86, y + 0.04), (x + 0.44, y + 0.3))
    return inked(small(im), (40, 40, 42))


def scsi_icon(k):
    """Diamond with a slash, 6 x 6 mm."""
    kk = k * SS
    im = mask(6 * kk, 6 * kk)
    d = art.ImageDraw.Draw(im)
    d.line(
        [(x * kk, y * kk) for x, y in ((3, 0.6), (5.4, 3), (3, 5.4), (0.6, 3), (3, 0.6), (5.4, 3))],
        fill=255,
        width=round(0.55 * kk),
        joint="curve",
    )
    d.line([(x * kk, y * kk) for x, y in ((1.8, 4.2), (4.2, 1.8))], fill=255, width=round(0.5 * kk))
    return relief(im, k)


def dial(kind, k):
    """Marks at the two wheels: a sun, a half-filled disc; 5 x 5 mm."""
    kk = k * SS
    im = mask(5 * kk, 5 * kk)
    d = art.ImageDraw.Draw(im)
    if kind == "bright":
        d.ellipse([v * kk for v in (1.5, 1.5, 3.5, 3.5)], outline=255, width=round(0.3 * kk))
        for i in range(8):
            c, s = math.cos(i * math.tau / 8), math.sin(i * math.tau / 8)
            d.line([((2.5 + q * c) * kk, (2.5 + q * s) * kk) for q in (1.5, 2.2)], fill=255, width=round(0.3 * kk))
    else:
        d.ellipse([v * kk for v in (0.8, 0.8, 4.2, 4.2)], outline=255, width=round(0.3 * kk))
        d.pieslice([v * kk for v in (0.8, 0.8, 4.2, 4.2)], -90, 90, fill=255)
    return inked(small(im), (70, 68, 62))


def artwork(a, keys, size):
    from machines.atarist_art_keys import KPPM, keytop

    screen()
    out, pics = {}, []

    def put(name, pic, k):
        """The entry holds the print's rect and its true width and height in mm."""
        pics.append((name, pic.convert("RGBA"), k))

    put("rating", rating(11), 11)
    put("badge", badge(28), 28)
    put("ttmrating", monitor_rating(11), 11)
    put("ttmlogo", logo(24, 7.4, GREEN), 24)
    put("moulabel", st.mouse_label(16), 16)
    k = 20
    for n in ("phone", "printer", "harddisk", "floppy", "monitor", "slashes", "note", "in", "out"):
        put("i_" + n, st.icon(n, k), k)
    put("i_scsi", scsi_icon(k), k)
    for s in (
        "SCSI",
        "Floppy",
        "ACSI",
        "Printer",
        "Monitor",
        "Modem 1",
        "Modem 2",
        "VME",
        "Power",
        "Audio",
        "R",
        "L",
        "Reset",
        "LAN",
        "MIDI",
        "Out",
        "In",
        "Cartridge",
        "Keyboard",
    ):
        put("w_" + s, relief(textmask(s, 2.5, k, squeeze=1.05), k, 0.15, 200, 200), k)
    for s in ("Serial 1", "Serial 2"):
        put(s, inked(small(textmask(s, 2.3, 24)), (44, 44, 46)), 24)
    put("pc", pc_icon(24), 24)
    m = mask(5 * k * SS, 5 * k * SS)
    d = art.ImageDraw.Draw(m)
    d.ellipse([v * k * SS for v in (0.6, 0.6, 4.4, 4.4)], fill=255)
    d.ellipse([v * k * SS for v in (1.5, 1.5, 3.5, 3.5)], fill=0)
    put("i_O", relief(m, k), k)
    m = mask(2.4 * k * SS, 5 * k * SS)
    art.ImageDraw.Draw(m).rectangle([v * k * SS for v in (0.8, 0.6, 1.6, 4.4)], fill=255)
    put("i_I", relief(m, k), k)
    m = mask(9 * k * SS, 5 * k * SS)
    p = [((0.9 + 7.2 * i / 40) * k * SS, (2.5 - 1.2 * math.sin(math.tau * i / 40)) * k * SS) for i in range(41)]
    art.ImageDraw.Draw(m).line(p, fill=255, width=round(0.8 * k * SS), joint="curve")
    put("i_ac", relief(m, k), k)
    for n, h in (("i_fuji", 9.4), ("i_fujis", 4.7)):
        m = shape(mask(1.43 * h * k * SS, 1.07 * h * k * SS), [[c] for c in st.FUJI], h / 372 * k * SS, 20, 26)
        put(n, relief(m, k, 0.18, 210, 210, 60), k)
    for i in range(10):
        put(f"F{i + 1}", inked(small(textmask(f"F{i + 1}", 2.0, k, "b")), INK), k)
    for s in "10":
        put("sw" + s, inked(small(textmask(s, 5.0, k)), (60, 59, 55)), k)
    put("i_bright", dial("bright", k), k)
    put("i_contrast", dial("contrast", k), k)
    face = (52, 54, 62)
    put("db25f", st.dsub(12, 38.4, 7.9, (13, 12), False, face), 12)
    put("db19f", st.dsub(12, 30.1, 7.9, (10, 9), False, face), 12)
    put("db9f", st.dsub(14, 16.9, 7.9, (5, 4), False, face), 14)
    put("db9m", well(8), 8)
    put("hd15f", hd15(16), 16)
    put("din5", st.dinface(14, 6.1, 5), 14)
    put("din14", st.dinface(14, 7.7, 14), 14)
    put("minidin8", minidin(18), 18)
    put("edge", st.edge_slot(10), 10)
    put("cross", st.cross(12), 12)
    put("grip", st.grip(16), 16)
    put("ballring", st.ballring(9), 9)
    for n, c in SWATCH.items():
        put("s_" + n, art.Image.new("RGB", (12, 12), c), 12)
    at = art.Atlas(4096, 2048, pad=4)
    for name, pic, kk in sorted(pics, key=lambda q: -q[1].height):
        out[name] = (at.add(pic), pic.width / kk, pic.height / kk)
    at.im.save(f"{a}/tt030_prints.png")
    ks = art.Atlas(2048, 2048, bg=(*st.KEYBG, 255), pad=3)
    caps = [keytop(*(size(q) if q["label"] else (6, 6)), q["label"]).convert("RGBA") for q in keys]
    tops = [None] * len(caps)
    for i in sorted(range(len(caps)), key=lambda i: -caps[i].height):
        tops[i] = ks.add(caps[i])
    ks.im.convert("RGB").save(f"{a}/tt030_keys.png")
    mid = lambda r: ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)  # noqa: E731
    return {
        "p": out,
        "keys": tops,
        "blank": (0.999, 0.001),
        "swatch": {n: mid(out["s_" + n][0]) for n in SWATCH},
        "ppm": KPPM,
    }
