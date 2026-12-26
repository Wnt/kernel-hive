"""Pictures for the inside of the Indigo2: circuit boards, chip tops, labels, punched sheet and flat cables, all in one opaque atlas
`ind_inside.png`. Drawn from indigo2_inlayout.py and photos of the loose boards and of two open machines. Serial numbers, bar codes with
content, lot and date codes are left out. Sources: indigo2.sources.md, "Inside".
"""

import math
import random

import sgi_art

from machines import indigo2_inlayout as ly
from machines.dc5800_labels import Image, put
from machines.dl380g9_inart import Sheet
from machines.dl380g9_inlabels import SILK, P, PB, canvas
from machines.gateway_inart import legs
from machines.ibm5160_open_art import mix, pack
from machines.indigo2_inlabels import (
    COLOURS,
    PAPER,
    punched,
    hatch,
    cdlabel,
    disklabel,
    psulabel,
    lift,
    flex,
    ribbon,
    connector,
    prom,
)

GREEN, DEEP, SEA, SEADEEP = (28, 84, 54), (24, 68, 44), (22, 70, 70), (18, 56, 56)
CHIP, WORDS = (56, 57, 60), (176, 178, 178)

# name: lines printed on the chip, the way they are turned, what stands on top
CHIPS = {
    "lsi_hq2": (("L1A9212", "HQ2.1MG REVA", "SGI-ISD-1993", "HONG KONG"), 180, "lsi"), "lsi_ge7": (("L1A9264", "2GE7UP REVA", "SGI-ISD-1994", "HONG KONG"), 180, "lsi"), "lsi_re3": (("L1A9213", "RE3.1MG REVA", "SGI-ISD-1993", "HONG KONG"), 180, "lsi"),
    "lsi_zrb": (("L1A5689", "ZRB1", "REVA", "KOREA"), 90, "lsi"), "lsi_s": (("L1A5688", "RB1", "REVA"), 90, "lsi"), "lsi_xmap": (("L1A7298", "XMAP7 REVA", "SGI ISD 1992", "KOREA"), 90, "lsi"), "lsi_vc1": (("L1A6654", "VC1", "REV B"), 270, "lsi"),
    "lsi_ab1": (("L1A7961", "AB1 REVB", "SGI-ISD-1993"), 180, "lsi"), "lsi_cc1": (("L1A7741", "CC1 REV A", "SGI-ISD-1993"), 180, "lsi"), "amcc": (("Q24008", "SGI CB1", "HONG KONG"), 180, "AMCC"), "bt457": (("Bt457KPJ135", "RAMDAC"), 0, "Bt"),
    "bt": (("Bt438KPJ",), 90, "Bt"), "philips": (("SAA 7199B WP", "(C)PHILIPS 1992"), 0, "PHILIPS"), "philips2": (("SAA 7191B WP", "(C)PHILIPS 1993"), 90, "PHILIPS"), "toshiba": (("TOSHIBA", "TC528257J-80"), 180, ""), "dram": (("TOSHIBA", "JAPAN"), 270, ""),
    "dram2": (("MT4C4001JDJ",), 180, ""), "vram": (("V53C664AK80",), 90, ""), "sram": (("CY7C191",), 90, ""), "soic": (("",), 0, ""), "samsung": (("KM718BV87J-12", "KOREA"), 180, "SEC"), "idt": (("71215", "S10PF"), 90, "IDT"), "asic": (("",), 0, ""),
    "adaptec": (("AIC-33C93BL",), 270, "adaptec"), "intel_a": (("N82353DT",), 90, "intel"), "intel_b": (("S82352DT", "HONG KONG"), 0, "intel"), "intel_c": (("N82357",), 90, "intel"), "lsi_eiu": (("L1A9160", "EIU1 REVA", "SGI-ISD-1993", "KOREA"), 90, "lsi"),
    "level": (("LXT907PC",), 270, "LEVEL ONE"), "maxim": (("MAX235",), 270, "MAXIM"), "codec": (("CX4216-XL6",), 90, "CRYSTAL"),
}  # fmt: skip


def key(name, w, h):
    return f"{name}{w}x{h}"


