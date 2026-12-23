"""Places on the Nokia 9300, shared by the artwork and the shapes (plain numbers, no Blender, no Pillow).

Frame of the CLOSED phone in millimetres: x runs along its length, the earpiece end at +66 and the connector end at -66;
y = 0 is the hinge axis and the front edge lies at -51; z = 0 is the back, 12 the parting plane, 21 the outer face.
Sources: nokia9300.sources.md.
"""

import math

L, W, T = 132.0, 51.0, 21.0  # user's guide, page 106
PART, EDGE = 12.0, -0.4  # parting plane; hinge side of both halves
CY = EDGE - W / 2


def bow(x, y):
    """The long front side and both ends are bowed; the hinge side is straight."""
    return x * (1 - 0.012 * ((y - CY) / (W / 2)) ** 2), EDGE + (y - EDGE) * (1 - 0.052 * (x / 66) ** 2)


def outer(px, py):
    """A place on the outer face, from the squared-up photo of it (0.1608 mm a pixel)."""
    return 66 - (py - 47) * 0.1608, EDGE - (px - 201) * 0.1608


def seam(x, y):
    """Height of the seam under the domed cover: lowest at the four corners."""
    u, v = min(1.0, abs(x) / 66), min(1.0, abs(y - CY) / (W / 2))
    return 16.3 + 1.6 * (1 - (u * v) ** 2) + 0.3 * (1 - u * u)


def crown(x, y):
    """Height of the outer face: it falls towards the ends, a little towards the sides."""
    u, v = x / 66, (y - CY) / (W / 2)
    return T - 1.4 * u * u - 0.45 * v * v


MID = 354.5  # that photo's middle line of the keypad


def mirror(pts):
    return [(2 * MID - x, y) for x, y in pts][::-1]


def rounded(pts, r, seg=2):
    """Polygon with its corners rounded; r is one radius or one a corner."""
    out, n = [], len(pts)
    rs = r if isinstance(r, (list, tuple)) else [r] * n
    for i, p in enumerate(pts):
        a, b = pts[i - 1], pts[(i + 1) % n]
        la, lb = math.dist(a, p), math.dist(b, p)
        ua, ub = [(a[k] - p[k]) / la for k in (0, 1)], [(b[k] - p[k]) / lb for k in (0, 1)]
        dot = max(-1.0, min(1.0, ua[0] * ub[0] + ua[1] * ub[1]))
        half = math.acos(dot) / 2
        if rs[i] < 0.02 or half > 1.5:
            out.append(tuple(p))
            continue
        t = min(rs[i] / math.tan(half), la * 0.45, lb * 0.45)
        s, e = [p[k] + ua[k] * t for k in (0, 1)], [p[k] + ub[k] * t for k in (0, 1)]
        for j in range(seg + 1):  # quadratic arc through the corner
            q = j / seg
            out.append(tuple((1 - q) ** 2 * s[k] + 2 * q * (1 - q) * p[k] + q * q * e[k] for k in (0, 1)))
    return out


def ccw(pts):
    a = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1], strict=True))
    return pts if a > 0 else pts[::-1]


def inset(pts, d):
    """Offset inwards (outwards when d < 0) of a CCW polygon."""
    out, n = [], len(pts)
    for i, p in enumerate(pts):
        a, b = pts[i - 1], pts[(i + 1) % n]
        nrm = []
        for u, v in ((a, p), (p, b)):
            q = math.dist(u, v) or 1
            nrm.append((-(v[1] - u[1]) / q, (v[0] - u[0]) / q))
        mx, my = nrm[0][0] + nrm[1][0], nrm[0][1] + nrm[1][1]
        k = 2 / max(mx * mx + my * my, 0.8)
        out.append((p[0] + mx * d * k, p[1] + my * d * k))
    return out


# --- phone keypad on the cover, photo pixels -----------------------------------------------------
_LEFT = {
    "soft": [(233, 404), (295, 404), (294, 448), (235, 446)],
    "call": [(235, 452), (294, 454), (298, 500), (265, 495), (238, 492)],
    "a": [(238, 498), (265, 500), (299, 506), (301, 553), (240, 550)],
    "b": [(240, 556), (301, 559), (304, 608), (244, 605)],
    "c": [(244, 611), (304, 614), (307, 664), (252, 661)],
    "d": [(253, 667), (307, 670), (309, 711), (280, 711), (264, 694)],
}
_MIDDLE = {
    "2": [(316, 512), (335, 515), (354.5, 516), (374, 515), (393, 512), (391, 557), (318, 557)],
    "5": [(318, 563), (391, 563), (389, 611), (320, 611)],
    "8": [(320, 617), (389, 617), (386.5, 664), (322.5, 664)],
    "0": [(323, 670), (386, 670), (383, 717), (326, 717)],
}
NAMES_L = {"soft": "softl", "call": "send", "a": "1", "b": "4", "c": "7", "d": "*"}
NAMES_R = {"soft": "softr", "call": "end", "a": "3", "b": "6", "c": "9", "d": "#"}


