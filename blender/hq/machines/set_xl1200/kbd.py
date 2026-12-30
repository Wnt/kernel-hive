"""Keyboard of the Symbolics XL1200's console: 88 pale keys, modifiers lettered in red. Every legend, colour, width and place is read from the
square photo chai-keyboard.jpg (its homography set by the pitch of the keys) and from four close-ups; the case comes out as 414.5 x 194.5 mm.
Heights, slope and underside are estimates. Every key is an object of its own: the hall presses them one by one.

Own frame: middle of the case on the table, front -Y."""

import math

import geo
import keyboard as kb

from machines.dim8100.live import tag

try:
    import bpy
except ImportError:
    bpy = None

U = kb.U
W, D, SLOPE = 414.5, 194.5, 6.0
Z0 = 14.5  # height of the top's plane over the front edge
LEFT = -W / 2 + 16.3  # left edge of the block of keys
KEYS_Y = D / 2 - 17.1  # and its rear edge
CORD = (LEFT + 200.0, D / 2, 21.0)
TOP = (6.9, 7.2)  # how much narrower the face of a key is than its pitch
BACK = 2.2  # the face lies towards the rear of the key
TRAVEL = 3.8
BLACK, RED = "k", "r"

# (id, width in units, legend, octal number in the keyboard reference, colour). The legend: a word, or (upper, lower)
_L = [
    [("function", 2, "Function", 0o060), ("escape", 2, "Escape", 0o120), ("refresh", 2, "Refresh", 0o121), ("square", 2, "#square", 0o122), ("circle", 2, "#circle", 0o123), ("triangle", 2, "#triangle", 0o124),
     ("clear_input", 2, "Clear Input", 0o125), ("suspend", 2, "Suspend", 0o126), ("resume", 2, "Resume", 0o127), ("abort", 2, "Abort", 0o027)],
    [("network", 2, "Network", 0o050), ("colon", 1, (":", ""), 0o100), ("1", 1, ("!", "1"), 0o110), ("2", 1, ("@", "2"), 0o101), ("3", 1, ("#", "3"), 0o111), ("4", 1, ("$", "4"), 0o102), ("5", 1, ("%", "5"), 0o112),
     ("6", 1, ("^", "6"), 0o103), ("7", 1, ("&", "7"), 0o113), ("8", 1, ("*", "8"), 0o104), ("9", 1, ("(", "9"), 0o114), ("0", 1, (")", "0"), 0o105), ("minus", 1, ("\u2014", "-"), 0o115), ("equals", 1, ("+", "="), 0o106),
     ("backquote", 1, ("~", "`"), 0o116), ("backslash", 1, ("{", "\\"), 0o107), ("bar", 1, ("}", "|"), 0o117), ("help", 2, "Help", 0o037)],
    [("local", 2, "Local", 0o000, RED), ("tab", 1.5, "Tab", 0o070), ("q", 1, "Q", 0o071), ("w", 1, "W", 0o061), ("e", 1, "E", 0o072), ("r", 1, "R", 0o062), ("t", 1, "T", 0o073), ("y", 1, "Y", 0o063), ("u", 1, "U", 0o074),
     ("i", 1, "I", 0o064), ("o", 1, "O", 0o075), ("p", 1, "P", 0o065), ("paren_open", 1, ("[", "("), 0o076), ("paren_close", 1, ("]", ")"), 0o066), ("backspace", 1, "Back\nSpace", 0o077), ("page", 1.5, "Page", 0o067),
     ("complete", 2, "Complete", 0o047)],
    [("select", 2, "Select", 0o010), ("rubout", 1.75, "Rubout", 0o040), ("a", 1, "A", 0o051), ("s", 1, "S", 0o041), ("d", 1, "D", 0o052), ("f", 1, "F", 0o042), ("g", 1, "G", 0o053), ("h", 1, "H", 0o043), ("j", 1, "J", 0o054),
     ("k", 1, "K", 0o044), ("l", 1, "L", 0o055), ("semicolon", 1, (":", ";"), 0o045), ("quote", 1, ('"', "'"), 0o056), ("return", 2, "Return", 0o046), ("line", 1.25, "Line", 0o057), ("end", 2, "End", 0o017)],
    [("caps_lock", 1, "Caps\nLock", 0o001, RED), ("symbol_l", 1.25, "Symbol", 0o011, RED), ("shift_l", 2, "Shift", 0o030, RED), ("z", 1, "Z", 0o020), ("x", 1, "X", 0o031), ("c", 1, "C", 0o021), ("v", 1, "V", 0o032),
     ("b", 1, "B", 0o022), ("n", 1, "N", 0o033), ("m", 1, "M", 0o023), ("comma", 1, ("<", ","), 0o034), ("period", 1, (">", "."), 0o024), ("slash", 1, ("?", "/"), 0o035), ("shift_r", 2, "Shift", 0o025, RED),
     ("symbol_r", 1.25, "Symbol", 0o036, RED), ("repeat", 1.25, "Repeat", 0o026, RED), ("mode_lock", 1.25, "Mode\nLock", 0o007, RED)],
    [("hyper_l", 1, "Hyper", 0o002, RED), ("super_l", 1, "Super", 0o012, RED), ("meta_l", 1, "Meta", 0o003, RED), ("control_l", 1.75, "Control", 0o013, RED), ("space", 9, "", 0o014), ("control_r", 1.75, "Control", 0o004, RED),
     ("meta_r", 1, "Meta", 0o015, RED), ("super_r", 1, "Super", 0o005, RED), ("hyper_r", 1, "Hyper", 0o016, RED), ("scroll", 1.5, "Scroll", 0o006)],
]  # fmt: skip
WINDOWS = ("caps_lock", "mode_lock")


