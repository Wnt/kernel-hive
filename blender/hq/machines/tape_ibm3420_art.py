"""Printed matter of the IBM 3803 and 3420: type plates, operator panels, lamps and keys, warning labels, reels, boards and charts.

The words are those read from photos of the machines and from the IBM manuals (tape_ibm3420.sources.md). Nothing here is cut from a picture.
"""

import math
import random

from machines import ibm7094_ink as ink
from machines import ibm7094_inprint as pr

try:
    from PIL import ImageFilter
except ImportError:  # Blender's own Python, which only reads the tables
    ImageFilter = None

FLAT = {
    "blue": ("#4283ba", 0.5, 0.0), "charcoal": ("#33373a", 0.55, 0.0), "white": ("#d6d3c6", 0.5, 0.0), "grey": ("#8d8b87", 0.55, 0.0), "black": ("#161718", 0.42, 0.0),
    "void": ("#0a0a0b", 0.9, 0.0), "frame": ("#1b1c1e", 0.38, 0.1), "alu": ("#bcbdba", 0.34, 0.7), "cast": ("#a5a6a2", 0.5, 0.45), "steel": ("#8b8c89", 0.3, 0.75), "zinc": ("#9aa2a5", 0.42, 0.55),
    "gold": ("#b59b55", 0.38, 0.5), "column": ("#595754", 0.36, 0.55), "guide": ("#c9cac7", 0.3, 0.7), "smoke": ("#1e1f22", 0.18, 0.0), "clear": ("#8b8a7e", 0.2, 0.0), "tape": ("#2c211b", 0.3, 0.0),
    "reel": ("#e0ded5", 0.35, 0.0), "tile": ("#26272a", 0.4, 0.0), "keyblue": ("#3f86cc", 0.6, 0.0), "keygreen": ("#146a52", 0.6, 0.0), "keywhite": ("#dddacb", 0.6, 0.0), "foam": ("#4a3f3a", 0.95, 0.0),
    "cream": ("#cfc7a8", 0.5, 0.0), "hose": ("#77797a", 0.4, 0.45), "hoseblue": ("#1f6f8c", 0.4, 0.2), "hosegrey": ("#a9b3c2", 0.5, 0.0), "hosebronze": ("#6d6a5b", 0.4, 0.45), "amber": ("#a8702a", 0.45, 0.0), "rubber": ("#1a1a1b", 0.7, 0.0),
    "yellow": ("#d8b91f", 0.5, 0.0), "orange": ("#c9622a", 0.5, 0.0), "red": ("#a02a22", 0.45, 0.0), "wblue": ("#33549a", 0.5, 0.0), "green": ("#2f6d48", 0.5, 0.0), "pink": ("#d3aa9a", 0.6, 0.0), "cable": ("#7c7f7f", 0.55, 0.0),
    "brass": ("#b18a4e", 0.35, 0.6), "copper": ("#a0603c", 0.4, 0.6), "nylon": ("#dcdcd2", 0.5, 0.0), "can": ("#b3b5b5", 0.35, 0.6), "belt": ("#232323", 0.8, 0.0), "motor": ("#1f2022", 0.4, 0.2),
    "phenolic": ("#b8742c", 0.55, 0.0), "pcb": ("#17402f", 0.45, 0.0), "resistor": ("#38513a", 0.5, 0.0), "resbrown": ("#7a4224", 0.5, 0.0),
}  # fmt: skip
INK, PALE = "#1c1d1f", "#e3e2da"
LAMPS = {  # id: (words, unlit colour, ink)
    "select": (("SELECT",), "#8b887e", INK),
    "ready": (("READY",), "#1a7a5c", PALE),
    "file_protect": (("FILE", "PROTECT"), "#5e2329", PALE),
    "tape_indicate": (("TAPE", "INDICATE"), "#8b887e", INK),
    "power_check": (("POWER", "CHECK"), "#85202a", PALE),
    "load_check": (("LOAD CHECK",), "#85202a", PALE),
}
KEYS = (("LOAD", "REWIND"), ("START",), ("UNLOAD", "REWIND"), ("RESET",))
KEYCOL = ("#3f86cc", "#146a52", "#3f86cc", "#3f86cc")


