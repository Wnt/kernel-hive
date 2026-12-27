"""Printed matter of the IBM 3830-2. Words and places: figures PANEL 1 and PANEL 10 (volume R01), PWR 50 and LOC 14 (volume R03)."""

import math

from machines import ibm7094_ink as ink
from machines import pcdu_ibm3037_art as sister
from machines.ctl_ibm3830_layout import CE, CE_KNOBS, PANEL, PSH, PSW

FLAT = {
    **sister.FLAT,
    "blue": ("#4283ba", 0.5, 0.0), "offwhite": ("#dcdad0", 0.55, 0.0), "charcoal": ("#232629", 0.5, 0.0), "trim": ("#121314", 0.5, 0.0), "slat": ("#a3a8ab", 0.45, 0.0), "slatfar": ("#3f4245", 0.5, 0.0),
    "pcb": ("#6d6a3c", 0.5, 0.0), "cardedge": ("#a9aaa4", 0.45, 0.2), "module": ("#b9bbbb", 0.3, 0.7), "boardback": ("#3a3b34", 0.6, 0.0), "ribbon": ("#8e8f8b", 0.6, 0.0),
    "key": ("#d8d5c6", 0.35, 0.0), "lampoff": ("#a9a698", 0.35, 0.0), "envelope": ("#1a1a1b", 0.6, 0.0), "label": ("#d9d6c8", 0.6, 0.0), "resistor": ("#7a7466", 0.6, 0.0),
}  # fmt: skip
PALE = "#e6e5de"


def badge():
    p = ink.Pic(108, 26, 5, "#121314")
    ink.ibm_block(p, 9, 13, 8.5, "#b9bbb8")
    p.text(82, 13, "3830", 7.5, "#d9dad6")
    return p.done()


def sequence(k=4):
    """The operator's panel, figure PANEL 1: usage meter, five switches, two keys. The keys and switches are modelled on it."""
    w, h = PANEL[2:]
    p = ink.Pic(w, h, k, "#dcdad0")

    def at(x, y):
        return (x - 1220) / 745 * w, (y - 575) / 218 * h

    dark = "#17181a"
    for x, a in ((1435, "A"), (1512, "B"), (1590, "C"), (1668, "D")):
        p.text(*at(x, 612), "CHANNEL", 2.3, dark)
        p.text(*at(x, 627), a, 2.3, dark)
        p.text(*at(x + 4, 650), "ENABLE", 2.3, dark)
        p.text(*at(x + 6, 727), "DISABLE", 2.3, dark)
    p.text(*at(1748, 650), "MULTITAG", 2.3, dark)
    p.text(*at(1741, 727), "OFF", 2.3, dark)
    (x0, y0), (x1, y1) = at(1283, 671), at(1409, 696)
    p.rect(x0, y0, x1, y1, "#141415")
    for i in range(6):
        q = x0 + (x1 - x0) * (i + 0.5) / 6
        if i == 5:
            p.rect(q - 2.8, y0 + 1, q + 2.8, y1 - 1, "#e4e2d8")
        p.text(q, (y0 + y1) / 2, "0", 4.6, dark if i == 5 else PALE)
    return p.done()


def key(words, ground, fg):
    p = ink.Pic(30, 25, 8, ground)
    for i, w in enumerate(words):
        p.text(15, 9.5 + 6 * i, w, 2.6, fg)
    return p.done()


