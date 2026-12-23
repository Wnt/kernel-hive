"""Legends of the UK Dell QuietKey and its lock-lamp panel. Items are those of art.keytop: millimetres
from the top left corner of the cap's face, text on its base line."""

import keyboard as kb

from machines.xpst_art import INK, Sheet

SPEC = "Nimbus Sans"
BIG, MID, SMALL, TINY = 3.35, 2.6, 1.95, 1.72


def shift(d, x, y, s, ink):
    q = ((0.5, 0), (1, 0.52), (0.72, 0.52), (0.72, 0.95), (0.28, 0.95), (0.28, 0.52), (0, 0.52))
    p = [(x + a * s, y + b * s) for a, b in q]
    d.line([*p, p[0], p[1]], fill=ink, width=round(s * 0.09), joint="curve")


def arrow(d, x0, x1, y, s, ink, bar=False):
    f = 1 if x1 > x0 else -1
    d.line((x0, y, x1, y), fill=ink, width=round(s * 0.085))
    d.polygon([(x1, y), (x1 - f * s * 0.42, y - s * 0.19), (x1 - f * s * 0.42, y + s * 0.19)], fill=ink)
    if bar:
        d.line((x1, y - s * 0.26, x1, y + s * 0.26), fill=ink, width=round(s * 0.1))


def tab(d, x, y, s, ink):
    arrow(d, x + s * 0.95, x, y, s, ink, True)
    arrow(d, x, x + s * 0.95, y + s * 0.95, s, ink, True)


def back(d, x, y, s, ink):
    arrow(d, x + s, x, y, s * 0.42, ink)


def enter(d, x, y, s, ink):
    arrow(d, x + s, x, y, s * 0.55, ink)
    d.line((x + s, y, x + s, y - s * 0.72), fill=ink, width=round(s * 0.05))


def winkey(d, x, y, s, ink):
    for i in range(2):
        for j in range(2):
            a, b = x + s * (0.38 + 0.33 * i), y + s * (0.42 * j + 0.05 * (1 - i))
            d.polygon(
                [(a, b + s * 0.03), (a + s * 0.28, b), (a + s * 0.28, b + s * 0.36), (a, b + s * 0.39)],
                outline=ink,
                width=round(s * 0.05),
            )
    for i in range(3):
        for j in range(4):
            a, b = x + s * (0.02 + 0.12 * i), y + s * (0.06 + 0.22 * j)
            d.rectangle((a, b, a + s * 0.06, b + s * 0.08), fill=ink)


def menu(d, x, y, s, ink):
    w = round(s * 0.07)
    d.rectangle((x, y, x + s * 0.78, y + s), outline=ink, width=w)
    d.rectangle((x, y, x + s * 0.78, y + s * 0.24), fill=ink)
    for i in (0.42, 0.6, 0.78):
        d.line((x + s * 0.14, y + s * i, x + s * 0.62, y + s * i), fill=ink, width=w)
    d.polygon(
        [
            (x + s * 0.55, y + s * 0.5),
            (x + s * 1.02, y + s * 0.98),
            (x + s * 0.78, y + s * 0.98),
            (x + s * 0.66, y + s * 1.2),
        ],
        fill=ink,
    )


def under(d, x, y, s, ink):
    d.line((x, y, x + s, y), fill=ink, width=max(1, round(s * 0.03)))


PICT = {"SHIFT": (shift, 2.4, 1.9, 3.2), "TAB": (tab, 1.9, 2.6, 3.2), "BKSP": (back, 1.9, 3.2, 6.6), "ENTER": (enter, 4.0, 13.6, 4.2),
        "WIN": (winkey, 5.0, 1.0, 3.6), "MENU": (menu, 5.2, 1.0, 2.8)}  # fmt: skip


