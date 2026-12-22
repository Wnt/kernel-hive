"""What sits where inside the DPS 8/70M cabinets, for the version that opens. Pure Python; cabinet frame of dps8_racks_layout.py.
Every place hangs on that file's H, D, HALF and DOOR: zones are laid from the left-hand post, heights between the lower and the upper
crossbar, depths from the front or the rear doors. A wider cabinet only gets a wider cable space.

Boards and slots of the CPU: figure 3-3 of the CPU Installation Manual 58009917 (rev. E, August 1984). Five logic board modules
A0 to A4 of 19 slots (A to U without I and O). The boards the manual leaves to the options (ETDBA, ETDBH, ETDBD, ETDCX, ETDPX, ETCAK)
are read from the slot tags and connector labels of inside-01 and inside-02, which show modules A0 to A3 of the same machine.
"""

from machines import dps8_racks_layout as lay

LETTERS = "ABCDEFGHJKLMNPQRSTU"
LOW, HIGH = lay.DOOR[2] + 55, lay.DOOR[3] - 30  # floor and ceiling of the zones
V = (49 - lay.HALF, 322 - lay.HALF)  # power column
B = (326 - lay.HALF, 416 - lay.HALF)  # air plenum
CAGE = (432 - lay.HALF, 718 - lay.HALF)  # the boards from side to side
W = (737 - lay.HALF, lay.HALF - 49)  # cable space
MODULE, PITCH = (HIGH - LOW - 14) / 5, 15.875  # ESTIMATE: 5/8 inch; five modules of 19 slots then just fill the height
BACK, EDGE, TIP = lay.D - 180, 130.0, 108.0  # rear edge, front edge and the ends of its two tongues
FACE = lay.D - 132  # front of the backpanel; the connectors stand between it and BACK
TONGUES = {"L": (CAGE[0] + 36, CAGE[0] + 149), "R": (CAGE[0] + 160, CAGE[0] + 268)}

CPU = {
    0: "A ETCMP|C EISDN|D ETCDP|E ETCDG|F EISDE|G EISDF|H EISDC|J EISDQ|K EISDR|L EISDB|M EISDM|N 645DL|P EISDK|Q EISDD|R EISDA1|S EISDA2|T EISDA3|U EISDA4",
    1: "A EISDA5|B EISDA6|C EISDA7|D EISDA8|E EISDJ|F ETCDH|G ETCAK|J ETCAM|K ETCAD|L ETCAJ|M ETCAB|N ETCAE|P ETCAF|Q ETCAN|R ETCAP|S ETDBA|U ETMBG",
    2: "A ETMBL|C ETMBB|E ETDBH|G ETDBD|J ETDCX|L ETDPX|N ETMCH|Q ETMCP|S ETMCG|U ETCCU1",
    3: "A ETCCU2|E ETMCQ|G |H |J |K |L |M |Q ETMPH",  # six narrow boards without a readable tag
    4: "A ETMPC|C ETMPE|E ETMPF",
}


def boards(rack):
    """[(slot index, name)]"""
    return [(LETTERS.index(q[0]), q[2:]) for q in CPU[rack].split("|")]


def tag(name):
    """The slot tag as inside-02 shows it: the last two letters, a bare number for the eight EISDA boards."""
    return name[5:] if name.startswith("EISDA") else name[3:]


def z(rack, slot):
    """Underside of the board in a slot."""
    i = LETTERS.index(slot) if isinstance(slot, str) else slot
    return HIGH - 6 - rack * MODULE - 10 - i * PITCH


def up(v):
    """A height read in a cabinet whose zones ran from 190 to 1790, as those of dps8_racks_inside.py."""
    return LOW + (v - 190) * (HIGH - LOW) / 1600