GROW = 0.17  # leaves gaps of 0.6 mm between the keys


def phone_keys():
    """name -> outline (x, y) counter-clockwise."""
    out = {}
    for k, pts in _LEFT.items():
        for name, q in ((NAMES_L[k], pts), (NAMES_R[k], mirror(pts))):
            out[name] = inset(ccw(rounded([outer(*p) for p in q], 0.35)), -GROW)
    for k, pts in _MIDDLE.items():
        out[k] = inset(ccw(rounded([outer(*p) for p in pts], [0.35, 0.35, 1.7, 1.7] if k == "0" else 0.35)), -GROW)
    return out


CREASE = 4.0  # the middle keys slope down outside this distance from their middle line


def phone_wells():
    """Outline of the hole round each column of keys."""
    left = [(230, 401), (298, 401), (297, 454), (303, 505), (310, 714), (278, 714), (261, 696), (249, 665), (240, 610), (235, 500)]
    mid = [(313, 508.5), (335, 511.5), (354.5, 512.5), (374, 511.5), (396, 508.5), (389.5, 668), (386, 720.5), (323, 720.5), (319.5, 668)]
    r = [0.3, 0.3, 0.1, 0.3, 0.3, 0.3, 0.3, 1.9, 1.9, 0.3][: len(mid)]
    r = [0.3, 0.1, 0.1, 0.1, 0.3, 0.1, 1.9, 1.9, 0.1]
    return [ccw([outer(*p) for p in q]) for q in (left, mirror(left))] + [ccw(rounded([outer(*p) for p in mid], r))]


NAV = outer(354.5, 455)
NAVPLATE = [(302, 404), (316, 400), (354.5, 397), (393, 400), (407, 404), (404, 455), (410.5, 504), (390, 507.5), (354.5, 509.5), (319, 507.5), (298.5, 504), (305, 455)]
LCD = (outer(354, 276), 28.8)  # middle and side of the outer display
WINDOW = (239, 161, 468, 385)
POWER, EAR = outer(439, 93), outer(354, 88)
EARHOLES = (330, 342, 380)


def smooth(pts, n=5):
    """Catmull-Rom through the points."""
    p = [pts[0], *pts, pts[-1]]
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:], strict=False):
        for i in range(n):
            t = i / n
            out.append(tuple(0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t**3) for k in (0, 1)))
    return [*out, pts[-1]]


_HALF = [(228, 500), (229, 560), (230.5, 610), (235, 650), (247, 700), (263, 724), (284, 740), (314, 750), (354.5, 753)]
RING = smooth([*_HALF, *mirror(_HALF)[1:-2], (484, 560), (490, 500), (497, 450), (507, 410), (521, 388), (545, 378)])
ARCH = [(232, 47), (229, 200), (227.5, 400), *RING]
_IN = [(231, 500), (232, 560), (235, 610), (241, 650), (257, 699), (272, 717), (292, 730), (318, 738), (354.5, 741)]
ARCH_IN = [*smooth([*_IN, *mirror(_IN)[1:]]), (479, 404)]

# --- communicator keyboard (Nordic layout, as in the station) ---------------------------------------
ROW = (5.6, 11.1, 17.7, 24.7, 31.7, 38.8)
X0, FIRST, U = -56.0, 9.6, 9.1
APPS = ("Desk", "Telephone", "Messaging", "Web", "Contacts", "Documents", "Calendar", "My own")
GAP = 0.2


def col(i):
    return X0 if i == 0 else X0 + FIRST + U * (i - 1)


def foot(x):
    """Lower edge of the bottom row: it follows the bow of the case."""
    return 46.3 - 2.5 * (x / 66) ** 2


def board():
    """(name, left, right, far edge, near edge) with y counted from the hinge towards the typist."""
    w = (col(12) - X0) / 8
    out = [(n, X0 + w * i, X0 + w * (i + 1), ROW[0], ROW[1]) for i, n in enumerate(APPS)]
    rows = (["Esc", *"1234567890", "+", "back"], ["tab", *"QWERTYUIOP", "Å"], ["Caps", *"ASDFGHJKL", "Ö", "Ä"], ["shiftl", *"ZXCVBNM", "up", "-", "shiftr"])
    for r, names in enumerate(rows):
        out += [(n, col(i), col(i + 1), ROW[r + 1], ROW[r + 2]) for i, n in enumerate(names)]
    out.append(("enter", col(12), col(13), ROW[2], ROW[4]))
    for n, a, b in (("Ctrl", 0, 1), ("Chr", 1, 2), (",", 2, 3), (".", 3, 4), ("space", 4, 7), ("left", 7, 8), ("down", 8, 9), ("right", 9, 10), ("Menu", 10, 11)):
        out.append((n, col(a), col(b), ROW[5], None))
    return out


