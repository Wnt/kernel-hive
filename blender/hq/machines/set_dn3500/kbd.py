"""Apollo's Low-Profile Keyboard, Model II: 106 caps in five wells of a flat case whose rear part stands a step higher.

Places and widths come from one photo (DN3000 set) with its camera solved from the pitch of 36 keys (rms 0.5 pixel) and from the maker's
square figures; case 524 x 189 mm by the same camera. Slope, heights and the underside are estimates; the rear follows figure 12-2.
Every key is an object of its own: the hall presses them one by one.

Own frame: middle of the case on the table, front -Y."""

import math

import geo
import keyboard as kb
import ports

from machines.set_dn3500 import keys as table
from machines.dim8100.live import tag

U = kb.U
W, D, SLOPE = 524.0, 189.0, 7.0
LEFT = -W / 2 + 102.0  # left edge of ESC
KEYS_Y = D / 2 - 59.8  # rear edge of the row of function keys
FRONT_Z = 14.0  # height of the sloping top where the front lip begins
LIP_Y = -D / 2 + 9.0
STEP_Y, STEP_H = KEYS_Y + 7.0, 3.6
TOP = (6.0, 6.0)  # how much narrower the face of a key is than its pitch
BACK = 1.5  # the face lies towards the rear of the key
SINK = 1.6  # how deep the foot of a cap sits under the top of the case
HEIGHT = 9.4
TRAVEL = 3.6
SCULPT = {0: (1.5, 7), 1: (1.0, 5), 2: (0.3, 1), 3: (0.0, -2), 4: (0.4, -5), 5: (0.0, -4)}
GREEN = "#7be04c"
BAY_X, BAY_W, BAY_Z, BAY_H, BAY_D = -49.0, 88.0, 7.5, 15.5, 17.0  # recess of the two sockets, seen from the front
SOCKETS = {
    "cpu": (BAY_X - 21.5, D / 2 - BAY_D + 0.4, BAY_Z + 7.9),
    "mouse": (BAY_X + 21.5, D / 2 - BAY_D + 0.4, BAY_Z + 7.9),
}


def keys():
    out = []
    for d in table.table():
        notch = tuple(q * U for q in table.RETURN_NOTCH[:2]) + (table.RETURN_NOTCH[2],) if d["id"] == "return" else None
        row = 3 if d["id"] in ("return", "kp.enter") else d["row"]
        dish = -0.5 if d["id"] == "space" else 0.5 if d["id"] == "return" else 1.0
        k = kb.Key(LEFT + d["x"] * U, d["row"] * U, d["w"] * U, d["h"] * U, d["legend"], d["tone"], row, dish, notch)
        k.id, k.node = d["id"], table.node(d)
        out.append(k)
    return out


def top_z(y):
    return FRONT_Z + (y - LIP_Y) * math.tan(math.radians(SLOPE))


def section(x):
    """The case's outline at x, from the front foot over the top to the rear foot: (y, z), drawn in at both ends."""
    r, e, fall = 11.0, 8.0, 4.6  # radius of the corners in plan, width and height of the rounding along the sides
    q = max(abs(x) - (W / 2 - r), 0.0)
    back = r - math.sqrt(max(r * r - q * q, 0.0))
    q = max(abs(x) - (W / 2 - e), 0.0)
    drop = fall * (1 - math.sqrt(max(1 - (q / e) ** 2, 0.0)))
    y0, y1 = -D / 2 + back, D / 2 - back
    s = STEP_Y
    rear = top_z(s) + STEP_H
    pts = [(y0 + 3.0, 1.6), (y0 + 0.8, 1.8), (y0, 3.0), (y0, 7.2), (y0 + 0.7, 8.8), (y0 + 2.4, 10.3), (y0 + 5.6, 12.3)]
    pts += [
        (max(LIP_Y - 1.4, y0 + 7.0), FRONT_Z - 0.35),
        (max(LIP_Y + 1.0, y0 + 8.6), top_z(LIP_Y + 1.0)),
        (-20, top_z(-20)),
    ]
    pts += [
        (s - 1.8, top_z(s - 1.8)),
        (s - 1.0, top_z(s) + 0.3),
        (s, top_z(s) + STEP_H * 0.52),
        (s + 0.9, rear - 0.3),
        (s + 3.6, rear + 0.1),
    ]
    pts += [
        (y1 - 14, rear + 1.6),
        (y1 - 5.5, rear + 1.7),
        (y1 - 2.6, rear + 0.9),
        (y1 - 0.8, rear - 1.0),
        (y1, rear - 3.6),
    ]
    pts += [(y1, 23.6), (y1 - 0.4, 23.2), (y1 - 3.0, 23.2), (y1 - 3.0, 3.0), (y1 - 4.0, 1.6)]
    return [(y, max(z - drop, 1.2) if z > 9 else z) for y, z in pts]