def chip(name, w, h, k=9):
    lines, turn, mark = CHIPS[name]
    a, b = (w, h) if turn % 180 == 0 else (h, w)
    im, d = canvas(a, b, k, CHIP)
    d.rectangle((2, 2, a * k - 3, b * k - 3), outline=mix(CHIP, (120, 120, 122), 0.5), width=3)
    small = min(a, b) < 12
    size = min(b * (0.3 if small else 0.085), a / max(6, max(len(t) for t in lines)) * 1.45)
    y = 0.5 * b if small and len(lines) == 1 else 0.34 * b if small else 0.5 * b
    if mark == "lsi":
        q = min(a, b) * 0.36
        x0, y0 = (a - q * 1.1) / 2 * k, 0.12 * b * k
        d.rectangle((x0, y0, x0 + q * 1.1 * k, y0 + q * 0.72 * k), outline=WORDS, width=max(3, int(0.05 * q * k)))
        put(im, a * k / 2, y0 + q * 0.37 * k, "LSI", q * 0.62 * k, WORDS, "Nimbus Roman:bold")
    elif mark:
        put(im, a * k / 2, 0.27 * b * k, mark, min(a / len(mark) * 1.2, b * 0.2) * k, WORDS, PB)
    for i, t in enumerate(lines):
        if t:
            put(im, a * k / 2, (y + i * size * 1.45) * k, t, max(7, size * k), WORDS, P)
    if not t and min(a, b) > 6:
        d.ellipse((1.4 * k, (b - 2.6) * k, 2.4 * k, (b - 1.6) * k), fill=(38, 38, 40))
    return im.rotate(turn, expand=True) if turn else im


def cube(s, x, y, mm, ink=SILK, turn=0):
    q = sgi_art.cube_flat(round(mm * s.k), ink).rotate(turn, expand=True)
    u, v = s.p(x, y)
    s.im.paste(q, (round(u - q.width / 2), round(v - q.height / 2)), q)


def ground(name, w, h, k, base, light, seed, dense=1.0):
    """Board with invented tracks and vias; its lower left corner is 0, -h."""
    s = Sheet((0, -h, w, 0), k, base)
    rng = random.Random(name + seed)
    area = (3, 3 - h, w - 3, -3)
    s.tracks(area, int(w * h / 60 * dense), light, rng)
    s.vias(area, int(w * h / 30 * dense), rng, mix(light, SILK, 0.35))
    return s, rng


def outlines(s, chips, ink):
    for x, y, w, h, *_ in chips:
        s.rect(x, -y, w + 2.4, h + 2.4, None, ink, 2)


def paste(s, base, small, rng, names=0.25, up=-1):
    """Small parts between their pads, some with a name beside them."""
    for x, y, w, h, c in small:
        flat = w > h
        s.rect(x, up * y, w + 1, h + 1, None, mix(base, SILK, 0.5))
        s.rect(x, up * y, w + 0.4 * flat, h + 0.4 * (not flat), (190, 193, 188))
        s.rect(x, up * y, w * (0.6 if flat else 1), h * (1 if flat else 0.6), COLOURS[c])
        if rng.random() < names:
            s.text(x, up * y + h / 2 + 1.1, rng.choice("CRRCQLU") + str(rng.randint(10, 999)), 1.3)


def holes(s, posts, r=3.4):
    for x, y in posts:
        s.ring(x, -y, r, (184, 184, 172))
        s.ring(x, -y, 1.7, (40, 44, 40))


def pinfield(s, x0, x1, y, rows, pitch=1.9, ink=(188, 194, 180)):
    for i in range(int((x1 - x0) / pitch)):
        for j in range(rows):
            s.ring(x0 + i * pitch, -(y + (j - (rows - 1) / 2) * 1.9), 0.5, ink)


