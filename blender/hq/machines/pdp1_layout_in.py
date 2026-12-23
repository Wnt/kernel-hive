"""PDP-1, opened: places inside the main frame, millimetres, in the frame of pdp1_layout.py (floor z = 0, console end y = 0).
The front of the bays, with the wiring, is +X; the modules sit with their aluminium edges to the rear, -X, behind the plenum doors.
Read from the maintenance manual F17: figures 2-3, 2-4, 2-6, 5-6 (places), 11-2 and 11-3 (which module in which slot)."""

BAY = 504.0  # pitch of the bays
BAYS = ("11", "1", "2", "3")  # from the console end


def bay_y(i):
    return 40.0 + BAY * i


ROWS = "YZABCDEFHJKL"  # the letters I and G are not used
ROW = 133.35  # 5-1/4 in
TOP = 1728.0  # top of row Y
BOX = 113.5  # height of a mounting panel; bundles run in the gap under it
RAIL = 12.0
FRONT = 284.0  # face of flanges and rails
LUGS = 291.0
CONTACT = 270.0  # where a module ends
DEPTH = 169.0  # of a module, contacts to handle edge
EDGE = CONTACT - DEPTH
MOD_H, MOD_T = 114.0, 12.4  # frame of a module, measured with its 0.156 in pins as the scale
SLOT1, PITCH = 79.0, 15.24
FLANGE_L, FLANGE_R = (11.0, 44.0), (463.0, 493.0)
TOGGLE = (46.0, 66.0)


def row_z(r):
    """Top of row r (a letter or a number from the top)."""
    return TOP - ROW * (r if isinstance(r, int) else ROWS.index(r))


def slot_y(i, n):
    return bay_y(i) + SLOT1 + PITCH * (n - 1)


def _row(text):
    """ "1105*3 . 1607": types slot by slot, a dot is an empty slot."""
    out = []
    for w in text.split():
        t, _, n = w.partition("*")
        out += [None if t == "." else t] * int(n or 1)
    return out + [None] * (25 - len(out))


