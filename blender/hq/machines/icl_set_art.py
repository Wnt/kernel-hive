"""Printed matter of the ICL keyboard, drawn after one photo of its top (icl_set.sources.md). Items of a legend are those of art.keytop."""

import art
import keyboard as kb

from machines.icl_art import WHITE, atlas, cross, logo
from machines.xpst_input_art import legend as pc_legend

SPEC = "Nimbus Sans"
SMALL = 2.05
NAVY = (22, 26, 46)
PAINT = {
    "dark": "#121213", "void": "#0a0a0b", "seam": "#8f8a7d", "ball": "#2c2c2e", "pad": "#3a3a3c", "steel2": "#a6a7a6", "rubber": "#1a1a1b",
    "cable": "#bdb8aa", "vcable": "#1b1c20", "ledoff": "#4c5a44", "groove": "#a19c8f",
    "steel": "#b9bbba",
}  # fmt: skip


def words(*lines, y=6.6):
    return [("t", 1.3, y + 2.6 * i, SMALL, s) for i, s in enumerate(lines)]


def enter(d, x, y, s, ink):
    """Bent arrow under the word Enter."""
    w = round(s * 0.07)
    d.line([(x + s, y - s * 0.45), (x + s, y), (x + s * 0.2, y)], fill=ink, width=w)
    d.polygon([(x, y), (x + s * 0.38, y - s * 0.17), (x + s * 0.38, y + s * 0.17)], fill=ink)


OWN = {
    "ENTER": [("t", 1.4, 4.2, SMALL + 0.1, "Enter"), ("fn", 1.6, 9.0, 3.6, enter)],
    "Print": [
        ("t", 1.2, 5.6, SMALL - 0.15, "Print"),
        ("t", 1.2, 8.0, SMALL - 0.15, "Screen"),
        ("t", 1.2, 12.0, SMALL - 0.15, "SysRq"),
    ],
    "Pause": [("t", 1.2, 6.8, SMALL, "Pause"), ("t", 1.2, 12.0, SMALL - 0.15, "Break")],
}


def legend(s):
    """Short codes as in xpst_input_art; words stand on the lower half of the cap, as on the photo."""
    if s in OWN:
        return OWN[s]
    if s[0] == "F" and len(s) > 1 or s in ("Esc", "Ctrl", "Alt", "Alt Gr", "Insert", "Home", "Delete", "End"):
        return words(s, y=8.6 if s[0] == "F" or s == "Esc" else 6.6)
    if "/" in s and len(s) > 2:
        return words(*s.split("/"), y=5.6)
    return pc_legend(s)


def plate():
    """Dark plate, 58 x 18 mm, the mark at its left end."""
    k = 24
    im = art.Image.new("RGBA", (58 * k, 18 * k), (*NAVY, 255))
    im.alpha_composite(logo(round(11.2 * k)), (round(3.4 * k), round(3.6 * k)))
    return im


def lock(word):
    """White words of a lock lamp, two lines."""
    a, b = (art.text(s, SPEC, 60, WHITE, 4) for s in (word, "Lock"))
    im = art.Image.new("RGBA", (max(a.width, b.width), 136), (*WHITE, 0))
    im.alpha_composite(a, (0, 4))
    im.alpha_composite(b, (0, 72))
    return im


def art_set(a):
    from machines import icl_set_keys as keys
    from machines.dp2000_art import emboss, mouse_lines

    pics = {"iclplate": plate(), "mouselabel": art.Image.new("RGBA", (40, 26), (196, 194, 186, 255))}
    prints, patch = atlas(a, "icl_set_prints", pics, PAINT, (1600, 512), True)
    small = {"mouselines": emboss(46, 104, 9.6, mouse_lines, 0.9).rotate(90, expand=True)}
    small |= {f"lock_{w}": lock(w) for w in ("Num", "Caps", "Scroll")}
    small["cross"] = cross()
    decals, _ = atlas(a, "icl_set_decals", small, {}, (1024, 768), False)
    tops = kb.legends(keys.layout(), f"{a}/icl_set_keys.png", (70, 70, 74), SPEC, keys.TOP, 10.0, (2048, 1536))
    return prints | decals | {"swatch": patch, "keys": tops}
