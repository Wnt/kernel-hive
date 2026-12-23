"""The five cards and the backplane of the Xerox 6085 processor.

A card is built flat, as its board lies on a bench: x = u from the rear edge, y = v from the lower edge, parts on top.
`stand` turns it into its slot. Places: xdr6085_layout. Sources: xdr6085.sources.md, "Inside"."""

import bits
import geo
from inside import plate, plated, shroud
from mathutils import Matrix

from machines import xdr6085_inside_art as pic
from machines import xdr6085_layout as lay
from machines import xdr6085_rear as rear


def stand(obs, x):
    """From the bench into the slot whose component face lies at x."""
    t = Matrix(((0, 0, -1, x), (-1, 0, 0, lay.Y_REAR), (0, 1, 0, lay.Z_LOW), (0, 0, 0, 1)))
    for ob in obs:
        ob.data.transform(t)
    return obs


def dip(k, u, v, pins, wide, axis, look, sock=0, only=None):
    """Chip with one leg face a pin. `only`: "socket" or "chip" of a pair that comes apart."""
    k.at(u, v, 0, 0 if axis == "v" else -90)
    w, ln = pic.size(pins, wide)
    row = wide * 1.27
    z = 0.0
    if sock:
        if only != "chip":
            k.box(row * 2 + 2.2, ln + 0.5, 3.6, "sock", z=0)
        z = 3.6
    if only == "socket":
        return
    u0, v0, u1, v1 = k.rects[pic.key(look, pins, wide)][0]
    side = "paleic" if look == "pale" else "ceramic2" if look in ("i82586", "am2901") else "chip"
    a, b, c = w / 2, ln / 2, 0.3
    n = k._add([(-a, -b, z + 0.5), (a, -b, z + 0.5), (a, b, z + 0.5), (-a, b, z + 0.5),
                (-a + c, -b + c, z + 4.2), (a - c, -b + c, z + 4.2), (a - c, b - c, z + 4.2), (-a + c, b - c, z + 4.2)])  # fmt: skip
    for i in range(4):
        j = (i + 1) % 4
        k.poly([n + i, n + j, n + 4 + j, n + 4 + i], side)
    k.poly([n + 4, n + 5, n + 6, n + 7], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    foot = z - (3.0 if only == "chip" else -0.05)
    for s in (-1, 1):
        for i in range(pins // 2):
            y = (i - (pins / 2 - 1) / 2) * 2.54
            q = k._add(
                [
                    (s * (a - 0.05), y - s * 0.7, z + 2.5),
                    (s * (a - 0.05), y + s * 0.7, z + 2.5),
                    (s * (row + 0.2), y + s * 0.3, foot),
                    (s * (row + 0.2), y - s * 0.3, foot),
                ]
            )
            k.poly([q + 3, q + 2, q + 1, q], "pin")
    if only == "chip":
        k.poly([n + 3, n + 2, n + 1, n], side)


def cap(k, u, v, way):
    """Small moulded capacitor lying flat; "u1" is a thin upright one beside a memory chip."""
    k.at(u, v, 0)
    if way == "u1":
        k.box(7.0, 2.2, 3.4, "yellowcap", taper=0.3)
    else:
        a, b = (6.2, 2.4) if way == "u" else (2.4, 6.2)
        k.box(a, b, 2.4, "chokeblack", z=0.2, taper=0.4)


def resistor(k, u, v, way, col="resistor", ln=6.0, r=1.0):
    k.at(u, v, 0, 0 if way == "u" else 90)
    k.box(ln, 2 * r, 2 * r, col, z=0.3, taper=0.35)
    for s in (-1, 1):
        k.box(1.6, 0.5, 0.5, "tin", x=s * (ln / 2 + 0.7), z=1.0)


def edge_plug(k, v, n):
    """Black connector of three rows on the front edge of a card."""
    ln = n * 2.54 + 12
    k.at(0, 0, 0)
    e = lay.CARD[0]
    k.box(9.0, ln, 10.4, "connbrown", x=e - 4.4, y=v, z=1.6, taper=0.4)
    k.box(3.4, n * 2.54 + 3, 8.0, "black", x=e - 1.4, y=v, z=2.9)
    for i in range(n):
        k.box(3.2, 0.7, 0.8, "tin", x=e - 10.2, y=v + (i - (n - 1) / 2) * 2.54, z=1.4)
    for s in (-1, 1):
        k.box(5, 5, 1.2, "tin", x=e - 5, y=v + s * (ln / 2 - 3), z=12)


def port_body(k, z, n):
    """Housing of a D connector behind the card's plate."""
    k.at(0, 0, 0)
    ln = rear.SIZES[n][1] + 9
    k.box(10.5, ln, 11.2, "black", x=6.0, y=z - lay.Z_LOW, z=0.1, taper=0.3)
    for s in (-1, 1):
        k.box(7, 6, 12.0, "tin", x=4.4, y=z - lay.Z_LOW + s * (ln / 2 - 2.6), z=0.1)


def shield(m, i):
    """Sheet on the solder side, with its edges turned towards the board, and the screws that carry it."""
    w, h = lay.CARD
    g = m["galv"]
    out = [geo.box("shield", (w - 14, h - 3, 0.8), ((w - 14) / 2, h / 2, -4.8), g, 0)]
    out += [geo.box("fold", (w - 14, 0.8, 3.0), ((w - 14) / 2, y, -4.4), g, 0) for y in (2.0, h - 2.0)]
    return out


def board(m, br, rect):
    return plate(m, br, rect, rect, 0, lay.CARD[0], 0, lay.CARD[1], 0)


def finish(k, m, name, obs, i, x=None):
    """All of a card but its rear plate, turned into slot C(i)."""
    plated(obs, {"zinc": m["galv"]})
    if k.v:
        obs.append(k.make("bits_" + name, m["bits"]))
    return stand(obs, rear.card_x(i) + lay.BOARD_X)


def plcc(k, u, v, side, look, sock=False):
    k.at(u, v, 0)
    n = 17 if side < 26 else 21
    if sock:
        k.box(side + 5, side + 5, 3.4, "sock")
    z = 3.4 if sock else 0
    k.box(side, side, 3.6, "chip", z=z + 0.4, taper=0.3, top=look)
    if not sock:
        from inside import legs

        legs(k, n, (side * 0.9, side * 0.9), (side / 2, side / 2), 2.4, 0.4, 0, 0.6)


def iop(m, uv, rects, br):
    """I/O processor: (the card, the chips that a service engineer moves to a new board)."""
    k, c = bits.Kit(uv, rects), bits.Kit(uv, rects)
    for q in lay.IOP:
        dip(k, *q, only="socket" if q[6] == 2 else None)
        if q[6] == 2:
            dip(c, *q, only="chip")
    for u, v, w, h in lay.CANS:
        k.at(u, v)
        k.box(w, h, 5.0, "crystal", z=0.4, taper=0.5)
    for u, v, w, h in lay.SWITCH:
        k.at(u, v)
        k.box(w, h, 4.6, "white", z=0.4, taper=0.2)
        for s in (-1, 1):
            for i in range(8):
                k.box(0.8, 0.7, 1.4, "tin", x=s * (w / 2 + 0.5), y=(i - 3.5) * h / 8.2)
    u, v, w, h = lay.LCC
    k.at(u, v)
    k.box(w + 6, h - 2, 4.2, "sock")
    k.box(w, h - 4, 3.2, "alu", z=4.2, taper=0.3)
    k.label("lcc", w - 3, h - 8, z=7.45)
    for s in (-1, 1):
        k.box(4, h, 7.6, "black", x=s * (w / 2 + 3), taper=0.4)
    for u, v, ln in lay.SIP:
        k.at(u, v)
        k.box(2.2, ln, 5.4, "sip", z=0.3, taper=0.3)
    for u, v, dia in lay.ELCO:
        k.at(u, v).can(dia, 12, "cap")
    for q in lay.RES:
        resistor(k, *q)
    for q in lay.CAPS:
        cap(k, *q)
    for u, v, ln in lay.CHOKES:
        k.at(u, v)
        k.box(ln, 4.4, 4.4, "chokeblack", z=0.3, taper=0.9)
    for n, d in (("enet", 15), ("floppy", 37), ("keybd", 9), ("comm", 25), ("printer", 25)):
        port_body(k, rear.SPOT[n], d)
    edge_plug(k, lay.J_UP[0] - lay.Z_LOW, lay.J_UP[1])
    edge_plug(k, lay.J_LOW[0] - lay.Z_LOW, lay.J_LOW[1])
    chips = stand([c.make("bits_chips", m["bits"])], rear.card_x(4) + lay.BOARD_X)
    return finish(k, m, "iop", [board(m, br, "iop"), *shield(m, 4)], 4), chips


def meb(m, uv, rects, br):
    k = bits.Kit(uv, rects)
    for q in lay.MEB:
        dip(k, *q)
    for q in lay.MEB_RES:
        resistor(k, *q, ln=5.4, r=0.8)
    for q in lay.MEB_CAPS:
        cap(k, *q)
    edge_plug(k, lay.J_UP[0] - lay.Z_LOW, lay.J_UP[1])
    return finish(k, m, "meb", [board(m, br, "meb"), *shield(m, 2)], 2)


def mpb(m, uv, rects, br):
    k = bits.Kit(uv, rects)
    for q in lay.MPB + lay.MPB_ALU:
        dip(k, *q)
    for (u, v, s), look in zip(lay.MPB_ARRAYS, ("mdc", "mcc"), strict=True):
        plcc(k, u, v, s - 5, look, True)
    for q in lay.MPB_CAPS:
        cap(k, q[0], q[1], "v" if q[2] == "v" else "u")
    port_body(k, rear.SPOT["busext"], 25)
    edge_plug(k, lay.J_UP[0] - lay.Z_LOW, lay.J_UP[1])
    return finish(k, m, "mpb", [board(m, br, "mpb"), *shield(m, 3)], 3)


def dcm(m, uv, rects, br):
    k = bits.Kit(uv, rects)
    for q in lay.DCM:
        dip(k, *q)
    for (u, v, s), look in zip(lay.DCM_ARRAYS, ("ddc", "mcc", "mcc"), strict=True):
        plcc(k, u, v, s if look == "ddc" else s - 5, look, look != "ddc")
    for q in lay.DCM_CAPS:
        cap(k, *q)
    for u, v, w, h in lay.DCM_CAN:
        k.at(u, v)
        k.box(w, h, 5.4, "crystal", z=0.4, taper=0.5)
    port_body(k, rear.SPOT["display"], 15)
    edge_plug(k, lay.J_UP[0] - lay.Z_LOW, lay.J_UP[1])
    return finish(k, m, "dcm", [board(m, br, "dcm"), *shield(m, 1)], 1)


def option(m, uv, rects):
    """C5 without an option: the bare stiffener with its guide strip and the small bracket at the rear edge."""
    k, g = bits.Kit(uv, rects), m["galv"]
    w, h = lay.CARD
    out = [geo.box("stiffener", (w - 10, h - 8, 1.0), ((w - 10) / 2, h / 2 - 2, -2.0), g, 0)]
    out += [
        geo.box("fold", (1.0, h - 8, 5.0), (w - 10.5, h / 2 - 2, -2.0), g, 0),
        geo.box("fold", (w - 10, 1.0, 5.0), ((w - 10) / 2, 2.5, -2.0), g, 0),
    ]
    k.at(0, 0, 0)
    k.box(w - 22, 6.0, 3.4, "guide", x=(w - 10) / 2, y=h - 4, z=-2.0)
    k.box(9, 50, 1.2, "guide", x=6, y=h * 0.54, z=-1)
    for x in (8, w - 16):
        for y in (12, 128, 176, 236, 292):
            k.at(x, y, -1.0).screw(2.6, 0, 1.6)
    return finish(k, m, "option", out, 5)


def outline(cut, z0, z1, inset=0.0, ear=None):
    x0, x1 = lay.BP[0] + inset, lay.BP[1] - inset
    a, b = cut
    top = [(x1, ear[1]), (ear[0], ear[1]), (ear[0], z1)] if ear else [(x1, z1)]
    return [(x0, z0), (x1, z0), *top, (a + inset, z1), (a + inset, b - inset), (x0, b - inset)]


def backplane(m, uv, rects, br):
    y0, y1 = lay.BP_Y
    x0, x1, z0, z1 = lay.BP
    ob = geo.prism("bits_backplane", outline(lay.BP_CUT, z0, z1, ear=(104.0, 473.0)), "y", y0, y1, m["boards"])
    la = ob.data.uv_layers.get("art") or ob.data.uv_layers.new(name="art")
    for f in ob.data.polygons:
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            if abs(f.normal.y) < 0.5:
                la.data[li].uv = br["edge"]
                continue
            r = br["bpfront" if f.normal.y < 0 else "bprear"]
            s = (c.x - x0) / (x1 - x0)
            la.data[li].uv = (
                r[0] + (r[2] - r[0]) * (s if f.normal.y < 0 else 1 - s),
                r[1] + (r[3] - r[1]) * (c.z - z0) / (z1 - z0),
            )
    k = bits.Kit(uv, rects)
    rows = [(x + lay.CONN_X, *lay.J_UP) for x in lay.SLOT[:4]] + [
        (lay.SLOT[4] + lay.CONN_X, *lay.J_C5),
        lay.J_SUPPLY,
        lay.J_DISK,
    ]
    rows += [(x + lay.CONN_X, *lay.J_LOW) for x in lay.SLOT[1:]]
    for x, z, n in rows:  # sockets towards the cards
        k.at(x, y1, z, rx=-90)
        k.box(11, n * 2.54 + 12, 2.6, "connbrown", taper=0.2)
        for j in (-1, 0, 1):
            k.box(0.9, n * 2.54, 0.12, "pinrow", x=j * 2.54, z=2.6)
    for x, z in lay.J_FAN:
        k.at(x, y1, z, rx=-90)
        shroud(k, 8, 12, 7, "nylon", 0.9)
    k.at(0, 0, 0)
    a, b = lay.BAR  # stiffening bar across the front
    k.box(x1 - x0 - 4, 2.6, b - a, "black", y=y0 - 1.3, z=a)
    stays(k)
    return [ob, k.make("bits_bpparts", m["bits"])]


def screws(m, uv, rects):
    """Eight that hold the backplane, each with a cross slot."""
    k = bits.Kit(uv, rects)
    for x, z in lay.BP_SCREWS:
        y = lay.BP_Y[0] - (
            2.6 if lay.BAR[0] < z < lay.BAR[1] else -0.6 if z > 470 else 0
        )  # the top cover's wall is close
        k.at(x, y, z, rx=90)
        k.tube([(1.5, -4.0), (1.5, 0.0), (3.4, 0.0), (3.4, 0.9), (2.4, 1.6)], "tin", "z", 12)
        k.box(4.2, 0.7, 0.05, "black", z=1.6)
        k.box(0.7, 4.2, 0.05, "black", z=1.6)
    return [k.make("bits_bpscrews", m["bits"])]


def stays(k):
    """The ninth screw, in the middle: it stays in, as it holds the bar."""
    x, z = lay.BP_STAYS
    k.at(x, lay.BP_Y[0] - 2.6, z, rx=90)
    k.tube([(3.4, 0.0), (3.4, 0.9), (2.4, 1.6)], "tin", "z", 12)


def shield_plate(m):
    y0, y1 = lay.SHIELD_Y
    ob = geo.prism("bpshield", outline((-14.0, 440.0), 48, 470, 1.5), "y", y0, y1, m["galv"])
    geo.cut(
        ob,
        [geo.prism("s", geo.rrect(17, 22, 8.4, 4, x, z), "y", y0 - 2, y1 + 2, None) for x, z in lay.SHIELD_HOLES],
        m["galv"],
    )
    return plated([ob], {"zinc": m["galv"]})