def legend(s):
    """Items for one cap, from a short code: a letter, "up|low", "word/word", or "num:7|Home"."""
    if s in PICT:
        fn, x, y, z = PICT[s]
        return [("fn", x, y, z, fn)]
    if s.startswith("num:"):
        n, t = s[4:].split("|")
        it = [("t", 1.7, 3.7, 3.0, n)]
        if t in ("l", "r", "u", "d"):
            it.append(("a", 2.0, 5.6, 2.9, t))
        elif t:
            it.append(("t", 1.5, 8.3, SMALL, t))
        return it
    if s in ("l", "r", "u", "d"):
        return [("a", 2.2, 3.2, 3.4, s)]
    if s in "/*-+" and s:
        return [("t", 3.4 if s != "+" else 4.4, 5.2 if s != "+" else 12.6, 3.2, s)]
    if s == "Entr":
        return [("t", 2.6, 15.0, SMALL + 0.1, "Enter")]
    if len(s) == 1:
        return [("t", 3.0, 4.6, BIG, s)]
    if s == "$|4€":
        return [("t", 3.2, 3.7, MID, "$"), ("t", 3.2, 8.3, MID, "4"), ("t", 6.4, 8.3, MID, "€")]
    if s == "Print":
        return [
            ("t", 1.2, 2.9, TINY, "Print"),
            ("t", 1.2, 5.1, TINY, "Screen"),
            ("t", 1.2, 8.1, TINY, "SysRq"),
            ("fn", 1.2, 5.9, 6.4, under),
        ]
    if s == "Pause":
        return [("t", 1.4, 3.8, SMALL, "Pause"), ("t", 1.4, 6.9, SMALL, "Break"), ("fn", 1.4, 4.5, 6.4, under)]
    if "|" in s and len(s) == 3:
        up, low = s.split("|")
        return [("t", 3.4, 3.7, MID, up), ("t", 3.4, 8.3, MID, low)]
    if "/" in s:
        a, b = s.split("/")
        return [("t", 1.4, 3.8, SMALL, a), ("t", 1.4, 6.4, SMALL, b)]
    if s[0] == "F" or s == "Esc":
        return [("t", 2.2, 4.2, SMALL + 0.15, s)]
    if s in ("Ctrl", "Alt", "Alt Gr"):
        return [("t", 4.4, 2.6, SMALL + 0.1, s)]
    return [("t", 1.4, 4.2, SMALL + 0.05, s)]


def legends(a):
    from machines import xpst_keys

    return kb.legends(xpst_keys.layout(), f"{a}/xpst_keys.png", (62, 64, 70), SPEC, xpst_keys.TOP, 10.0, (2048, 1536))


def led_panel():
    """Lock-lamp field, 77 x 23 mm."""
    s = Sheet(77, 23, 16, (214, 211, 203))
    for i, t in enumerate(("Num", "Caps", "Scroll")):
        x = 6.6 + 25.4 * i
        s.rect(x + 0.6, 5.0, x + 4.0, 6.2, (188, 206, 96) if i == 0 else (112, 110, 104))
        s.text(x - 1.6, 11.8, 2.9, t, "Nimbus Sans:bold", INK, wide=1.12)
        s.text(x - 1.6, 15.8, 2.9, "Lock", "Nimbus Sans:bold", INK, wide=1.12)
    return s.done()


def type_label():
    """Label under the keyboard, 70 x 55 mm: wording and marks of the RT7D5JTW's, every number left out."""
    paper = (176, 180, 190)
    s = Sheet(70, 55, 14, paper)
    b = "Nimbus Sans:bold"
    s.logo(45.5, 4.0, 19.5, INK, paper)
    s.text(8.4, 14.7, 2.1, "This device complies with Canada ICES-003 Class B.")
    s.arc(11.6, 20.4, 3.0, 40, 330, 1.5)  # C-Tick
    s.poly([(9.8, 19.6), (12.0, 22.4), (15.0, 17.0), (13.6, 16.9), (11.9, 20.0), (10.8, 18.6)])
    s.logo(16, 20.4, 9.6, INK, paper)
    s.text(33.5, 22.6, 6.6, "RU", "Nimbus Sans:bold:oblique", anchor="ms", wide=1.1)
    s.text(27.6, 22.9, 2.0, "®", anchor="ls")
    s.oval(48.4, 20.4, 3.4, t=0.8)
    s.text(48.8, 21.6, 3.6, "SA", b, anchor="ms")
    s.arc(59.6, 20.2, 2.6, 95, 265, 0.7)
    s.arc(65.4, 20.2, 2.6, 95, 265, 0.7)
    s.line([(63.0, 20.2), (65.2, 20.2)], 0.7)
    s.text(55.6, 27.2, 1.7, "5 VDC")
    s.text(55.6, 29.4, 1.7, "75mA MAX.")
    s.oval(14.6, 30.8, 8.0, 4.2, t=0.25)
    s.oval(14.6, 30.8, 5.4, 2.5, t=0.25)
    s.text(14.6, 31.7, 2.6, "EMI(B)", anchor="ms")
    s.rect(28.6, 28.6, 38.8, 34.8, t=0.35, r=0.6)
    s.rect(29.6, 29.6, 37.8, 33.8, t=0.25, r=0.6)
    s.text(33.7, 32.8, 3.4, "VCCI", "Nimbus Sans:oblique", anchor="ms", wide=0.9)
    s.rect(43, 28.6, 52.4, 35.2, INK, r=1.2)
    s.text(47.7, 34.2, 6.0, "GS", b, paper, "ms")
    s.arc(59, 33.6, 3.0, 40, 330, 0.7)
    s.text(57.4, 35.2, 4.6, "P", b, anchor="ms")
    s.text(63.2, 34.6, 3.2, "T", b, anchor="ms")
    s.text(5.6, 45.0, 1.95, "The Windows logo is a registered trademark of Microsoft Corporation.")
    s.text(6.6, 47.9, 2.25, "WARNING:   IMPROPER OR PROLONGED KEYBOARD", track=0.06)
    s.text(20.0, 51.0, 2.25, "USE MAY RESULT IN INJURY", track=0.06)
    return s.done()