# The station's drawing of the phone (spa/src/ui/device/nokia9300/keys.ts) has an id for each key; the nodes take them, "_" for ".".
KEY_ID = dict(zip(APPS, ("app_desk", "app_tel", "app_msg", "app_web", "app_contacts", "app_docs", "app_cal", "app_own"), strict=True))
KEY_ID |= {"back": "bksp", "+": "eq", "Å": "hash", "Ö": "semi", "Ä": "quote", "-": "slash", "shiftl": "shift_l", "shiftr": "shift_r", ",": "comma", ".": "period"}
COVER_ID = {"*": "star", "#": "hash", "softl": "soft_l", "softr": "soft_r"}


def key_id(n):
    return "key_" + (KEY_ID.get(n) or ("k" + n if n.isdigit() else n.lower()))


def board_key(ent):
    n, x0, x1, y0, y1 = ent
    a, b = x0 + GAP, x1 - GAP
    far = -(y0 + GAP)
    if y1 is not None:
        near = [(a, GAP - y1), (b, GAP - y1)]
    else:
        near = [(a + (b - a) * i / 3, GAP - foot(a + (b - a) * i / 3)) for i in range(4)]
    r = [4.0 if n == "Ctrl" else 0.25, *[0.0] * (len(near) - 2), 0.25, 0.25, 0.25]
    return rounded([*near, (b, far), (a, far)], r, 3 if n == "Ctrl" else 1)


def board_well():
    e = 0.3
    near = [(x, -foot(x) - e) for x in (-56 - e, -45, -30, -15, 0, 15, 30, col(11) + e)]
    pts = [*near, (col(11) + e, -ROW[4] - e), (63 + e, -ROW[4] - e), (63 + e, -ROW[1] + e), (col(12) + e, -ROW[1] + e), (col(12) + e, -ROW[0] + e), (-56 - e, -ROW[0] + e)]
    return rounded(pts, [4.3, *[0.0] * 6, *[0.4] * 7], 4)


STICK = (53.8, -38.6)
SLOTS = [(58.6, -6.3), (58.6, -8.5)]  # loudspeaker, 7 x 1.3

# --- inside of the lid ----------------------------------------------------------------------------
GLASS = (0.3, -25.8)  # middle of the screen
ACTIVE, HOLE = (98.9, 30.9), (100.2, 32.2)
COMMAND = [(-41.6, -33.6), (-33.6, -25.6), (-25.6, -17.4), (-17.4, -9.7)]


def command_key(i):
    y0, y1 = COMMAND[i]
    a, b = y0 + 0.2, y1 - 0.2

    def right(y):  # the outer side is bowed
        return 63.2 - 0.0062 * (y + 25.7) ** 2

    top = i == 0
    low = i == 3
    pts = [(56.0, a + (0.35 if top else 0)), (right(a) - (0.5 if top else 0), a), (right((a + b) / 2), (a + b) / 2), (right(b) - (0.5 if low else 0), b), (56.0, b - (0.3 if low else 0))]
    return rounded(pts, [0.2, 1.3 if top else 0.2, 0, 1.3 if low else 0.2, 0.2], 4)


# --- hinge: (x, radius) of the turned parts -------------------------------------------------------
PODS = {
    "right_in": [(23.7, 0.9), (24.0, 1.5), (27.0, 2.45), (30.2, 3.2), (31.5, 3.3), (37.65, 3.3)],
    "right_out": [(37.95, 3.3), (46.5, 3.3), (47.8, 3.2), (51.0, 2.4), (55.0, 1.2), (55.7, 0.6)],
    "left_out": [(-55.0, 0.9), (-54.4, 1.4), (-51.5, 2.4), (-50.4, 2.7), (-41.45, 2.7)],
    "left_in": [(-41.25, 2.7), (-31.2, 2.7), (-30.0, 2.5), (-27.4, 1.95), (-27.2, 1.7)],
}
TUBE = (-27.2, -5.3, 2.0)

# --- back -----------------------------------------------------------------------------------------
DOOR = (-54.8, 47.8, -45.4)  # battery cover: both ends, front edge at the middle
WELL = (3.6, 42.3)  # battery
