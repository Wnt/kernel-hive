"""Pictures of what the TDZ 2000's case hides, all drawn: the main board after frames of the 1997 video, four cards whose layouts are estimates,
labels, slots and plain colours. Numbers and bar codes of the filmed machine are left out."""

import math
import random

from PIL import Image, ImageDraw

from machines import dn3500_art as sister
from machines import proliant380_inart as pl2
from machines import tdz2000_layout as lay
from machines.dl380g9_inart import Sheet
from machines.dl380g9_inlabels import canvas
from machines.ibm5160_open_art import pack


P, PB = pl2.P, pl2.PB
BOARD, SILK, TIN = (24, 76, 60), (196, 210, 202), (168, 172, 168)
COLOURS = pl2.COLOURS | {
    "goldfin": (206, 160, 86), "goldfind": (150, 112, 58), "pcbe": (74, 98, 70), "agp": (64, 48, 42), "ribbon": (158, 160, 164), "ribbonb": (40, 84, 178), "wgreen": (44, 128, 70), "shell": (176, 178, 180),
    "shelld": (118, 120, 124), "drivetop": (190, 192, 192), "hdd": (34, 35, 38), "hddt": (182, 184, 186), "nylon": (222, 220, 208), "hole": (20, 21, 23), "red": (190, 44, 38), "wyellow": (222, 184, 44), "xtal": (196, 198, 200), "pcbr": (24, 74, 52), "pcby": (30, 92, 60),
}  # fmt: skip


def legs(s, x, y, w, h, n):
    """Tinned feet round a flat pack."""
    for i in range(n):
        for side, u in ((0, w), (1, h)):
            q = (i - (n - 1) / 2) * (u - 2.0) / n
            if side:
                s.rect(x, y + q, w + 3.0, 0.42, TIN)
            else:
                s.rect(x + q, y, 0.42, h + 3.0, TIN)


def soic(s, x, y, w=10.0, h=4.0):
    for i in range(8):
        s.rect(x + (i - 3.5) * 1.27, y, 0.6, h + 2.2, TIN)
    s.rect(x, y, w, h, (34, 35, 38))


def board(back=False):
    k = 1.2 if back else 3.4
    s = Sheet(lay.SIZE, k, BOARD)
    rng = random.Random("tdz" + str(back))
    area = (4, 36, 278, 512)
    bundles = [
        ((140, 180), (180, 300), 40),
        ((180, 330), (140, 400), 44),
        ((160, 172), (70, 176), 30),
        ((210, 170), (240, 260), 26),
        ((60, 330), (60, 380), 20),
        ((200, 290), (250, 220), 24),
    ]
    s.tracks(area, 900, (66, 118, 98), rng, bundles)
    s.vias(area, 1600, rng, (120, 146, 128))
    pins = []
    for h in lay.PCI_H:
        pins += [(lay.PCI_A[0] + 2 + 1.27 * i, h + q) for i in range(64) for q in (-1.6, 1.6)]
    pins += [(lay.ISA_A[0] + 3 + 2.54 * i, lay.ISA_H + q) for i in range(52) for q in (-2, 2)]
    pins += [(lay.DIMM_A[0] + 3 + 1.27 * i, h + q) for h in lay.DIMM_H for i in range(104) for q in (-1.6, 1.6)]
    pins += [(lay.CPU_A[0] + 3 + 2 * i, h + q) for h in lay.CPU_H for i in range(65) for q in (-2.4, 2.4)]
    for x, y in pins:
        s.ring(x, y, 0.62, (150, 152, 140))
    if back:
        s.parts(pl2.small(((130, 260, 270, 500, 0.3), (120, 60, 270, 240, 0.3)), [], "tdzb"), rng, 0.0, BOARD)
        return s.im.transpose(Image.FLIP_LEFT_RIGHT)
    taken = [(a - w / 2 - 3, h - t / 2 - 3, a + w / 2 + 3, h + t / 2 + 3) for a, h, w, t, *_ in lay.CHIPS]
    taken += [(a - 8, h - 6, a + 8, h + 6) for a, h in lay.SMALL]
    taken += [(20, h - 6, 114, h + 6) for h in lay.PCI_H] + [
        (12, lay.ISA_H - 7, 160, lay.ISA_H + 7),
        (28, lay.AGP_H - 6, 110, lay.AGP_H + 6),
    ]
    taken += [(94, h - 9, 240, h + 9) for h in lay.CPU_H] + [(84, h - 6, 240, h + 6) for h in lay.DIMM_H]
    fields = (
        (116, 60, 276, 210, 0.55),
        (4, 40, 24, 200, 0.4),
        (116, 210, 276, 330, 0.6),
        (30, 210, 120, 330, 0.7),
        (30, 385, 92, 500, 0.5),
        (240, 330, 276, 500, 0.4),
        (100, 416, 236, 450, 0.4),
        (112, 90, 160, 112, 1.2),
    )
    s.parts(pl2.small(fields, taken, "tdz"), rng, 0.14, BOARD)
    for a, h in lay.SMALL:
        soic(s, a, h)
    for a, h, w, t, _z, _n, n in lay.CHIPS:
        if n:
            legs(s, a, h, w, t, n)
        elif w > 30:
            s.rect(a, h, w + 2, t + 2, (28, 84, 62))
    for a, h in lay.SCREWS:
        s.ring(a, h, 4.2, (170, 172, 162))
    names = [(68, lay.PCI_H[i] + 6.6, f"PCI SLOT {i + 1}") for i in range(6)]
    names += [(70, lay.ISA_H + 7.6, "ISA"), (168, 484, "CPU 1"), (168, 426, "CPU 2"), (76, 374, "DIMM 1")]
    for a, h, t in names:
        s.text(a, h, t, 1.9, SILK, P)
    return s.im