def ce(k=2.6):
    """CE panel, white on black, after figure PANEL 10. Lamps, switches and knobs are modelled on it."""
    w, h = CE[2:]
    p = ink.Pic(w, h, k, "#141516")

    def at(x, y):
        return (x - 120) / 1368 * w, (y - 295) / 350 * h

    def word(x, y, s, cap=2.2, anchor="m", col=PALE):
        p.text(*at(x, y), s, cap, col, anchor=anchor)

    def line(x0, y0, x1, y1, t=0.45):
        (a, b), (c, d) = at(min(x0, x1), min(y0, y1)), at(max(x0, x1), max(y0, y1))
        p.rect(a - t / 2, b - t / 2, c + t / 2, d + t / 2, PALE)

    def brace(x0, x1, y, s, drop=16):
        half = len(s) * 3.9 + 6
        line(x0, y, (x0 + x1) / 2 - half, y)
        line((x0 + x1) / 2 + half, y, x1, y)
        line(x0, y, x0, y + drop)
        line(x1, y, x1, y + drop)
        word((x0 + x1) / 2, y, s)

    brace(140, 271, 313, "MPL FILE")
    brace(278, 827, 313, "ADDRESS/CHECK/PROGRAM DISPLAY")
    brace(955, 1210, 313, "REGISTER/STORAGE DISPLAY")
    for xs, names in (
        ((292,), "P"), ((348, 371, 393, 415), "0 1 2 3"), ((461, 485, 509, 533), "4 5 6 7"), ((578, 602, 627, 652), "8 9 10 11"), ((696, 720, 744, 768), "12 13 14 15"), ((814,), "P"),
        ((970,), "P"), ((1016, 1040, 1064, 1088), "0 1 2 3"), ((1130, 1154, 1178, 1202), "4 5 6 7"),
    ):  # fmt: skip
        line(xs[0] - 13, 338, xs[-1] + 11, 338)
        for e in (xs[0] - 13, xs[-1] + 11):
            line(e, 338, e, 355)
        for x, s in zip(xs, names.split(), strict=True):
            word(x, 348, s, 2.0)
    for x, y, s in (
        (167, 361, "SEEK IN"), (167, 370, "LOAD HEAD"), (167, 422, "SEEK OUT"), (167, 431, "LOAD HEAD"), (249, 349, "POWER ON"), (249, 391, "IMPL"), (888, 391, "EXECUTE"), (1084, 391, "INNER"),
        (1234, 384, "CLOCK"), (1234, 392, "STOPPED"), (1332, 330, "CHANNEL"), (1332, 339, "INTERFACE(S)"), (1332, 348, "DISABLED"), (1388, 339, "POWER"), (1388, 348, "ON"), (1388, 396, "OFF"),
        (1448, 339, "DC"), (1448, 348, "READY"), (167, 474, "SW"), (249, 474, "ACR"), (167, 530, "SYNC"), (249, 530, "RECYCLE"), (216, 556, "SYNC"), (167, 590, "STOP"), (249, 590, "STOP"),
        (1210, 477, "1"), (1258, 477, "2"), (1210, 531, "START"), (1258, 531, "RESET"), (1210, 598, "STOP/SI"), (1258, 589, "CHECK RESET"), (1258, 598, "LAMP TEST"),
    ):  # fmt: skip
        word(x, y, s, 1.8)
    (a, b), (c, d) = at(1068, 436), at(1101, 446)
    p.rect(a, b, c, d, PALE)
    word(1084, 441, "OUTER", 1.9, col="#141516")
    brace(140, 271, 460, "ADDRESS COMPARE", 12)
    brace(333, 781, 460, "ADDRESS ENTRY")
    brace(566, 781, 482, "DATA ENTRY", 12)
    brace(804, 983, 460, "ENTER DISPLAY")
    brace(996, 1176, 460, "REGISTER SELECT")
    brace(1195, 1274, 460, "CHECK")
    brace(1317, 1464, 460, "OPERATION MODE")
    line(1337, 482, 1364, 482)
    word(1350, 482, "CE", 1.8)

    def rays(cx, marks, r0=47):
        for x, y in marks:
            ang = math.atan2(y - 557, x - cx)
            q, s = at(cx + r0 * math.cos(ang), 557 + r0 * math.sin(ang)), at(x, y)
            p.d.line([v * p.k for v in (*q, *s)], fill=ink.rgb(PALE), width=max(1, round(p.k * 0.35)))

    left = (
        ("CHECK 1", 487),
        ("REG", 495),
        ("IAR", 511),
        ("BAR", 540),
        ("DAR", 574),
        ("ACR", 605),
        ("PROGRAM DATA", 621),
        ("ENTRY DISPLAY", 629),
    )
    for s, y in left:
        word(801, y, s, 1.7, "l")
    for s, y in (("REGISTER", 487), ("SELECT", 495), ("DISPLAY", 509), ("STORAGE", 517), ("ENTER", 538), ("STORAGE", 546), ("CHECK 2", 569), ("DISPLAY A", 577), ("CHECK 2", 601), ("DISPLAY B", 609), ("CHECK 2", 621), ("DISPLAY C", 629)):  # fmt: skip
        word(948, y, s, 1.7, "l")
    rays(893, [(842, 491), (832, 511), (830, 540), (830, 574), (832, 605), (868, 625), (944, 491), (940, 513), (940, 542), (940, 573), (940, 605), (918, 625)])  # fmt: skip
    ys = (496, 513, 530, 547, 565, 582, 599, 616)
    for x, outer, inner_x, inner in (
        (1005, "MC BR GC MD MA TD TA MB", 1022, "ME MF EE TE NE NF GE GF"),
        (1168, "SA SB SC SD GB GA TS NA", 1149, "- ST GD TG ND NC NB TC"),
    ):
        (a, b), (c, d) = at(x - 8, 485), at(x + 8, 636)
        p.rect(a, b, c, d, PALE)
        for y, s, t in zip(ys, outer.split(), inner.split(), strict=True):
            word(x, y, s, 2.0, col="#141516")
            if t != "-":
                word(inner_x, y, t, 1.8)
    rays(1086, [(1030, y) for y in ys] + [(1141, y) for y in ys[1:]])
    for x, y, s in (
        (1390, 496, "NORMAL"), (1455, 505, "FORCED"), (1455, 513, "LOGGING"), (1331, 508, "NORMAL"), (1331, 522, "CHECK"), (1331, 529, "STOP"), (1331, 554, "CHECK"), (1331, 562, "BY PASS"),
        (1331, 582, "AC"), (1331, 590, "SEQ"), (1331, 598, "HOLD"),
    ):  # fmt: skip
        word(x, y, s, 1.7)
    rays(1391, [(1391, 503), (1437, 508), (1352, 511), (1345, 526), (1343, 558), (1348, 588)])
    return p.done()