def lamp(k, words, col, tone):
    p = ink.Pic(26, 21, k, col)
    p.rect(0, 2.2, 26, 2.8, tone if tone == PALE else "#6b695f")
    p.rect(0, 18.2, 26, 18.8, tone if tone == PALE else "#6b695f")
    for i, w in enumerate(words):
        p.text(13, 10.5 + (i - (len(words) - 1) / 2) * 3.6, w, 1.9, tone)
    return p.done()


def key(k, words, col):
    p = ink.Pic(26, 19, k, col)
    for i, w in enumerate(words):
        p.text(13, 9.5 + (i - (len(words) - 1) / 2) * 3.6, w, 1.9, PALE)
    return p.done()


def upper(k, n):
    """Upper half of the 3420's operator panel, 428 x 79 mm: address disc, usage meter."""
    p = ink.Pic(428, 79, k, FLAT["white"][0])
    pr.dot(p, 50, 38, 24.5, "#121314")
    for i, c in enumerate(("4", "8", str(n))):
        p.rect(31 + 13.2 * i, 30, 42.6 + 13.2 * i, 45, "#26282b")
        p.text(36.8 + 13.2 * i, 37.5, c, 8.6, PALE)
    p.rect(335, 30, 386, 58, "#141516")
    p.rect(338, 32.5, 383, 38.5, "#cfccb9")
    p.text(348, 35.5, "3420", 3.0, INK)
    for i, c in enumerate("00318"):
        p.rect(338.5 + 7.4 * i, 42, 344.6 + 7.4 * i, 54.5, "#1f2022" if i < 4 else "#cfccb9")
        p.text(341.5 + 7.4 * i, 48.2, c, 6.0, PALE if i < 4 else INK)
    for i in range(6):
        p.rect(376, 42.5 + 2 * i, 383, 43.2 + 2 * i, PALE)
    return p.done()


def plate(k, number, name):
    """Type plate: IBM on a silver field, the number and the name of the unit on black."""
    p = ink.Pic(106, 21, k, "#17181a")
    p.rect(0, 0, 30, 21, "#8f9088")
    ink.ibm_block(p, 4, 9.4, 7.6, "#1b1c1e")
    p.text(63, 8.2, number, 7.4, PALE)
    p.text(63, 17, name, 2.4, PALE)
    return p.done()


def caution(k):
    p = ink.Pic(34, 29, k, "#e6e4dc")
    for i, s in enumerate(("CAUTION", "USE CAPSTAN", "PROTECTIVE", "COVER WHILE", "CLEANING", "VACUUM COLUMNS")):
        p.text(17, 3.6 + 4.4 * i, s, 2.9 if i == 0 else 2.2, "#b0202c")
    return p.done()


def warning(k):
    p = ink.Pic(98, 62, k, "#d8b91f")
    p.text(49, 11, "WARNING", 8, INK)
    for i, s in enumerate(("DO NOT REMOVE AC POWER", "BOX COVER UNTIL POWER CABLE", "HAS BEEN DISCONNECTED")):
        p.text(49, 27 + 11 * i, s, 4.1, INK)
    return p.done()


def supply(k):
    """Rear of the multivolt supply: zinc plate with fuses, their legends and the yellow label."""
    p = ink.Pic(230, 300, k, FLAT["zinc"][0])
    rnd = random.Random(3)
    for _ in range(500):
        x, y = rnd.uniform(0, 230), rnd.uniform(0, 300)
        p.rect(
            x,
            y,
            x + rnd.uniform(3, 16),
            y + rnd.uniform(2, 9),
            rnd.choice(("#98a0a3", "#9ca4a7", "#969ea2", "#9ea5a8")),
        )
    p.text(40, 22, "MULTIVOLT 60 HZ", 4.2, INK, anchor="l")
    p.rect(128, 78, 176, 98, "#d8b91f")
    for i, s in enumerate(("HAZARDOUS AREA", "TRAINED SERVICE", "PERSONNEL ONLY")):
        p.text(152, 82.5 + 5.6 * i, s, 2.9, INK)
    return p.done()