def slotboard(name):
    parts = {"gr5": ly.GR5, "vb2": ly.VB2, "video": ly.VIDEO}[name]
    k, light = 3.25, (56, 122, 76)
    s, rng = ground(name, ly.L3, ly.W3, k, GREEN, light, "a")
    ink = mix(GREEN, SILK, 0.75)
    outlines(s, parts, ink)
    paste(s, GREEN, ly.small(name), rng)
    holes(s, ly.POSTS)
    if name == "vb2":
        pinfield(s, 91, 202, 5.5, 4)
        pinfield(s, 12, 130, 108, 4)
    elif name == "video":
        pinfield(s, 98, 202, 60, 4)
        for x, y, w, h in ((242, 21, 22, 22), (274, 20, 16, 16), (60, 86, 13, 15)):  # chips left out in the factory
            s.rect(x, -y, w, h, None, ink, 2)
            s.rect(x, -y, w - 3, h - 3, None, (170, 176, 164), 2)
        for y in range(18, 62, 4):
            s.rect(297, -y, 5, 1.6, (196, 198, 190))
        x, y, w, h = ly.VIDEO_LABEL
        s.rect(x, -y, w, h, PAPER)
        s.rect(x, -y, w * 0.72, h * 0.62, (228, 172, 40))
    else:
        s.rect(84, -97, 46, 6, None, ink, 2)
        pinfield(s, 62, 106, 97, 3, 2.54)
        s.rect(72, -91.6, 22, 2, (206, 84, 34))
    if name != "video":
        s.rect(38, -2.8, 22, 4.6, (228, 172, 40))
        s.rect(66, -2.4, 16, 4, PAPER)
        x, y, w, turn = ly.WORDS[name]
        s.text(x, -y, "SiliconGraphics", w / 7.6, SILK, PB, 180)
        cube(s, x + w / 2 + 5, -y, 7.6)
    else:
        s.text(253, -3.6, "SILICON GRAPHICS", 1.9, SILK, PB)
    return s.im


def module():
    s, rng = ground("module", ly.MW, ly.MH, 5.0, SEA, (50, 116, 110), "a")
    s.rect(38, -ly.MH / 2, 2.0, ly.MH, (182, 184, 178))  # bare strips of the earthed edge
    for x, y, w, h in ((99, 1.2, 124, 2.4), (99, 121.4, 124, 2.4), (160.6, 61, 2.8, 122)):
        s.rect(x, -y, w, h, (182, 184, 178))
    outlines(s, (*ly.MOD, ly.CPU, ly.SOCKET), mix(SEA, SILK, 0.8))
    for x, y, w, h in ly.MOD_CHIPS:
        s.rect(x, -y, w + 2, h + 2, None, mix(SEA, SILK, 0.8), 2)
    taken = [q[:4] for q in (*ly.MOD, ly.CPU, ly.SOCKET, ly.MOD_CAN, *ly.MOD_CHIPS)] + [
        (x, y, 10, 10) for x, y in (*ly.MOD_SCREWS, *ly.MOD_HOLES)
    ]
    paste(s, SEA, ly.scatter("module", taken, (42, 14, 157, 118), 90), rng, 0.4)
    pinfield(s, 50, 152, 6.0, 4, 1.9)
    holes(s, ly.MOD_HOLES, 3.6)
    holes(s, ly.MOD_SCREWS, 4.0)
    cube(s, 25.6, -26, 11.5, SILK, -90)
    s.text(28.2, -58, "SiliconGraphics", 6.3, SILK, PB, -90)
    s.text(22.2, -49, "Computer Systems", 4.0, SILK, P, -90)
    s.text(17.6, -39, "PM4", 2.4, SILK, P, -90)
    s.text(11.4, -48, "Copyright 1994", 2.4, SILK, P, -90)
    s.text(8.0, -46, "Made in U.S.A.", 2.4, SILK, P, -90)
    s.rect(9, -78, 4.6, 23, (222, 160, 34))
    return s.im


def mainboard():
    x0, y0, x1, y1 = ly.MAIN
    s = Sheet((x0, y0, x1, y1), 2.9, SEA)
    rng = random.Random("main")
    s.tracks(
        (x0 + 4, y0 + 4, x1 - 4, y1 - 4),
        900,
        (42, 102, 98),
        rng,
        (((-150, 60), (-40, 20), 30), ((-30, 140), (-140, 100), 30), ((20, 20), (-40, -120), 40)),
    )
    s.vias((x0 + 4, y0 + 4, x1 - 4, y1 - 4), 1500, rng, (120, 160, 150))
    for x, y, w, h, _ in ly.MAINCHIPS:
        s.rect(x, y, w + 2.4, h + 2.4, None, SILK, 2)
    paste(s, SEA, ly.main_small(), rng, 0.3, 1)
    for y in ly.SIMM_Y:
        s.rect((ly.SIMM_X[0] + ly.SIMM_X[1]) / 2, y, 118, 7.4, None, mix(SEA, SILK, 0.7), 1)
    cube(s, -72, 132, 8, SILK, -90)
    s.text(-71.4, 100, "SiliconGraphics", 6.0, SILK, PB, -90)
    s.text(-77.0, 108, "Computer Systems", 3.4, SILK, P, -90)
    for i, n in enumerate("ABC"):
        s.text(-66.4, ly.SIMM_Y[4 * i] - 4, n, 3.0, SILK, PB, -90)
    return s.im