# The Microsoft wordmark of 1987 to 2012, traced: outlines in thousandths of its width, y down. The first o is cut open
# where it meets the s. Sixth and eighth are the eyes of the two o's.
MICROSOFT = [
    "174,161 128,161 148,73 103,161 72,161 69,73 48,161 0,161 37,0 101,0 103,91 146,0 211,0",
    "218,24 261,24 266,0 224,0",
    "187,161 231,161 257,40 214,40",
    ("336,86 380,86 379,72 374,60 367,51 356,44 342,40 325,38 303,41 284,50 269,63 258,78 251,95 248,112 "
     "250,127 255,140 262,151 272,159 284,164 299,165 314,164 328,161 342,155 354,146 365,134 373,118 "
     "327,118 323,126 318,132 312,134 307,135 302,134 297,131 293,125 291,115 292,105 295,95 300,84 306,75 "
     "314,69 323,66 332,70 336,79 336,86"),
    ("621,120 542,120 584,104 585,85 582,69 575,55 563,45 548,38 530,36 512,38 497,42 485,48 476,55 469,62 "
     "464,68 472,39 461,40 451,43 444,46 438,50 435,53 432,55 436,41 397,41 369,162 410,162 421,115 "
     "423,109 426,101 431,93 438,85 447,80 458,77 451,96 449,115 453,134 464,150 481,161 506,166 526,163 "
     "543,157 556,149 565,140 571,132 575,127 576,135 580,144 587,153 598,159 615,164 637,166 661,163 "
     "679,157 692,148 700,138 704,128 705,118 700,100 688,90 671,84 655,81 642,77 637,70 641,64 647,61 "
     "654,60 663,62 668,69 668,75 709,75 709,69 709,64 708,57 703,49 694,42 678,37 654,35 630,38 613,45 "
     "602,54 597,63 594,72 594,78 596,87 601,95 608,101 616,106 623,109 629,110 636,112 644,113 651,116 "
     "657,120 659,126 655,134 648,138 641,138 636,138 630,137 624,131 621,120"),
    ("493,113 494,103 497,92 502,82 509,72 517,66 526,63 536,66 541,73 543,81 543,88 543,93 541,103 "
     "537,114 530,124 521,132 509,135 501,133 496,127 494,120"),
    ("709,113 711,127 717,140 726,150 738,158 751,163 766,165 785,163 803,156 819,146 833,132 842,113 "
     "845,90 842,68 833,53 822,44 810,38 798,36 789,36 765,39 745,49 729,62 718,79 712,96"),
    ("753,113 754,103 758,92 763,82 769,72 777,66 787,63 797,66 802,73 804,81 804,88 803,93 801,103 "
     "797,114 791,124 782,132 769,135 761,133 757,127 754,120"),
    ("844,67 865,67 844,162 888,162 908,67 933,67 919,131 919,143 922,151 928,157 936,160 944,161 951,162 "
     "973,162 980,133 968,133 961,129 962,119 973,67 994,67 1000,40 979,40 986,11 946,11 939,40 913,40 "
     "915,30 921,24 930,23 935,0 914,0 899,2 888,7 880,14 876,22 873,30 872,36 871,40 850,40"),
]  # fmt: skip
EYES = (5, 7)


def microsoft(w=20.5, k=40, ink=(38, 38, 42)):
    s = Sheet(w, w / 6.03, k, (*ink, 0))
    for i, t in enumerate(MICROSOFT):
        p = [tuple(float(c) * w / 1000 for c in q.split(",")) for q in t.split()]
        s.poly(p, (*ink, 0 if i in EYES else 255))
    return s.done()