def acbox(k):
    p = ink.Pic(110, 200, k, "#a3a8a8")
    for x, y, s in ((22, 28, "CP4"), (50, 30, "CP5"), (78, 18, "CP3")):
        p.text(x, y, s, 4, INK)
    return p.done()


def chart(k, w, h, seed, ground="#d9d7cb", rows=22):
    """Service chart: the rows of its table, too small to read."""
    rnd = random.Random(seed)
    p = ink.Pic(w, h, k, ground)
    cols = max(2, round(w / 40))
    p.rect(w * 0.06, h * 0.05, w * 0.5, h * 0.05 + 1.6, "#55554f")
    for c in range(cols):
        x = w * (0.06 + 0.9 * c / cols)
        for r in range(rows):
            if rnd.random() < 0.82:
                y = h * (0.14 + 0.8 * r / rows)
                p.rect(x, y, x + w * 0.8 / cols * rnd.uniform(0.3, 0.95), y + min(1.1, h * 0.3 / rows), "#7a7a73")
    return p.done()


def replacement(k):
    """Buff card on the belt cover: replacement items and their dates."""
    p = ink.Pic(130, 170, k, "#cdb98a")
    p.text(8, 9, "REPLACEMENT ITEM", 3.2, INK, anchor="l")
    p.text(92, 9, "DUE DATE", 3.2, INK)
    items = (
        "CLEANER BLOCK",
        "VACUUM TUBING",
        "PRESSURE TUBING",
        "RIGHT VAC COL SWITCHES",
        "LEFT VAC COL SWITCHES",
        "TRANSPORT SWITCHES",
    )
    for i, s in enumerate(items):
        y = 34 + 18 * i
        p.text(6, y, s, 2.4, INK, anchor="l")
        p.rect(4, y + 9, 126, y + 9.6, "#6d5f40")
    for x in (62, 84, 105):
        p.rect(x, 16, x + 0.6, 134, "#6d5f40")
    return p.done()


def board(k, w, h, seed, ground, trace, solder=False):
    """Amplifier board: parts side, or the soldered side."""
    rnd = random.Random(seed)
    p = ink.Pic(w, h, k, ground)
    for _ in range(150 if solder else 60):
        x, y = rnd.uniform(4, w - 4), rnd.uniform(4, h - 4)
        dx = rnd.choice((0, rnd.uniform(-30, 30)))
        x2, y2 = min(w - 4, max(4, x + dx)), min(h - 4, max(4, y + rnd.uniform(-60, 60)))
        pr.line(p, [(x, y), (x2, y), (x2, y2)], 1.6 if solder else 0.8, trace)
    for _ in range(420 if solder else 160):
        pr.dot(p, rnd.uniform(3, w - 3), rnd.uniform(3, h - 3), 0.9, "#c9cbc6")
    if not solder:
        for _ in range(int(w * h / 900)):
            x, y = rnd.uniform(10, w - 18), rnd.uniform(8, h - 10)
            c = rnd.choice(("#38513a", "#7a4224", "#c9b48a", "#1d1d1f", "#38513a", "#2a2b2d"))
            if rnd.random() < 0.6:
                p.rect(x, y, x + 13, y + 3.6, c)
                p.rect(x + 3, y, x + 4, y + 3.6, "#c9b13a")
            else:
                p.rect(x, y, x + 3.6, y + 12, c)
    return p.done()