def knob(s):
    p = ink.Pic(8, 9, 10, "#141516")
    if s:
        p.text(4, 4.6, s, 5.2, PALE)
    return p.done()


def supply(name):
    """Face of a regulator beside its heat sink, figure PWR 50."""
    w = PSW - 46
    p = ink.Pic(w, PSH, 3.4, "#b9b7ac")
    dark = "#17181a"
    p.text(16, 11, name[:2] + " " + name[2], 5, dark)
    for i in range(10):
        p.text(6, 36 + 5.4 * i, f"E{5 + i}", 2.4, dark)
    for i in range(3):
        p.text(47, 9 + 9.5 * i, f"E{1 + i}", 2.6, dark)
    p.text(31, 141, "E15", 2.6, dark)
    p.text(48, 141, "E4", 2.6, dark)
    return p.done()


CABLES = ("Tag In", "Tag Out", "Bus In", "Bus Out")


def socket(code, words):
    """Name strip above a channel connector, figure LOC 14, early machines."""
    p = ink.Pic(34, 12, 5, "#dcdad0")
    p.text(17, 3.6, code, 3.0, "#17181a")
    p.text(17, 8.6, words, 2.8, "#17181a")
    return p.done()


SOCKETS = tuple(
    (code, CABLES[(0, 1)[i % 2] + 2 * (r % 2)])
    for r, row in enumerate(
        ("T3-01 T4-01 T3-04 T4-04", "T3-02 T4-02 T3-05 T4-05", "T1-01 T2-01 T1-04 T2-04", "T1-02 T2-02 T1-05 T2-05")
    )
    for i, code in enumerate(row.split())
)


def perforated(k=2):
    p = ink.Pic(150, 150, k, "#232629")
    for r in range(15):
        for c in range(15):
            x, y = 5 + 10 * c + (5 if r % 2 else 0), 5 + 10 * r
            p.d.ellipse(((x - 3) * p.k, (y - 3) * p.k, (x + 3) * p.k, (y + 3) * p.k), fill=(6, 6, 7))
    return p.done()


def tag(s, w, h=9, ground="#dcdad0"):
    p = ink.Pic(w, h, 5, ground)
    p.text(w / 2, h / 2, s, h * 0.5, "#17181a")
    return p.done()


def disk():
    """Diskette of the 23FD through the windows of its cartridge: figure MPL 5A."""
    p = ink.Pic(204, 204, 2.4, "#1c1c1d")
    k = p.k

    def ring(x, y, r, c):
        p.d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=ink.rgb(c))

    ring(102, 102, 34, "#4a2d20")
    ring(102, 102, 22, "#c9c6b8")
    ring(102, 102, 13, "#101010")
    p.d.rounded_rectangle((95 * k, 142 * k, 109 * k, 188 * k), 7 * k, fill=ink.rgb("#4a2d20"))
    ring(176, 176, 4, "#4a2d20")
    p.rect(0, 0, 204, 26, "#d9d6c8")
    return p.done()


def clear(a):
    """Lightly smoked window of the diskette drive."""
    ink.Image.new("RGBA", (16, 16), (120, 126, 128, 46)).save(f"{a}/ctl_ibm3830_clear.png")


def sheet(a):
    s = ink.Sheet("ctl_ibm3830", 2048, 2048, FLAT)
    s.feed()
    s.add("ce", ce(), 0.45)
    s.feed()
    s.add("sequence", sequence(), 0.5)
    s.add("badge", badge(), 0.35)
    s.add("on", key(("POWER", "ON"), "#d8d5c6", "#17181a"), 0.35)
    s.add("off", key(("POWER", "OFF"), "#8e2f2a", "#efe9df"), 0.4)
    s.feed()
    s.add("disk", disk(), 0.55)
    for n in ("PS3", "PS4", "PS5", "PS6", "PS7"):
        s.add(n, supply(n), 0.45, 0.2)
    s.feed()
    s.add("perforated", perforated(), 0.5)
    for i, (code, words) in enumerate(SOCKETS):
        s.add(f"socket_{i}", socket(code, words), 0.55)
    for i, (_, c, _t) in enumerate(CE_KNOBS):
        s.add(f"knob_{i}", knob(c), 0.4)
    for n in ("A1", "A2", "A3", "B1", "B2", "B3"):
        s.add("board_" + n, tag(n, 18), 0.55)
    for i in range(1, 19):
        s.add(f"CP{i}", tag(f"CP{i}", 20, 8), 0.55)
    return s.save(a)