# figure 11-2, the standard computer, and 11-3, the options that figure 2-3 shows wired (rows Y and Z, R1)
MAP = {
    "11": {
        "H": "4410 4301 4301 4603 4105 4201 4201 4106 4209 4603 4214 4128 4214 4128 4214 4128 4214 4128 4214 4128 4106 4105 1669*3",
        "J": "1703 1703 4105 4111 4603 4410 4105 4209 4301 4603 4410 4214 4214 4128 4128 4113R 4113R 4680*6 4110 1669",
        "K": "4301 4410 4410 4301 4301 4301 4105 4209 4105 4603 4105 4110*4 4126 4128 4128 4214 4214 4113R 4681*3 1669",
    },
    "1": {
        "Y": ". 4129 1607 4129 1607 4129 4129 1607 4129 1607 4129 4129 1607 4129 1607 4129 .*3 4129 4603 4129 4129 4603 4129",
        "Z": "1104 1103 4603 4603 4105 4603 4603 4105 4603 4105 1105 1103 1103R 1209 1105 1209 1105 . 4129 4603 4129 4603 4129 4129 4603",
        "A": "1105 .*4 1105 1111 1103 1607 1607 1104 1209 1150 1209 1105 1209 1150 1209 1150 1209 1150 1209 1104 1104 1104",
        "B": "4401 4603 . 1105 1607 1103*5 1201*12 1103*3",
        "C": ". 1105 1104 1104 1103 1105 1105 1103 1105 1103 1104 1111 1105 1105 1110 1103 1105*4 1111 1105 1103 1104",
        "D": "1307 1105 1105 . 4106R 1104 1103 1103 1607 1105*3 1104 1105*3 1104 1105 1103 1110 1103 1150*4",
        "E": ". 1104 1104 1105*5 1111 . . 1104 1104 1607 1104 . 1103 1209 1103 1209 1103 1209",
        "F": "1105 1103 1607 1104 1104 1209 1103 1209 1209 1150 1103R*6 1111 1104 1105*3 1104 1105 1110 1607",
        "H": "1105 4105 4301 . 1104 1104 1105 1311 1607 1310 1310 . 1607 1311 1310 1310 1607 1310 1310 1607 1310 1310 1607 4603 1105",
        "J": "1410 4410*5 1104 1110 1607 1304 1105 1310 1607 1311 4105 1105 1105 1204 1105 1103 1209 1103 4603 1103 4603",
        "K": "1105*3 1110 1105 1684 1209 1110 1105 1111 1209 1105 1209 1105*7 1201 1201 1103R 1104 1105",
        "L": "1111 1105 4603 4209 4110 4209 1104 4110 4301",
    },
    "2": {
        "Y": ". 1103 1607 1110 1110 1110 1607 1103 . 1103 1607 1110*3 1607 1103 . 1103 1607 1110*3 1607 1103",
        "Z": ". 1684*8 . 1684*5",
        "A": ". 1104 1607 1607 1103 1105*20",
        "B": ". 1105 1607 . 1684 1201*18 1103",
        "C": "1105 1209 1105 1607 1607 1103*18",
        "D": "1105 1111 1105 1103 1607 1204 1684 1204 1684 1204 1684 1204 1684 1204 1684 1204 1684 1204 1684 1204 1684 1204 1684 . 1111",
        "E": "1104 .*2 1103 1607 1103 . 1103 . 1103 . 1103 . 1103 . 1103 . 1103 . 1103 . 1103 . 1111 1111",
        "F": "1105 1103 1607 1103 1104*18 1103",
        "H": "4113 1105 1105 1103 1607 1204 1685 1204 1103 1204 1685 1204 1685 1204 1103 1204 1685 1204 1685 1204 1103 1204 1104",
        "J": "4603 4129 4129 4603 4129 4129 4603 4129*4 4603 4129 4129 4603 4129*4 4603 4129 4129 4603 4129 4129",
    },
    "3": {
        "Y": ".*3 1110 1607 1103 1209 1103 1607 1607 1209 1103 1209 1209 1103 1151 . 1607*8",
        "A": "1972 1976 1972 1972 1976 1972 1972 1976 1972 1972 1976 1972 1973 1972 1976 1972 1972 1976 1972 1972 1976 1972 1972 1976 1972",
        "B": "1972 1976 1972 1972 1976 1972 1972 1976 1972 1972 1976 1972 1973 1972 1976 1972 1972 1976 1972 1972 1976 1972 1972 1976 1972",
        "C": "1104 1310 1607 1103R 1982 1978 1982 1982 1978 1982 1982 1978",
        "D": "1213 1103R*6 1540*18",
        "H": "4113R*6 4603*6",
        "J": ".*2 1104 4603*6 . 1685 1685 4110 . 4214 4106 4106 1103 1103R 4129 4603*3 4112 4110",
        "K": "blank*18 .*2 blank",  # seen in figure 2-6, not in the map: no number is drawn
    },
}  # fmt: skip
MAP = {b: {r: _row(t) for r, t in rows.items()} for b, rows in MAP.items()}
R1 = {  # sequence break system on the plenum door of bay 1: 21 slots a panel, slot 1 at the hinge
    "A": _row("4128 4214 4126 4214 4128 4128 4214 1103R 1103R 4113 4214 4128 1111 4128 4214 4113 1103R 1103R 4214 4128")[:21],
    "B": _row("4128 4214 4126 4214 4128 4128 4214 1103R 1103R 4113 4214 4128 1111 4128 4214 4113 1103R 1103R 4214 4128")[:21],
    "C": _row(".*10 4128 4214 4126 4214 4128 4128 4214 4126 4214 4128")[:21],
    "D": _row(". 4301 4603*3 4106 4106 4603*4 1105 1104 1104 1111*6")[:21],
}  # fmt: skip
# in bay 11 the logic takes the rows under the reader and is numbered of its own
NAMES = {("11", "H"): "11A", ("11", "J"): "11B", ("11", "K"): "11C"}

HEROES = {"pulled": ("2", "C", 18, "1103"), "half": ("11", "H", 8, "4106")}  # modules that come out


def types():
    s = {t for rows in MAP.values() for r in rows.values() for t in r if t}
    return sorted(s | {t for r in R1.values() for t in r if t})


# --- plenum doors, figure 2-4: panels from the top, (kind, height); between them a joint of 4 ------------------------
DOOR_Y = (27.0, 469.0)  # from the start of the bay; the hinge is at the console side
DOOR_Z = (266.0, 1731.0)
DOOR_X = (-290.0, -270.0)
OPEN_Z = 1699.0  # top of the opening
OPEN_Y = (55.0, 441.0)  # 386 wide: figure 5-4 has the opening 2 % narrower than plate 813 is high
PLATE = -276.0  # outer face of the panels
_P = {
    "11": [("812", 136), ("blank", 230), ("blank", 224), ("blank", 227), ("742", 177), ("742", 177), ("blank", 88)],
    "1": [("blank", 88), ("R1A", 112), ("R1B", 112), ("R1C", 112), ("R1D", 112), ("blank", 74), ("728", 175), ("728", 177), ("728", 177), ("blank", 88)],
    "2": [("734", 177), ("mc", 90), ("blank", 276), ("blank", 271), ("728", 177), ("728", 177), ("blank", 88)],
    "3": [("813", 370), ("blank", 133), ("735", 320), ("728", 177), ("728", 177), ("blank", 88)],
}  # fmt: skip


def plates(b):
    """[(kind, z top, z bottom)]: heights in pixels of figure 2-4, stretched to fill the opening."""
    span, gap = OPEN_Z - 292.0, 2.6
    ps = _P[b]
    k = (span - gap * (len(ps) - 1)) / sum(h for _, h in ps)
    z, out = OPEN_Z, []
    for kind, h in ps:
        out.append((kind, z, z - h * k))
        z -= h * k + gap
    return out