def gold(k, w, h, seed):
    """Yellow chromate on steel: gold with clouds of red and green."""
    rnd = random.Random(seed)
    p = ink.Pic(w, h, k, "#b39a56")
    for _ in range(90):
        x, y, r = rnd.uniform(0, w), rnd.uniform(0, h), rnd.uniform(w * 0.05, w * 0.22)
        pr.dot(p, x, y, r, rnd.choice(("#b59d58", "#b29558", "#ae9b58", "#b39358", "#ae9f5c", "#b8a25a")))
    im = p.done()
    return im.filter(ImageFilter.GaussianBlur(k * w * 0.05))


def ribs(col):
    """Ten ribs of a corrugated hose: a light back and a dark groove each, along the height of the print."""
    im = ink.Image.new("RGB", (16, 80))
    base = [int(col[i : i + 2], 16) for i in (1, 3, 5)]
    for y in range(80):
        s = (0.42, 0.72, 1.0, 1.22, 1.3, 1.16, 0.9, 0.6)[y % 8]
        for x in range(16):
            im.putpixel((x, y), tuple(min(255, round(c * s)) for c in base))
    return im


def cards(k, w, h, cols, rows, seed):
    """Card side of a gate with its covers off: rows of MST cards on edge, with their coloured latches."""
    rnd = random.Random(seed)
    p = ink.Pic(w, h, k, "#19191b")
    dx, dy = w / cols, h / rows
    for r in range(rows):
        for c in range(cols):
            if rnd.random() < 0.9:
                x, y = c * dx, r * dy
                p.rect(
                    x + dx * 0.16,
                    y + dy * 0.05,
                    x + dx * 0.84,
                    y + dy * 0.95,
                    rnd.choice(("#b3b1a5", "#a9a79b", "#bdbbb0")),
                )
                p.rect(x + dx * 0.4, y + dy * 0.05, x + dx * 0.6, y + dy * 0.95, "#4a4b48")
                p.rect(x + dx * 0.16, y + dy * 0.05, x + dx * 0.84, y + dy * 0.12, "#3b5f7c")
    return p.done()


def meter(k):
    """Right third of the 3803's operator panel."""
    p = ink.Pic(212, 104, k, FLAT["charcoal"][0])
    p.rect(26, 22, 72, 38, "#0d0d0e")
    p.rect(29, 24, 69, 28, "#cfccb9")
    for i, c in enumerate("02114"):
        p.text(33 + 8 * i, 33, c, 5, PALE)
    for x, s in ((139, "A"), (173, "B")):
        p.rect(x - 4, 12, x + 4, 19, PALE)
        p.text(x, 15.5, s, 4.4, INK)
    p.rect(147, 20, 166, 34, PALE)
    p.text(156.5, 23.6, "Enable", 3.4, INK)
    p.text(156.5, 30.4, "Disable", 3.4, INK)
    return p.done()


def power_on(k):
    p = ink.Pic(25, 17, k, "#d9d7cc")
    p.text(12.5, 5.4, "POWER", 3.4, INK)
    p.text(12.5, 11.8, "ON", 3.4, INK)
    return p.done()


