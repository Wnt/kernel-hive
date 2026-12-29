"""The 104 keys of the Intergraph speaker keyboard (NMB RT915CTW) in its US layout: id, legend, place and size. Data only.

Places and the bottom row: the German keyboard, measured with a solved camera. Shapes of Enter, Backspace and backslash: the US sister model on its
maker's box. Style of the print: the German keyboard, black Helvetica set at the upper left. The words are those of the common US layout.
Units are key pitches; x from the left edge of the left Ctrl key, rows counted up from the space bar (0) to the function keys (5)."""

NAV, PAD, FN = 15.4, 18.9, 5.65  # left edges of the two right-hand blocks, front edge of the function keys

SHIFTED = {"Backquote": "~`", "Minus": "_-", "Equal": "+=", "BracketLeft": "{[", "BracketRight": "}]", "Backslash": "|\\", "Semicolon": ":;",
           "Quote": "\"'", "Comma": "<,", "Period": ">.", "Slash": "?/"}  # fmt: skip
SHIFTED |= {f"Digit{d}": s + d for d, s in zip("1234567890", "!@#$%^&*()", strict=True)}
WORDS = {"Escape": "Esc", "Tab": "Tab", "CapsLock": "Caps\nLock", "ShiftLeft": "Shift", "ShiftRight": "Shift", "ControlLeft": "Ctrl", "ControlRight": "Ctrl",
         "AltLeft": "Alt", "AltRight": "Alt", "Enter": "Enter", "Backspace": "Backspace", "PrintScreen": "Print\nScreen", "ScrollLock": "Scroll\nLock",
         "Pause": "Pause\nBreak", "Insert": "Insert", "Home": "Home", "PageUp": "Page\nUp", "Delete": "Delete", "End": "End", "PageDown": "Page\nDown",
         "NumLock": "Num\nLock", "NumpadEnter": "Enter"}  # fmt: skip
SIGNS = {
    "ArrowUp": "u",
    "ArrowDown": "d",
    "ArrowLeft": "l",
    "ArrowRight": "r",
    "MetaLeft": "win",
    "MetaRight": "win",
    "ContextMenu": "menu",
}
FIGURES = {"Numpad7": "7Home", "Numpad8": "8u", "Numpad9": "9PgUp", "Numpad4": "4l", "Numpad5": "5", "Numpad6": "6r", "Numpad1": "1End", "Numpad2": "2d",
           "Numpad3": "3PgDn", "Numpad0": "0Ins", "NumpadDecimal": ".Del", "NumpadDivide": "/", "NumpadMultiply": "*", "NumpadSubtract": "-", "NumpadAdd": "+"}  # fmt: skip


def _row(y, x, spec):
    """spec: ids, or (id, width) from x on."""
    out = []
    for e in spec:
        i, w = e if isinstance(e, tuple) else (e, 1)
        out.append({"id": i, "x": x, "y": y, "w": w, "h": 1})
        x += w
    return out


def table():
    def let(s):
        return [f"Key{c}" for c in s]

    out = _row(FN, 0, ["Escape"])
    for x, a in ((2, 1), (6.5, 5), (11, 9)):
        out += _row(FN, x, [f"F{a + i}" for i in range(4)])
    out += _row(4, 0, ["Backquote", *(f"Digit{d}" for d in "1234567890"), "Minus", "Equal", ("Backspace", 2)])
    out += _row(3, 0, [("Tab", 1.5), *let("QWERTYUIOP"), "BracketLeft", "BracketRight", ("Backslash", 1.5)])
    out += _row(2, 0, [("CapsLock", 1.75), *let("ASDFGHJKL"), "Semicolon", "Quote", ("Enter", 2.25)])
    out += _row(1, 0, [("ShiftLeft", 2.25), *let("ZXCVBNM"), "Comma", "Period", "Slash", ("ShiftRight", 2.75)])
    out += _row(
        0,
        0,
        [
            ("ControlLeft", 1.5),
            ("MetaLeft", 1.25),
            ("AltLeft", 1.25),
            ("Space", 5.75),
            ("AltRight", 1.25),
            ("MetaRight", 1.25),
            ("ContextMenu", 1.25),
            ("ControlRight", 1.5),
        ],
    )
    out += _row(FN, NAV, ["PrintScreen", "ScrollLock", "Pause"])
    out += _row(4, NAV, ["Insert", "Home", "PageUp"]) + _row(3, NAV, ["Delete", "End", "PageDown"])
    out += _row(1, NAV + 1, ["ArrowUp"]) + _row(0, NAV, ["ArrowLeft", "ArrowDown", "ArrowRight"])
    out += _row(4, PAD, ["NumLock", "NumpadDivide", "NumpadMultiply", "NumpadSubtract"])
    out += (
        _row(3, PAD, ["Numpad7", "Numpad8", "Numpad9"])
        + _row(2, PAD, ["Numpad4", "Numpad5", "Numpad6"])
        + _row(1, PAD, ["Numpad1", "Numpad2", "Numpad3"])
    )
    out += _row(0, PAD, [("Numpad0", 2), "NumpadDecimal"])
    out += [
        {"id": "NumpadAdd", "x": PAD + 3, "y": 2, "w": 1, "h": 2},
        {"id": "NumpadEnter", "x": PAD + 3, "y": 0, "w": 1, "h": 2},
    ]
    assert len(out) == len({k["id"] for k in out}) == 104
    return out