def chip(name, w, h, k=6):
    im, d = canvas(w, h, k, (36, 37, 40))
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=(62, 63, 66), width=2)
    if name == "bga":
        d.rounded_rectangle(
            (3 * k, 3 * k, (w - 3) * k, (h - 3) * k), 2 * k, fill=(22, 26, 27), outline=(48, 52, 52), width=3
        )
        return im
    if name == "rom":
        d.rectangle((1 * k, 1 * k, (w - 1) * k, (h - 1) * k), fill=(226, 224, 212))
        return im
    if name == "smc":
        sister.fit(im, "SMC", sister.BOLD, (w * 0.2 * k, h * 0.2 * k, w * 0.8 * k, h * 0.42 * k), (176, 178, 180))
    for i in range(3):  # print too small to read
        y = h * k * (0.52 + 0.1 * i)
        d.line((w * k * 0.22, y, w * k * (0.62 + 0.07 * i), y), fill=(96, 97, 100), width=max(1, k // 4))
    d.ellipse((1.2 * k, (h - 2.8) * k, 2.6 * k, (h - 1.4) * k), fill=(26, 27, 29))
    return im


# --- cards ----------------------------------------------------------------------------------------------------
HOLD = {"video": (24, 78, 52), "scsi": (22, 70, 44), "net": (24, 82, 54), "sound": (20, 66, 46)}


def card(n, back=False):
    c = lay.CARDS[n]
    w, h = c["size"]
    a0, a1, pitch, gaps = c["edge"]
    bg = HOLD[n]
    s = Sheet((0, 0, w, h), 1.6 if back else 4.0, bg)
    rng = random.Random(n + str(back))
    s.tracks((3, 11, w - 3, h - 3), 340, pl2.mix(bg, (170, 220, 190), 0.3), rng)
    s.vias((3, 11, w - 3, h - 3), 380, rng, (140, 176, 140))
    q = a0 + pitch / 2 + 0.6
    while q < a1:
        if not any(p < q < r for p, r in gaps):
            s.rect(q, 4.2, pitch * 0.62, 7.4, (212, 172, 90))
        q += pitch
    taken = [(a - x / 2 - 2, u - y / 2 - 2, a + x / 2 + 2, u + y / 2 + 2) for a, u, x, y, *_ in c["chips"]]
    if back:
        s.parts(pl2.small(((8, 14, w - 6, h - 6, 0.2),), [], n + "b"), rng, 0.0, bg)
        return s.im.transpose(Image.FLIP_LEFT_RIGHT)
    s.parts(pl2.small(((22, 14, w - 5, h - 5, 0.55),), taken, n), rng, 0.2, bg)
    for a, u, x, y, _t, legged in c["chips"]:
        if legged:
            legs(s, a, u, x, y, legged)
        else:
            m = max(4, round(max(x, y) / 1.27))
            for i in range(m):
                e = (i - (m - 1) / 2) * max(x, y) / m
                s.rect(*((a + e, u, 0.6, y + 2.6) if x > y else (a, u + e, x + 2.6, 0.6)), TIN)
    s.text(w * 0.72, h - 6, c["name"], 3.4, SILK, PB)
    return s.im


def cardchip(t, w, h):
    im = chip("rom" if t == "rom" else "blank", w, h, 5)
    if t not in ("", "rom"):
        sister.fit(im, t, sister.BOLD, (w * 1.0, h * 0.9, w * 4.0, h * 0.9 + min(17, h * 1.2)), (170, 172, 174))
    return im


# --- processor, drives, supply --------------------------------------------------------------------------------


def cpu_edge(k=7):
    """Edge of the cartridge that looks out of the case."""
    im, d = canvas(130, 12, k, (22, 23, 26))
    sister.fit(im, "intel", sister.SANS, (15 * k, 3.4 * k, 26 * k, 8.0 * k), (206, 208, 210))
    sister.fit(im, "pentium II", sister.SANS, (34 * k, 2.8 * k, 56 * k, 7.6 * k), (206, 208, 210))
    d.rectangle((103 * k, 3.4 * k, 109 * k, 9 * k), fill=(48, 50, 54))
    return im


def vent(w, h, k=3, r=2.6, pitch=7.2):
    im, d = canvas(w, h, k, COLOURS["shell"])
    for j in range(int(h / (pitch * 0.866))):
        for i in range(int(w / pitch)):
            x, y = (i + 0.5 + 0.5 * (j % 2)) * pitch, (j + 0.6) * pitch * 0.866
            if x + r < w and y + r < h:
                d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=COLOURS["hole"])
    return im


def label(w, h, title, seed, k=3.5, bg=(224, 224, 218)):
    """Label with a readable title; the rest is grey strokes."""
    im, d = canvas(w, h, k, bg)
    ink = (52, 54, 58)
    if title:
        sister.fit(im, title, sister.BOLD, (3 * k, 3 * k, min(w - 4, 3 + 3.2 * len(title)) * k, 8 * k), ink)
    rng, y = random.Random(seed), 11.0 if title else 3.0
    while y < h - 3:
        x = 3.0
        while x < w - 5:
            e = min(w - 3, x + rng.uniform(2, 9))
            d.rectangle((x * k, y * k, e * k, (y + 1.1) * k), fill=(128, 130, 134))
            x = e + 1.2
            if rng.random() < 0.12:
                break
        y += 2.9
    return im


def ribbon(n, edge, base, k=6):
    """Flat cable across its width: n wires, the first one marked."""
    im = Image.new("RGB", (16, n * k), base)
    d = ImageDraw.Draw(im)
    for i in range(n):
        c = edge if i == 0 else base
        d.rectangle((0, i * k, 16, i * k + k - 1), fill=c)
        d.line((0, i * k, 16, i * k), fill=pl2.mix(base, (0, 0, 0), 0.32), width=1)
        d.line((0, i * k + 2, 16, i * k + 2), fill=pl2.mix(c, (255, 255, 255), 0.22), width=1)
    return im


def pcb_face(w, h, seed):
    """Underside of a hard disk with its small board."""
    s = Sheet((0, 0, w, h), 2.0, (24, 70, 50))
    rng = random.Random(seed)
    s.tracks((2, 2, w - 2, h - 2), 160, (70, 140, 100), rng)
    s.parts(pl2.small(((5, 5, w - 5, h - 5, 0.5),), [(40, 30, 70, 60)], seed), rng, 0.0, (24, 70, 50))
    s.rect(55, 45, 24, 24, (34, 35, 38))
    return s.im


def artwork(a):
    pics = {
        "board": board(), "board_b": board(True), "cpu": cpu_edge(), "vent": vent(120, 72), "vent_s": vent(92, 44), "pci": pl2.pcislot(85.0), "agp": pl2.slot(73, 8, "brown", "browng", 0.4), "isa": pl2.slot(138, 9.4, "slot", "browng", 0.63),
        "slot1": pl2.slot(135, 10, "slot", "browng", 0.42), "dimmslot": pl2.slot(140, 6.6, "slot", "browng", 0.42), "dimm": pl2.dimm(), "dimm_b": pl2.dimm(False),
        "l_supply": label(66, 78, "POWER SUPPLY", "s"), "l_disk": label(78, 60, "", "d"), "l_cd": label(96, 60, "CD-ROM DRIVE", "c"), "l_fd": label(50, 26, "", "f"), "disk_pcb": pcb_face(146, 101, "hd"),
        "ribbon": ribbon(50, (196, 60, 50), COLOURS["ribbon"]), "ribbon_blue": ribbon(34, (24, 52, 130), COLOURS["ribbonb"]), "soic": chip("blank", 10, 4), "l_base": label(38, 20, "", "b"),
    }  # fmt: skip
    for _a, _h, w, h, _t, name, _n in lay.CHIPS:
        pics.setdefault(f"{name}{round(w)}{round(h)}", chip(name, w, h))
    for n, c in lay.CARDS.items():
        pics[n], pics[n + "_b"] = card(n), card(n, True)
        for _a, _u, w, h, t, _l in c["chips"]:
            pics.setdefault(f"k{t}{round(w)}{round(h)}", cardchip(t, w, h))
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in COLOURS.items()}
    w = 2048
    at, used = pack(pics, w, 6000)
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
    im.save(f"{a}/tdz_inside.png")
    print("[hq] tdz_inside", w, h)
    return {"rects": rects, "patch": patch}
