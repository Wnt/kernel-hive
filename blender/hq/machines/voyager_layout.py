"""Sun SPARCstation Voyager: sizes and the key list, shared by the art and the Blender stage.

Millimetres. The unit's own frame: x to the viewer's right, y backwards, z up; the middle of its footprint is the origin.
MEASURED: 362 x 138 x 344 mm with the colour panel, 213 mm high without it (Service Manual 801-3872-12, tables A-1 and A-3).
SCALED: all the rest, through cameras solved from the photo of the whole set; `voyager.sources.md` has the photo of each item.
"""

import keyboard as kb

# --- the unit
F, B = -69.0, 69.0  # front and rear of the base
XB = 176.0  # half the base; the caps and the power supply door stand 5 mm outside it
XC = 181.0
HB = 45.5  # top of the base
YF, YR = -6.5, 47.4  # the caps: front and rear
HC = 205.0  # top of the caps
HT = 213.0  # top of the rear cover
XR, RY0, RY1 = 164.0, 8.0, 59.0  # rear cover: half width, front of its top, rear face
GAP0, GAP1, GAPY, SHELF = -106.0, 123.0, 2.5, 167.0  # the recess between the wings, and its shelf
SEAM = -124.0  # where the left cap's front ends

# --- the display, in its own frame: front face y = 0, bottom z = 0
DW, DH, DD, BULGE = 334.0, 270.0, 31.0, 8.0
RASTER, RZ = (245.6, 184.2), 138.0  # 307 mm diagonal, 4:3; height of its middle
TILT, DAT = -16.6, (-8.0, -83.0, 85.5)

# --- ports on the back panel: x of the middle, z of the row
PZ = 19.0
PORT = {
    "switch": 158.3,
    "scsi": 120.2,
    "net": 80.7,
    "par": 53.0,
    "video": 7.6,
    "nt": -29.4,
    "te": -48.5,
    "serial": -87.5,
    "kbd": -122.0,
    "dc": -144.9,
}
ICON = {
    "i_power": 158.9,
    "i_scsi": 121.7,
    "i_net": 81.2,
    "i_par": 53.2,
    "i_video": 7.2,
    "i_isdn": -39.6,
    "i_a": -88.8,
    "i_kbd": -125.5,
    "i_dc": -148.0,
}

# --- Compact 1 keyboard
KW, KD = 392.0, 144.5  # over the bowed ends; along the slope
N = 15.875  # pitch of the function row and of both side blocks
LEFT, NAV, FROW = -36.5, 285.75 + 3.6, -23.0
KX, KY = -150.5, KD / 2 - 42.0  # where the main block's top left corner lies in the board's own frame
S = 2.2