def ce_panel(k):
    """Customer engineer's panel of the 3803 Model 2, 331 x 234 mm, in the units of the square-on photo (2230 x 1560)."""
    s = 331 / 2230
    p = ink.Pic(331, 234, k, "#1b1c1e")
    ye, wh = "#d3d36a", "#dedfda"

    def t(x, y, words, c=wh, a="l", cap=16):
        for i, w in enumerate(words.split("/")):
            p.text((x - 30) * s, (y - 30 + 28 * i) * s, w.replace("|", "/"), cap * s, c, anchor=a)

    def ln(x0, y0, x1, c=wh):
        p.rect((x0 - 30) * s, (y0 - 32) * s, (x1 - 30) * s, (y0 - 28) * s, c)

    def fan(cx, cy, r, rows, c, x0, x1):
        for name, y in rows:
            t(x1 - 6, y - 18, name, c, "r")
            ln(x0, y, x1, c)
            q = math.atan2(y - cy, x0 - cx)
            pr.line(
                p,
                [((x0 - 30) * s, (y - 30) * s), ((cx + r * math.cos(q) - 30) * s, (cy + r * math.sin(q) - 30) * s)],
                4 * s,
                c,
            )

    t(148, 118, "Panel/Enable", ye)
    t(326, 120, "Panel/Enabled", ye)
    t(491, 122, "Intf's/Disabled", ye)
    t(758, 90, "Control Check", ye)
    ln(758, 112, 1362, ye)
    t(1386, 98, "Data Flow Check")
    ln(1362, 118, 2180)
    t(758, 159, "Stop On", ye)
    t(1487, 167, "Stop On")
    t(1124, 142, "Lo IC/Pty", ye)
    t(1210, 142, "Hi IC/Pty", ye)
    for x, w in ((1642, "MTE"), (1723, "Env"), (1815, "Skew"), (1896, "Read/VRC"), (2063, "Wr Tgr"), (2145, "µPgm")):
        t(x, 150 if "/" in w else 175, w, a="m")
    for x, w in (
        (896, "BOC"),
        (991, "B Bus/Pty"),
        (1104, "µ Pgm"),
        (1170, "Low/ROS"),
        (1238, "Hi/Reg"),
        (1337, "D Bus/Pty"),
        (1423, "P Cmpr"),
    ):
        t(x, 312, w, wh if x in (896, 1423) else ye, "m")
    for x, w in (
        (1636, "LRC"),
        (1723, "ECC"),
        (1812, "Skew"),
        (1890, "Read/VRC"),
        (1968, "CRC"),
        (2059, "Wr Tgr"),
        (2140, "µPgm"),
    ):
        t(x, 315, w, a="m")
    t(147, 398, "Reset", ye)
    t(139, 551, "Start or Step", ye)
    t(559, 372, "Cmpr/Equal")
    t(696, 377, "Display Select")
    t(318, 588, "ROS Mode", ye)
    fan(
        250,
        800,
        90,
        (
            ("Rst|Cmpr", 640),
            ("Rst|Err", 696),
            ("Set IC", 744),
            ("Norm", 795),
            ("Stop", 850),
            ("Step", 896),
            ("Cycle", 945),
        ),
        ye,
        330,
        515,
    )
    fan(
        710,
        795,
        90,
        (
            ("CE Reg", 445),
            ("Cmpr Reg", 498),
            ("IC", 694),
            ("Bus In", 744),
            ("Bus Out", 795),
            ("Hi ROS", 847),
            ("Low ROS", 895),
        ),
        wh,
        800,
        958,
    )
    fan(
        770,
        1222,
        85,
        (
            ("Cmpr Reg", 1068),
            ("Cmnd 1", 1118),
            ("Cmnd 2", 1170),
            ("Cmnd 3", 1220),
            ("Cmnd 4", 1270),
            ("Byte Cnt", 1318),
            ("Write Data", 1372),
        ),
        wh,
        850,
        1034,
    )
    t(836, 1017, "Data Entry Select")
    t(1096, 432, "Command")
    ln(1096, 456, 1784)
    t(1096, 486, "Compare Register")
    ln(1096, 508, 2160)
    t(1856, 444, "Device")
    ln(1856, 468, 2160)
    t(993, 541, "P", a="m")
    for i, x in enumerate((1124, 1205, 1290, 1375, 1508, 1592, 1674, 1759, 1883, 1967, 2052, 2130)):
        t(x, 546, str(i), a="m")
    t(1094, 684, "ROS Address")
    ln(1094, 706, 2158)
    for y, a in (
        (735, "Data        ALU 1-Chan      ALU 2-Device"),
        (783, "Data        ALU 1-Chan      ALU 2-Device"),
        (833, "ROS Data Bits 0-7"),
        (883, "ROS Data Bits 8-15"),
    ):
        t(1094, y, a)
        ln(980 if y > 740 else 1094, y + 22, 1780)
        if y > 740:
            t(982, y - 5, "P")
    for y, row in (
        (730, "Serv-I  Sta-I  Adr-I  Op-I  ALU 1"),
        (752, "Device  Address"),
        (775, "Serv-0  Sup-0  Adr-0  Cmnd-0  ALU 1"),
        (798, "Sel  Cmnd  Ctrl  Move  ALU 2"),
        (828, "Req  Sup  CU  ALU 1"),
        (852, "In A  Req  Bsy"),
        (880, "Req  Sup  Hold  ALU 1"),
        (903, "In B  Req  Intf"),
    ):
        words = row.split("  ")
        for x, w in zip(
            (1850, 1938, 2020, 2102, 2180) if len(words) == 5 else (1938, 2020, 2102, 2180), words, strict=False
        ):
            t(x, y, w, cap=14)
    t(138, 1003, "ALU 1")
    t(135, 1155, "ALU 2")
    t(264, 988, "Set/ROS Mode", ye)
    t(260, 1155, "Set/CE|Cmpr")
    t(522, 1006, "Lamp Test")
    t(131, 1226, "Command Controls")
    ln(131, 1244, 455)
    for x, a, b in ((165, "Ripple", "Wr Data"), (285, "Mple", "Single"), (420, "Stop", "Start")):
        t(x, 1287, a, a="m")
        t(x, 1436, b, a="m")
    for x, w in ((1082, "Write Data"), (1844, "Go Down")):
        t(x, 1414, w)
    for y, w in ((1437, "Byte Count"), (1473, "Data Entry Switches"), (1508, "")):
        ln(1082, y, 1768 if y < 1500 else 2150)
        t(1082, y + 14, w)
    ln(1844, 1444, 2150)
    t(1844, 1460, "Multiplier")
    ln(1844, 1475, 2150)
    return p.done()


