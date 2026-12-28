"""The print sheet of the IBM 3036 and its plain colours: name: (sRGB, roughness, metalness)."""

from machines import desk_ibm3036_marks as marks
from machines import ibm7094_ink as ink

# blue, off-white and charcoal are the room's agreed paints, from the colour photo of an IBM 3350 string
FLAT = {
    "blue": ("#4283ba", 0.5, 0.0), "char": ("#232629", 0.5, 0.0), "white": ("#dcdad0", 0.55, 0.0), "top": ("#e3e1d8", 0.42, 0.0), "cover": ("#dcdad0", 0.55, 0.0),
    "coverdark": ("#5b5c56", 0.7, 0.0), "black": ("#151617", 0.42, 0.0), "mask": ("#212224", 0.38, 0.0), "panel": ("#17181a", 0.42, 0.0), "void": ("#0a0a0b", 0.9, 0.0), "frame": ("#8d8f8a", 0.5, 0.2),
    "steel": ("#a9aba8", 0.35, 0.7), "bright": ("#cfd0cd", 0.24, 0.85), "chrome": ("#c9cbca", 0.16, 0.95), "plate": ("#7d7768", 0.4, 0.6), "gold": ("#b39a55", 0.4, 0.5),
    "brass": ("#b08d45", 0.35, 0.7), "rubber": ("#1b1b1c", 0.75, 0.0), "phenol": ("#33241b", 0.5, 0.0), "coreblack": ("#1e1f21", 0.5, 0.0), "cable": ("#7b7d7c", 0.6, 0.0),
    "yellow": ("#d6b02c", 0.5, 0.0), "ylwcard": ("#a7a340", 0.5, 0.0), "red": ("#b3262a", 0.42, 0.0), "cell": ("#c4342c", 0.4, 0.0), "redorange": ("#d8401f", 0.36, 0.0),
    "greyside": ("#6a6b69", 0.45, 0.0), "btnside": ("#5a5b5a", 0.45, 0.0), "knob": ("#101112", 0.38, 0.0), "latch": ("#c4c3b8", 0.5, 0.0), "joint": ("#77766e", 0.7, 0.0),
    "lens": ("#b9b9b0", 0.35, 0.0), "lensoff": ("#8a7a56", 0.3, 0.0), "ledoff": ("#4a1c1a", 0.3, 0.0), "meter": ("#8e9496", 0.4, 0.4), "meterback": ("#7f8d87", 0.5, 0.0),
    "keylight": (marks.LIGHT, 0.5, 0.0), "keydark": (marks.DARK, 0.5, 0.0), "pad": ("#d5d3c8", 0.7, 0.0),
}  # fmt: skip
WHITE = "#e4e3da"


def errors(k=5.0):
    """Face of the box behind the panel's door: one half for each console. Its small words cannot be read in the photo: strokes."""
    p = marks.P(112, 202, k, "#161617")
    for i, c in enumerate("AB"):
        y = 101 * i
        if i:
            p.rect(0, y - 0.8, 112, y + 0.6, WHITE)
        p.say(108, y + 6, f"Console {c}", 4.2, WHITE, bold=True, anchor="r")
        p.rect(4, y + 4, 24, y + 6.6, WHITE), p.rect(27, y + 4, 40, y + 6.6, WHITE)
        p.rect(17, y + 12, 108, y + 74, "#5a5a57")
        for x, z in ((5, 11), (5, 14.4), (4, 57), (4, 60.4)):
            p.rect(x, y + z, x + 9, y + z + 2, WHITE)
        p.rect(17, y + 21, 71, y + 22.4, WHITE)
        p.rect(17, y + 66, 55, y + 67.4, WHITE)
        for j in range(4):
            p.rect(21.4 + 16 * j, y + 21, 23 + 16 * j, y + 35, WHITE)
            if j < 3:
                p.rect(21.4 + 16 * j, y + 57, 23 + 16 * j, y + 67, WHITE)
        for j in range(5):
            x = 22 + 16 * j
            p.rect(x - 4, y + 37, x + 4, y + 38.6, WHITE)
            p.rect(x - 4.5, y + 78, x + 3.5, y + 79.6, WHITE)
            if j < 3:
                p.rect(x - 4, y + 52, x + 4, y + 53.6, WHITE)
    return p.done()


def meter(n, k=7.0):
    p = marks.P(51, 13.4, k, "#070708")
    for i in range(7):
        x = 1.6 + 7 * i
        last = i > 4
        p.rect(x, 1, x + 6, 12.4, "#d9d8cf" if last else "#121213")
        p.say(x + 3, 6.7, n[i], 7.2, "#151516" if last else WHITE, anchor="m")
    return p.done()


def artwork(a):
    s = ink.Sheet("desk_ibm3036", 2048, 2048, FLAT)
    s.feed()
    s.add("face", marks.face(3.95), 0.45)
    s.feed()
    s.add("sign", marks.sign(), 0.42)
    s.add("badge", marks.badge(6.0), 0.4)
    s.add("two", marks.strokes(2), 0.5)
    s.add("one", marks.strokes(1), 0.5)
    s.add("logo", _logo(), 0.45)
    s.feed()
    s.add("errors", errors(1.9), 0.45)
    for n, c, words, tone in (
        ("btn_blank", "#a9aaa6", (), WHITE), ("btn_implb", "#9db7c9", ("IMPL", "B"), "#23323c"), ("btn_impla", "#9db7c9", ("IMPL", "A"), "#23323c"),
        ("btn_ipc", "#a5c0cb", ("IPC", "Reset"), "#23323c"), ("btn_on", "#b4b3aa", ("Power", "On"), "#2b2b2a"), ("btn_off", "#b9211f", ("Power", "Off"), "#f0dcd8"),
        ("btn_tp", "#a5a636", ("Active", "Key Reset"), "#35361a"),
    ):  # fmt: skip
        s.add(n, marks.button(30, 20, c, words, 5.0, tone), 0.4)
    for i in (0, 1):
        s.add(f"meter_{i}", meter("0000000", 5.0), 0.4)
    s.add("slots", marks.slots(), 0.6)
    s.feed()
    keys = marks.key_tops(s)
    return {"shut": s.save(a), "keys": keys}


def _logo():
    p = marks.P(17, 7, 9.0, "#151617")
    p.im.paste(marks.eight_bar(15, 6, p.k, "#a9adb0", "#151617"), (round(p.k), round(0.5 * p.k)))
    return p.done()