def case(m):
    ends = [W / 2 - 11 + 11 * math.sin(math.pi / 2 * i / 6) for i in range(7)] + [
        W / 2 - 8 + 8 * math.sin(math.pi / 2 * i / 5) for i in range(5)
    ]
    xs = sorted({round(s * x, 3) for x in ends for s in (-1, 1)} | {-120.0, 0.0, 120.0})
    ob = geo.loft("kbd_case", [geo.yz(section(x), x) for x in xs], m["paint"])
    geo.shade(ob, math.radians(32))
    return ob


def wells(m):
    """Cutters of the five openings, in the plane of the keys (y towards the typist is negative)."""
    g = 0.7

    def prism(pts):
        return geo.prism("well", [(LEFT + x * U, -y * U) for x, y in pts], "z", -9.0, 30.0, m["void"])

    def box(x0, y0, x1, y1):
        e = g / U
        return prism([(x0 - e, y1 + e), (x1 + e, y1 + e), (x1 + e, y0 - e), (x0 - e, y0 - e)])

    e = g / U
    fn, end = table.X_FN, table.X_FN + 16.0
    main = [
        (fn - e, 1 + e), (-e, 1 + e), (-e, 3 - e), (-0.75 - e, 3 - e), (-0.75 - e, 5 + e), (3.5 - e, 5 + e), (3.5 - e, 6 + e), (11.5 + e, 6 + e),
        (11.5 + e, 5 + e), (15.25 + e, 5 + e), (15.25 + e, 1 + e), (end + e, 1 + e), (end + e, -e), (fn + 8.5 - e, -e), (fn + 8.5 - e, 1 - e),
        (fn + 7.5 + e, 1 - e), (fn + 7.5 + e, -e), (fn - e, -e),
    ]  # fmt: skip
    return [
        box(table.X_LEFT, 0, table.X_LEFT + 3, 6),
        prism(main),
        box(table.X_RIGHT, 0, table.X_RIGHT + 5, 1),
        box(table.X_PAD, 2, table.X_PAD + 4, 6),
    ]


def cap(k, m, made):
    """One key. A stepped shift is a low cap over the whole width with a raised one, a pitch and a bit wide, on its middle."""
    mats = {k.tone: m["key"]}
    white = made[k.tone]
    if k.id not in table.STEPPED:
        top = (TOP[0], 8.6) if k.id == "space" else TOP
        return kb.caps(
            "caps",
            [k],
            mats,
            white,
            top,
            HEIGHT,
            BACK if k.id != "space" else 2.6,
            SCULPT,
            1.7,
            True,
            3,
            k.id != "space",
        )
    low = kb.Key(k.x, k.y, k.w, k.h, (), k.tone, k.row, 0.0)
    low.rect = white
    mid = kb.Key(k.x + k.w / 2 - 12.6, k.y, 25.2, k.h, k.items, k.tone, k.row, k.dish)
    u0, v0, u1, v1 = k.rect
    full, part = k.w - TOP[0], mid.w - TOP[0]
    c = (u0 + u1) / 2
    mid.rect = (c - (u1 - u0) * part / full / 2, v0, c + (u1 - u0) * part / full / 2, v1)
    a = kb.caps("caps", [low], mats, white, (4.4, 5.0), HEIGHT - 4.4, BACK, SCULPT, 1.4, True, 2)
    b = kb.caps("caps", [mid], mats, white, TOP, HEIGHT, BACK, SCULPT, 1.7, True, 3, False)
    return geo.join([a, b], "caps")