def audio():
    """Small board with the two sound converters; the big place in its middle was left empty in the factory."""
    x0, y0, x1, y1 = ly.AUDIO
    w, h = x1 - x0, y1 - y0
    s, rng = ground("audio", w, h, 4.0, SEA, (50, 116, 110), "a", 0.7)
    for i in range(4):
        for j in range(30):
            s.ring(6 + 2.2 * j, -(h - 3 - 2.2 * i), 0.6, (196, 198, 186))
    s.rect(50, -46, 24, 24, None, (170, 176, 164), 10)
    s.rect(50, -46, 30, 30, None, SILK, 2)
    s.ring(50, -46, 6, (30, 62, 60))
    keep = [
        (50, 46, 32, 32),
        (56, 17, 18, 18),
        (34, 17, 18, 18),
        (w / 2, h - 6, w, 12),
        (74, 40, 6, 60),
        (20, 3, 40, 8),
    ]
    paste(s, SEA, ly.scatter("audio", keep, (4, 5, 72, 66), 70), rng, 0.4)
    return s.im


def chromate(w=120, h=60, k=4):
    """Yellow chromate on steel: olive gold that shimmers in pink and green."""
    rng = random.Random(9)
    im = Image.new("RGB", (12, 6))
    tones = ((154, 138, 86), (150, 136, 82), (142, 136, 86), (156, 133, 95), (148, 130, 80), (138, 124, 76))
    im.putdata([rng.choice(tones) for _ in range(72)])
    return im.resize((w * k, h * k), Image.Resampling.BICUBIC)


def zinc(path, seed=5):
    """Cloudy grey of galvanised sheet with fine scratches along the rolling, tileable; 180 mm wide."""
    import numpy as np

    rng, n = np.random.default_rng(seed), 512
    u, v = np.meshgrid(np.fft.fftfreq(n) * n, np.fft.fftfreq(n) * n)
    r = np.hypot(u, v)
    total = np.zeros((n, n))
    for keep, amp in (((r > 3) & (r < 22), 3.4), ((r > 22) & (r < 120), 1.6), ((abs(u) < 8) & (abs(v) > 30), 1.6)):
        q = np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n))) * keep / np.maximum(r, 1) ** 0.6).real
        total += amp * q / q.std()
    Image.fromarray(np.clip(236 + total, 0, 255).astype("uint8")).convert("RGB").save(path)


def backplane():
    w, h = ly.BP
    s, rng = ground("bp", w, h, 3.25, GREEN, (54, 118, 74), "a", 0.7)
    s.text(176, -12, "SiliconGraphics", 6.0, SILK, PB)
    cube(s, 146.4, -12, 7.0)
    s.text(176, -20.4, "Copyright 1993", 2.8, SILK)
    s.text(176, -25.6, "FH EISA BKPLN", 2.8, SILK)
    s.text(176, -30.8, "Made in USA", 2.8, SILK)
    taken = [(77, 40, 150, 76), (176, 18, 58, 34), (237, 10, 66, 22), (237, 44, 120, 14), (237, 74, 120, 14)]
    paste(s, GREEN, ly.scatter("bp", taken, (158, 24, 292, 98), 40), rng, 0.6)
    holes(s, ly.BP_SCREWS, 3.6)
    return s.im


def back(w, h, k, base, light, name):
    s, _ = ground(name, w, h, k, base, light, "b", 1.2)
    return s.im


def riser():
    """Solder side of the upright board behind the rear sockets."""
    s, _ = ground("riser", 92, 89, 4, GREEN, (46, 104, 66), "a", 0.35)
    for x0, y, n, rows in (
        (8, 24, 8, 4),
        (8, 58, 8, 4),
        (30, 24, 8, 4),
        (30, 58, 8, 4),
        (58, 40, 3, 14),
        (76, 45, 2, 22),
    ):
        for i in range(n):
            for j in range(rows):
                s.ring(x0 + 1.9 * i, -(y + (j - rows / 2) * 2.4), 0.7, (186, 190, 178))
    return s.im