def table():
    """[(id, legend, octal number, colour, row, x of its left edge in units, width in units)], 88 rows."""
    out = []
    for r, row in enumerate(_L):
        x = 0.0
        for i, w, words, code, *ink in row:
            out.append((i, words, code, ink[0] if ink else BLACK, r, x, w))
            x += w
        assert abs(x - 20) < 1e-9, (r, x)
    assert sorted(q[2] for q in out) == list(range(88))
    assert len({q[0] for q in out}) == 88
    return out


def keys():
    out = []
    for i, words, _code, ink, r, x, w in table():
        k = kb.Key(
            LEFT + x * U, r * U, w * U, U, (words, ink, i in WINDOWS), row=min(r, 4), dish=-0.4 if w == 9 else 1.15
        )
        k.id = i
        out.append(k)
    return out


def top_z(y):
    return Z0 + (y + D / 2) * math.tan(math.radians(SLOPE))


def case(m):
    """One flat slab with a sloping top; its front is a low edge, its rear a little narrower, as the square photo shows."""

    def loop(q, drop=None, level=None):
        out = []
        for x, y in geo.rrect(W - 2 * q, D - 2 * q, max(3.2 - q, 0.6), 4):
            out.append(geo.Vector((x, y, level if level is not None else top_z(y) - drop)))
        return out

    arc = geo.edge_arc(2.0, 3)
    loops = [
        loop(7.0, level=2.4),
        loop(1.0, level=2.4),
        loop(0.3, level=3.2),
        *(loop(q, k) for q, k in reversed(arc)),
        loop(8.0, 0.0),
    ]
    return geo.loft("kbd_case", loops, m["paint"])


SCULPT = {0: (1.4, 6), 1: (0.8, 4), 2: (0.2, 0), 3: (0.2, -3), 4: (0.5, -6)}


def keyboard(m, arts):
    """(case and all that stays put, {"key_<id>": what the hall presses})."""
    every = keys()
    body = case(m)
    cutter = kb.well(every, -8.0, 30.0, 0.9, 1.2)
    kb.tilt_onto(cutter, SLOPE, KEYS_Y, top_z(KEYS_Y))
    geo.cut(body, [cutter], m["void"])
    out = [body]
    made = arts["setkeys"]
    kb.assign(every, made)
    c, s = math.cos(math.radians(SLOPE)), math.sin(math.radians(SLOPE))
    press = (0.0, TRAVEL * s, -TRAVEL * c)
    about = {}
    for k in every:
        ob = kb.caps("caps", [k], {"a": m["key"]}, made["white"], TOP, 9.6, BACK, SCULPT, 1.9, True, 3)
        kb.tilt_onto(ob, SLOPE, KEYS_Y, top_z(KEYS_Y) - 2.0)
        out += tag("key_" + k.id, ob)
        about["key_" + k.id] = {"under": "keys", "press": press}
    for x in (-170, 170):
        for y in (-80, 80):
            out.append(geo.cylinder("kbd_foot", 6.0, 0.0, 2.6, "z", m["rubber"], (x, y), 14))
    rect, asp = arts["setword"]
    wide = 47.0 * arts["setword_all"]
    y = KEYS_Y - 129.2
    out.append(
        geo.decal(
            "d_word",
            wide,
            wide / asp,
            (LEFT + 357.5, y - 0.12 * s, top_z(y) + 0.12),
            (1, 0, 0),
            (0, c, s),
            m["decal"],
            rect,
        )
    )
    x, y, z = CORD
    out.append(geo.cylinder("kbd_exit", 4.4, y - 4, y + 7, "y", m["lead"], (x, z), 14, 0.8))
    return out, about


def far(mat):
    prof = [(-D / 2, 2.4), (D / 2, 2.4), (D / 2, top_z(D / 2)), (-D / 2, top_z(-D / 2))]
    y0, y1 = KEYS_Y - 6 * U, KEYS_Y
    k = geo.prism(
        "f",
        [(y0, top_z(y0) - 3), (y1, top_z(y1) - 3), (y1, top_z(y1) + 7.4), (y0, top_z(y0) + 7.4)],
        "x",
        LEFT,
        LEFT + 20 * U,
        mat,
    )
    return [geo.prism("f", prof, "x", -W / 2, W / 2, mat), k]
