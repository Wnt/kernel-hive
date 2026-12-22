"""Printed matter of the CBM 8050 (Pillow only), drawn after the photos in cbm8032.sources.md."""

from c64_art import chicken, done, plate
from machines.cbm8032_art import INK, PAPER, SILVER, csa, fuse_label, mark, rating, text, word


def badge():
    """314 x 47 plate; the kit cuts the trapezoid. x from the middle, v up from its lower edge (z 103.6)."""
    im, d, k = plate(314, 47, (22, 23, 27), 8)

    def at(x, z):
        return (157 + x) * k, (150.6 - z) * k

    x, y = at(-138.6, 133.4)
    chicken(d, x, y, 14.0 * k, SILVER)
    x, y = at(-120.4, 126.6)
    word(d, x, y, 76.5 * k, "commodore", SILVER, 10.2 * k, 0.05, -0.02)
    mark(d, *at(-14.9, 136.9), 55.3 * k, 12.2 * k)
    x, y = at(-12.2, 118.0)
    word(d, x, y, 52.4 * k, "Model 8050", SILVER, 6.0 * k, 0.045)
    x, y = at(77.0, 132.6)
    word(d, x, y, 59.6 * k, "dual drive", SILVER, 8.2 * k, 0.045)
    x, y = at(76.5, 121.2)
    word(d, x, y, 63.5 * k, "floppy disk", SILVER, 8.2 * k, 0.045)
    x, y = at(41.6, 137.6)
    text(d, k, x / k, y / k + 2.2, 2.5, "TM", SILVER, "ls", fat=0.03)
    return done(im)


def number(n):
    im, d, k = plate(22, 7, (29, 31, 37), 16)
    x = 1.2
    for c, w in zip("drive", (3.0, 2.2, 1.5, 2.8, 2.4), strict=True):  # set wide apart
        text(d, k, x, 5.4, 4.7, c, (205, 205, 202), "ls", "Barlow-Medium.ttf", 0.012)
        x += w + 0.25
    text(d, k, 20.6, 5.7, 6.3, n, (205, 205, 202), "rs", "Barlow-Medium.ttf", 0.02)
    return done(im)


def shock():
    im, d, k = plate(74, 12, PAPER, 14)
    text(d, k, 36.4, 5.2, 4.3, "SHOCK HAZARD-DO NOT OPEN", INK, "ms", "BarlowSemi-Medium.ttf", 0.015)
    text(d, k, 36.4, 10.0, 4.3, "RISQUE DE CHOC-NE PAS ENLEVER", INK, "ms", "BarlowSemi-Medium.ttf", 0.015)
    text(d, k, 71.4, 4.2, 1.8, "B1", INK, "ms")
    return done(im)


def off():
    im, d, k = plate(14.4, 8.4, PAPER, 18)
    text(d, k, 6.6, 3.9, 3.5, "OFF", INK, "ms", fat=0.03)
    text(d, k, 6.6, 7.4, 3.5, "RIEN", INK, "ms", fat=0.03)
    text(d, k, 12.4, 7.4, 1.6, "B1", INK, "ms")
    return done(im)


def pictures():
    return {
        "badge8050": badge(), "drive1": number("1"), "drive0": number("0"), "shock": shock(), "off": off(),
        "csa_drive": csa(49.5, 30), "fuse_drive": fuse_label(50, 30, "1.0A", "250V"),
        "plate_drive": rating(60, 36, "DUAL FLOPPY, 8050M", "117V~", "0.5A"),
    }  # fmt: skip