def simm():
    s, _ = ground("simm", 108, 26, 5, GREEN, (70, 140, 84), "a", 0.8)
    for i in range(9):
        s.rect(9.5 + 11.1 * i, -11, 8.6, 15, CHIP)
        s.rect(9.5 + 11.1 * i, -11, 7.4, 17, None, (170, 172, 168), 2)
        s.text(9.5 + 11.1 * i, -11, "4C4001", 1.5, WORDS, P, 90)
    s.rect(54, -24.4, 100, 2.6, (206, 172, 92))
    for i in range(72):
        s.rect(54 + (i - 35.5) * 1.39, -24.4, 0.4, 2.6, (40, 70, 44))
    return s.im


def artwork(a):
    pics = {n: slotboard(n) for n in ("gr5", "vb2", "video")}
    pics |= {n + "_b": back(ly.L3, ly.W3, 1.5, DEEP, (52, 116, 70), n) for n in ("gr5", "vb2", "video")}
    x0, y0, x1, y1 = ly.MAIN
    pics |= {
        "module": module(),
        "module_b": back(ly.MW, ly.MH, 1.8, SEADEEP, (44, 110, 102), "module"),
        "main": mainboard(),
        "audio": audio(),
        "audio_b": back(ly.AUDIO[2] - ly.AUDIO[0], ly.AUDIO[3] - ly.AUDIO[1], 1.6, SEADEEP, (44, 110, 102), "audio"),
        "main_b": back(x1 - x0, y1 - y0, 1.6, SEADEEP, (44, 110, 102), "main"),
    }
    pics |= {
        "bp": backplane(),
        "bp_b": back(*ly.BP, 2.0, DEEP, (52, 116, 70), "bp"),
        "riser": riser(),
        "simm": simm(),
        "simm_b": back(108, 26, 3, GREEN, (70, 140, 84), "simm"),
    }
    pics |= {
        "grille": punched(152, 48.6),
        "boxside": punched(76, 104),
        "hatch": hatch(),
        "plugplate": punched(
            150,
            42,
            5,
            4.7,
            2.1,
            [(12, 6, 32, 18), (52, 5, 98, 10), (118, 6, 138, 18), (12, 28, 32, 36), (118, 28, 138, 36)],
        ),
        "airtray": punched(52, 70, 5, 5.2, 2.0),
    }
    pics |= {
        "cdlabel": cdlabel(),
        "disklabel": disklabel(),
        "psulabel": psulabel(),
        "lift": lift(),
        "flex": flex(60, 60),
        "ribbon": ribbon(),
        "prom": prom(),
        "chromate": chromate(),
    }
    pics |= {
        "bus": connector(134, 8, "buscol", "plugc", 60),
        "gio": connector(112, 8, "plug", "steeld", 60),
        "white": connector(110, 7.4, "ivory", "gold", 60),
        "simmslot": connector(108, 5.4, "sblack", "gold", 60),
    }
    pics |= {f"legs{n}": legs(n) for n in (8, 14, 20, 30, 40)}
    codecs = [(0, 0, 18, 18, "codec")]
    for lot in (ly.GR5, ly.VB2, ly.VIDEO, ly.MOD, ly.MAINCHIPS, codecs):
        for _, _, w, h, name in lot:
            if name != "prom" and key(name, w, h) not in pics:
                pics[key(name, w, h)] = chip(name, w, h, 5 if w > 20 else 8)
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in COLOURS.items()}
    w = 2048
    at, used = pack(pics, w, 8000)
    h = math.ceil(used / 8) * 8
    im = Image.new("RGB", (w, h), (30, 31, 33))
    rects, patch = {}, {}
    for n, (x, y) in at.items():
        p = pics[n]
        im.paste(p, (x, y))
        r = [x / w, 1 - (y + p.height) / h, (x + p.width) / w, 1 - y / h]
        if n.startswith("c:"):
            patch[n[2:]] = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
        else:
            rects[n] = [r, p.width / p.height]
    zinc(f"{a}/ind_zinc.png")
    im.save(f"{a}/ind_inside.png")
    print("[hq] ind_inside", w, h)
    return {"rects": rects, "patch": patch}
