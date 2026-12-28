"""The 106 keys of Apollo's Low-Profile Keyboard, Model II: id, key number, legend, place and size. Data only, no geometry.

Numbers, codes and words: tables 12-1 and 12-2 and figure 12-1 of the maker's technical reference. Order of the two words of a cap and the
arrows: figure 2-1 of Getting Started. Shapes: figure 3-3 of the user's guide. Places: square-on figures and a photo whose camera is solved.
Units are key pitches (19.05 mm); x runs to the right from the left edge of ESC, rows run from 0 (function keys) to 5 (space bar)."""

LIGHT, DARK = "l", "d"
X_LEFT, X_FN, X_RIGHT, X_PAD = -4.42, -0.55, 15.95, 17.0


def _row(row, x, tone, spec):
    """spec: (id, key number, legend[, width[, height]]) from x on."""
    out = []
    for i, number, legend, *size in spec:
        w, h = (*size, 1, 1)[:2] if size else (1, 1)
        out.append({"id": i, "number": number, "legend": legend, "x": x, "row": row, "w": w, "h": h, "tone": tone})
        x += w
    return out


def _letters(first, letters, prefix):
    return [(c.lower(), f"{prefix}{first + i}", c) for i, c in enumerate(letters)]


def table():
    """A legend is a word or a letter, (upper, lower), or "#name" for a drawn sign."""
    left = [
        [("ins.mark", "LA0", ("INS", "MARK")), ("line.del", "LA1", ("LINE", "DEL")), ("char.del", "LA2", ("CHAR", "DEL"))],
        [("cut.copy", "LB0", ("CUT", "COPY")), ("undo.paste", "LB1", ("UNDO", "PASTE")), ("move.grow", "LB2", ("MOVE", "GROW"))],
        [("home", "LC0", "#home"), ("shell.cmd", "LC1", ("SHELL", "CMD")), ("end", "LC2", "#end")],
        [("box.left", "LD0", "#box.left"), ("up", "LD1", "#up"), ("box.right", "LD2", "#box.right")],
        [("left", "LE0", "#left"), ("next.window", "LE1", ("NEXT", "WNDW")), ("right", "LE2", "#right")],
        [("roll.up", "LF0", "#box.up"), ("down", "LF1", "#down"), ("roll.down", "LF2", "#box.down")],
    ]  # fmt: skip
    out = [k for r, keys in enumerate(left) for k in _row(r, X_LEFT, DARK, keys)]
    out += _row(0, X_FN, DARK, [(f"f{i}", f"A{i}", f"F{i}", 1.5) for i in range(5)])
    out += _row(0, X_FN + 8.5, DARK, [(f"f{i}", f"A{i}", f"F{i}", 1.5) for i in range(5, 10)])
    right = [("again", "RA0", "AGAIN"), ("read", "RA1", "READ"), ("save.edit", "RA2", ("SAVE", "EDIT"))]
    right += [("abort.exit", "RA3", ("ABORT", "EXIT")), ("help.hold", "RA4", ("HELP", "HOLD"))]
    out += _row(0, X_RIGHT, DARK, right)
    digits = [(d, f"B{i + 2}", (s, d)) for i, (d, s) in enumerate(zip("1234567890", "!@#$%^&*()", strict=True))]
    signs = [("minus", "B12", ("_", "-")), ("equals", "B13", ("+", "=")), ("backquote", "B14", ("~", "`"))]
    out += _row(1, 0, LIGHT, [("escape", "B1", "ESC"), *digits, *signs, ("backspace", "B15", ("BACK", "SPACE"), 1.25)])
    out += _row(2, 0, LIGHT, [("tab", "C1", "TAB", 1.5), *_letters(2, "QWERTYUIOP", "C"),
                              ("bracket.open", "C12", ("{", "[")), ("bracket.close", "C13", ("}", "]"))])  # fmt: skip
    out += _row(2, 14.25, LIGHT, [("delete", "C14", "DELETE")])
    out += _row(3, -0.75, LIGHT, [("control.l", "D0", "CTRL"), ("caps.lock", "D1", ("CAPS", "LOCK"), 1.5), *_letters(2, "ASDFGHJKL", "D"),
                                  ("semicolon", "D11", (":", ";")), ("quote", "D12", ('"', "'"))])  # fmt: skip
    out += _row(2, 12.75, LIGHT, [("return", "D13", "RETURN", 1.5, 2)])  # an L: the narrow leg goes up beside }]
    out += _row(3, 14.25, LIGHT, [("backslash", "D14", ("|", "\\"))])
    out += _row(4, -0.75, LIGHT, [("repeat", "E0", "REPEAT"), ("shift.l", "E1", "SHIFT", 2), *_letters(2, "ZXCVBNM", "E"),
                                  ("comma", "E9", ("<", ",")), ("period", "E10", (">", ".")), ("slash", "E11", ("?", "/")),
                                  ("shift.r", "E12", "SHIFT", 2)])  # fmt: skip
    out += _row(4, 14.25, DARK, [("pop", "E13", "POP")])
    out += _row(5, 3.5, LIGHT, [("space", "F1", "", 8)])
    pad = [
        [("kp7", "RC1", "7"), ("kp8", "RC2", "8"), ("kp9", "RC3", "9"), ("kp.plus", "RC4", "+")],
        [("kp4", "RD1", "4"), ("kp5", "RD2", "5"), ("kp6", "RD3", "6"), ("kp.minus", "RD4", "-")],
        [("kp1", "RE1", "1"), ("kp2", "RE2", "2"), ("kp3", "RE3", "3"), ("kp.enter", "RF3", "ENTER", 1, 2)],
        [("kp0", "RF1", "0", 2), ("kp.period", "RF2", ".")],
    ]
    out += [k for r, keys in enumerate(pad) for k in _row(r + 2, X_PAD, DARK, keys)]
    assert len(out) == len({k["id"] for k in out}) == len({k["number"] for k in out}) == 106
    return out


def node(key):
    return "key_" + key["id"].replace(".", "_")


STEPPED = ("shift.l", "shift.r")  # a raised middle between two low shoulders
RETURN_NOTCH = (0.75, 1.0, "tl")  # what is missing of the 1.5 x 2 box