def keys():
    """Origin: top left of the main block. y grows toward the typist."""
    t, u, out = "t", kb.U, []

    def al(c):
        return [(t, 1.7, 5.0, 3.1, c)]

    def two(a, b):
        return [(t, 1.9, 4.6, 2.9, a), (t, 1.9, 10.6, 2.9, b)]

    def word(s, y=6.0, x=1.0):
        return [(t, x, y, S, s)]

    def arr(w):
        return [("a", 2.8, 4.5, 4.2, w)]

    def lamp(s, y=8.0):
        return [("dot", 1.4, 1.6, 1.7, 0), (t, 1.0, y, S, s)]

    def add(x, y, spec, row, tone="a", pitch=u):
        for ent in spec:
            if ent[1] is not None:
                out.append(kb.Key(x, y, ent[0] * pitch, u, ent[1], ent[2] if len(ent) > 2 else tone, row))
            x += ent[0] * pitch

    nums = "!1 @2 #3 $4 %5 ^6 &7 *8 (9 )0 _- += |\\ ~`".split()
    add(0, 0, [(1, word("Esc"), "m")] + [(1, two(*c)) for c in nums], 1)
    tab = [(t, 1.2, 6, S, "Tab"), ("a", 8.5, 2.8, 4, "l"), ("a", 9.5, 8.2, 4, "r")]
    bksp = [("a", 1.2, 3.6, 3.8, "l"), (t, 6.2, 6.2, S, "Back\nSpace")]
    add(
        0,
        u,
        [
            (1.5, tab, "m"),
            *[(1, al(c)) for c in "QWERTYUIOP"],
            (1, two("{", "[")),
            (1, two("}", "]")),
            (1.5, bksp, "m"),
        ],
        2,
    )
    ret = [("a", 1.6, 3.0, 3.8, "l"), (t, 6.8, 6.2, S, "Return")]
    bump = [("dot", 5.0, 12.4, 0.8, 0), ("dot", 5.8, 12.4, 0.8, 0)]
    home = [(1, al(c) + (bump if c in "FJ" else [])) for c in "ASDFGHJKL"]
    add(0, 2 * u, [(1.75, word("Control"), "m"), *home, (1, two(":", ";")), (1, two('"', "'")), (2.25, ret, "m")], 3)
    shift = [("a", 1.2, 2.6, 4, "u"), (t, 6.0, 6.2, S, "Shift")]
    low = [(1, al(c)) for c in "ZXCVBNM"] + [(1, two("<", ",")), (1, two(">", ".")), (1, two("?", "/"))]
    add(0, 3 * u, [(2.25, shift, "m"), *low, (1.75, shift, "m"), (1, word("Alt\nGraph", 5.6), "m")], 3)
    dia = [("dia", 2.2, 3.6, 3, 0)]
    add(0, 4 * u, [(1.75, lamp("Caps Lock"), "m"), (1, word("Alt"), "m"), (1.5, dia, "m")], 4)
    out.append(kb.Key(4.25 * u, 4 * u, 7.25 * u, u, [], "a", 4, -0.7))
    add(11.5 * u, 4 * u, [(1.5, dia, "m"), (1, lamp("Com-\npose"), "m"), (1, lamp("Num\nLock"), "m")], 4)
    for i, pair in enumerate(("Stop Again", "Props Undo", "Front Copy", "Open Paste", "Find Cut")):
        add(LEFT, i * u, [(1, word(w, x=0.8)) for w in pair.split()], min(i + 1, 4), "m", N)
    n = 5.5  # this block sits a little nearer to the typist than the rows beside it
    add(NAV, n, [(1, word(w, 5.6, 0.7)) for w in ("Insert", "Home", "Page\nUp")], 1, "m", N)
    add(NAV, u + n, [(1, word(w, 5.6, 0.7)) for w in ("Del", "End", "Page\nDown")], 2, "m", N)
    add(NAV + N, 3 * u, [(1, arr("u"))], 3, "m", N)
    add(NAV, 4 * u, [(1, arr(w)) for w in "ldr"], 4, "m", N)
    add(LEFT, FROW, [(2, word("Help"))], 0, "m", N)
    add(0, FROW, [(1, [])], 0, "m", N)
    for g, x in enumerate((19.9, 87.4, 154.5)):
        add(x, FROW, [(1, word(f"F{4 * g + i + 1}", 5.0)) for i in range(4)], 0, "m", N)
    add(221.9, FROW, [(1, [("media", 1.0, 1.6, 8, i)], "a" if i == 3 else "m") for i in range(4)], 0, "m", N)
    add(
        NAV,
        FROW,
        [
            (1, word("Print\nScreen", 5.6, 0.7)),
            (1, [("dot", 1.4, 1.0, 1.7, 0), (t, 0.7, 7.0, S, "Scroll\nLock")]),
            (1, word("Pause", 6.0, 0.7)),
        ],
        0,
        "m",
        N,
    )
    return out


def fronts():
    """Small print on the caps' front faces: (text, key x, y, width, row). The square block 7 8 9 .. is the calculator pad laid over the letters."""
    u, out = kb.U, []
    for y, x0, row, s in ((0, 7, 1, "789*"), (1, 7.5, 2, "456-"), (2, 7.75, 3, "123+"), (3, 8.25, 3, "0,./")):
        out += [(c, (x0 + i) * u, y * u, u, row) for i, c in enumerate(s)]
    return [*out, ("SysRq", NAV, FROW, N, 0), ("Break", NAV + 2 * N, FROW, N, 0)]