def lock_lamp(k, m):
    """Lens of the CAPS LOCK light at the upper right of its cap, on a stem, so that it stays put when the key goes down."""
    x, y = k.x + k.w - TOP[0] / 2 - 4.6, -(k.y + 4.5)
    z = HEIGHT + SCULPT[3][0] - 0.12
    ob = geo.cylinder("led", 1.25, z - 4.4, z + 0.25, "z", m["led"], (x, y), 14, 0.2)
    return tag("lamp_caps", ob)


def rear(m, arts):
    """Recess at the rear with two 9-contact D sockets: seen from behind the pointing device left, the processor right."""
    out = []
    for x, y, z in SOCKETS.values():
        out += ports.dsub(m, arts, 9, x, z, y, "de9", male=True, posts=True)
    return out


def keyboard(m, arts):
    """(case and all that stays put, {name: what the hall reads}): every key a control of its own."""
    every = keys()
    body = case(m)
    for cutter in wells(m):
        kb.tilt_onto(cutter, SLOPE, KEYS_Y, top_z(KEYS_Y))
        geo.cut(body, [cutter], m["void"])
    geo.cut(body, [geo.box("bay", (BAY_W, 40, BAY_H), (BAY_X, D / 2 - BAY_D + 20, BAY_Z), m["void"], 0)], m["void"])
    out = [body]
    made = arts["setkeys"]
    kb.assign(every, made)
    c, s = math.cos(math.radians(SLOPE)), math.sin(math.radians(SLOPE))
    press = (0.0, TRAVEL * s, -TRAVEL * c)
    about = {"lamp_caps": {"on": GREEN}}
    for k in every:
        obs = tag(k.node, cap(k, m, made))
        about[k.node] = {"under": "keys", "press": press}
        if k.id == "caps.lock":
            obs += lock_lamp(k, m)
        out += [kb.tilt_onto(ob, SLOPE, KEYS_Y, top_z(KEYS_Y) - SINK) for ob in obs]
    for x in (-225, 225):
        for y in (-76, 70):
            out.append(geo.cylinder("kbd_foot", 6.5, 0.0, 2.4, "z", m["rubber"], (x, y), 14))
    return out + rear(m, arts), about


def far(mat, dark):
    prof = [
        (-D / 2, 2),
        (D / 2, 2),
        (D / 2, top_z(STEP_Y) + 4),
        (STEP_Y, top_z(STEP_Y) + 3.6),
        (STEP_Y - 2, top_z(STEP_Y)),
        (LIP_Y, FRONT_Z),
        (-D / 2, 9),
    ]
    out = [geo.prism("f", prof, "x", -W / 2, W / 2, mat)]
    blocks = [(table.X_LEFT, 0, 3, 6, dark), (table.X_FN, 0, 7.5, 1, dark), (table.X_FN + 8.5, 0, 7.5, 1, dark), (table.X_RIGHT, 0, 5, 1, dark),
              (table.X_PAD, 2, 4, 4, dark), (-0.75, 1, 16, 4, mat), (3.5, 5, 8, 1, mat)]  # fmt: skip
    for x, y, w, h, tone in blocks:
        ob = geo.box("f", (w * U - 3, h * U - 3, 9), (LEFT + (x + w / 2) * U, -(y + h / 2) * U, -1.5), tone, 0)
        out.append(kb.tilt_onto(ob, SLOPE, KEYS_Y, top_z(KEYS_Y)))
    return out


__all__ = ["far", "keyboard", "keys"]