def dial(k):
    p = ink.Pic(50, 50, k, "#1b1c1e")
    pr.dot(p, 25, 25, 24.6, "#8f928f")
    pr.dot(p, 25, 25, 24.0, "#2b2d2f")
    for i, c in enumerate("0123456789ABCDEF"):
        a = math.tau * (i / 16 - 0.25)
        p.text(25 + 20.5 * math.cos(a), 25 + 20.5 * math.sin(a), c, 3.2, PALE)
    for x in (22.4, 27.6):
        p.rect(x - 0.2, 0.5, x + 0.2, 12, PALE)
    return p.done()


def letters(k):
    p = ink.Pic(331, 12, k, "#141516")
    for i, c in enumerate("VUTSRQPNMLKJHGFEDCBA"):
        p.text(18 + 15.6 * i, 6, c, 6, PALE)
    return p.done()


def nine(k):
    p = ink.Pic(24, 9, k, "#161718")
    p.text(12, 4.5, "9 DD", 5, PALE)
    return p.done()


def reel_label(k):
    """Front of the file reel: clear rim, tape pack, black hub ring with a blank label and the yellow ring of the write enable."""
    p = ink.Pic(268, 268, k, "#1d1e20")
    pr.dot(p, 134, 134, 133.4, "#8b8a7e")
    pr.dot(p, 134, 134, 128, "#33302c")
    for r in range(126, 68, -3):
        pr.dot(p, 134, 134, r, "#2a2320" if r % 2 else "#2e2723")
    pr.dot(p, 134, 134, 66, "#1b1b1d")
    pr.dot(p, 134, 134, 63, "#dedbd0")
    pr.dot(p, 134, 134, 54, "#1b1b1d")
    p.rect(98, 222, 170, 248, "#dedbd0")
    return p.done()


def machine_reel(k):
    p = ink.Pic(268, 268, k, "#1d1e20")
    pr.dot(p, 134, 134, 133.4, "#77766b")
    pr.dot(p, 134, 134, 129, "#26262a")
    pr.dot(p, 134, 134, 104, "#221f1e")
    pr.dot(p, 134, 134, 72, "#19191b")
    return p.done()


def louvre(k):
    return pr.stripes(k, 60, 60, 12, "#33373a", "#0e0f10", "x")