# free-edge connectors, each joining two boards: (module, upper slot, lower slot, side, upper name, lower name, colour)
EDGE_CONNECTORS = [
    (0, "E", "F", "R", "ETCDG", "EISDE", "grey"), (0, "G", "H", "R", "EISDF", "EISDC", "grey"), (0, "K", "L", "L", "EISDR", "EISDB", "cream"),
    (0, "N", "P", "L", "645DL", "EISDK", "cream"), (1, "E", "F", "L", "EISDJ", "ETCDH", "grey"), (1, "P", "Q", "R", "ETCAF", "ETCAN", "grey"),
    (1, "Q", "R", "L", "ETCAN", "ETCAP", "grey"), (1, "R", "S", "R", "ETCAP", "ETDBA", "grey"), (1, "S", "U", "L", "ETDBA", "ETMBG", "grey"),
    (2, "C", "E", "R", "ETMBB", "ETDBH", "grey"), (2, "E", "G", "L", "ETDBH", "ETDBD", "grey"), (2, "G", "J", "R", "ETDBD", "ETDCX", "grey"),
    (2, "J", "L", "L", "ETDCX", "ETDPX", "grey"), (2, "Q", "S", "L", "ETMCP", "ETMCG", "grey"),
    (4, "A", "C", "R", "ETMPC", "ETMPE", "grey"), (4, "C", "E", "L", "ETMPE", "ETMPF", "grey"),
]  # fmt: skip

# cables between boards: the chart of figure 3-3, sheet 3. (part, name, ends as (module, slot, side, label))
CABLES = [
    ("cable_eisdm", "Cable EISDM to EISDJ", [(0, "M", "R", "EISDM-R P1"), (1, "E", "R", "EISDJ-R P2")]),
    ("cable_etcab", "Cable ETCAB to ETMBG to ETCCU1", [(1, "M", "R", "ETCAB-R P2"), (1, "U", "R", "ETMBG-R P1"), (2, "U", "L", "ETCCU1-L P3")]),
    ("cable_etmbb", "Cable ETMBB to ETMPH", [(2, "C", "L", "ETMBB-L P1"), (3, "Q", "L", "ETMPH-L P2")]),
]  # fmt: skip
SLIDING = [(0, "S", 250), (1, "C", 310), (1, "K", 220), (2, "C", 330), (2, "N", 270)]  # module, slot, how far out in mm

# IOM: read off open-01 with the module height as the scale. "": bare board, x: clear cable boots, g: grey connector, k: black cable plugs, led: the board with seven lamps
IOM = {
    0: [("A", ""), ("E", "x"), ("F", "x"), ("H", ""), ("K", ""), ("M", "g"), ("R", ""), ("T", "")],
    1: [(c, "k" if c in "DGKNR" else "") for c in LETTERS[1:]],
    2: [("B", ""), ("D", "led"), ("E", ""), ("F", ""), ("G", ""), ("H", ""), ("M", ""), ("P", "x"), ("S", "x")],
}

# power column V: location, bottom, top; the blower fills 190 to 458
COLUMN = [(n, up(a), up(b)) for n, a, b in (
    ("vj1", 1638, 1790), ("vh1", 1484, 1638), ("vg1", 1337, 1484), ("vf1", 1199, 1337), ("ve1", 1052, 1199), ("vd1", 955, 1052), ("vc1", 779, 955), ("s04", 702, 779),
    ("s03", 595, 697), ("s02", 461, 595))]  # fmt: skip
_TAIL = {"ve1": "blank", "vd1": "voltage", "vc1": "control", "s04": "blank", "s03": "entry", "s02": "breaker"}
PLATES = {
    "cpu": {"vj1": "option", "vh1": "slave", "vg1": "slave", "vf1": "master"} | _TAIL,
    "iom": {"vj1": "blank", "vh1": "blank", "vg1": "slave", "vf1": "master"} | _TAIL,
}
PLATES["mmu"] = PLATES["cpu"]
OPENINGS = ("WOC", "WOE", "WOG", "WOJ", "WOL", "WON")  # cable openings in the panel of zone W, top to bottom