def cap_wall(k):
    """Perforated rim of the capstan, unrolled."""
    p = ink.Pic(120, 26, k, "#1a1a1b")
    for i in range(34):
        for j in range(8):
            pr.dot(p, 3.5 * (i + 0.5 * (j % 2)) + 0.9, 2 + 3.1 * j, 0.95, "#767774")
    return p.done()


def artwork(a):
    s = ink.Sheet("tape_ibm3420", 2048, 2560, FLAT)
    todo = []

    def add(*q):
        todo.append(q)

    add("ce", ce_panel(3.9), 0.45)
    for i, (n, w, t) in enumerate(
        (("wires_a", 620, ("#c98a2c", "#c9a52f", "#c4792a")), ("wires_b", 420, ("#c9b83c", "#c9a52f", "#d6c85a")))
    ):
        add(n, pr.wrapped(1.12, 330, 222, 20, 6, 38 + i, w, t), 0.6)
    add("reel_file", reel_label(1.5), 0.25)
    add("reel_machine", machine_reel(1.3), 0.18)
    add("gate3420", pr.wrapped(1.1, 210, 400, 12, 10, 34, 300, ("#d3b92a", "#c9b83c", "#d6c85a")), 0.6)
    add("cards", cards(1.0, 330, 222, 20, 3, 8), 0.5)
    for n in range(3):
        add(f"upper_{n}", upper(2.3, n), 0.5)
    add("plate3420", plate(5, "3420", "Magnetic Tape Unit"), 0.35)
    add("plate3803", plate(5, "3803", "Tape Control"), 0.35)
    for i, (n, (words, col, tone)) in enumerate(LAMPS.items()):
        add(f"lamp_{n}", lamp(7, words, col, tone), 0.5)
    for i, words in enumerate(KEYS):
        add(f"key_{i}", key(6, words, KEYCOL[i]), 0.6)
    add("amp_o", board(1.0, 165, 520, 5, "#bd7a2e", "#a3631f"), 0.55)
    add("amp_g", board(1.0, 165, 520, 6, "#17402f", "#22573f"), 0.5)
    add("sol_o", board(1.0, 165, 520, 7, "#9c5a20", "#c17a33", True), 0.5)
    add("sol_g", board(1.0, 165, 520, 9, "#153a2d", "#2a5f49", True), 0.45)
    add("gold_a", gold(0.8, 400, 390, 2), 0.36, 0.45)
    add("gold_b", gold(0.9, 330, 222, 4), 0.36, 0.45)
    add("supply", supply(1.3), 0.42, 0.5)
    add("acbox", acbox(1.6), 0.42, 0.5)
    add("warning", warning(2.6), 0.5)
    add("replacement", replacement(1.8), 0.6)
    add("chart_a", chart(1.6, 85, 230, 11), 0.6)
    add("chart_b", chart(1.5, 178, 88, 12), 0.6)
    add("chart_c", chart(1.5, 178, 88, 13), 0.6)
    add("chart_d", chart(1.4, 130, 130, 14), 0.6)
    add("caution", caution(6), 0.45)
    add("nine", nine(7), 0.4)
    add("meter", meter(3), 0.45)
    add("power_on", power_on(6), 0.4)
    add("dial", dial(4), 0.3)
    add("letters", letters(2), 0.5)
    add("louvre", louvre(2), 0.55)
    for n in ("hose", "hoseblue", "hosebronze", "hosegrey"):
        add(f"ribs_{n}", ribs(FLAT[n][0]), FLAT[n][1], FLAT[n][2])
    add("capstan", cap_wall(4), 0.4, 0.3)
    s.feed()
    for q in sorted(todo, key=lambda q: -q[1].height):  # the tall ones first, so that the shelves fill
        s.add(*q)
    print("[art] sheet used", s.y + s.shelf)
    ink.Image.new("RGBA", (16, 16), (168, 182, 176, 34)).save(f"{a}/tape_ibm3420_glass.png")
    return s.save(a)
