"""The desk of the IBM 3036 in the plan frame: tops, frames 10, 11 and 12, covers, doors, pads and casters."""

import geo
from machines import desk_ibm3036_layout as lay
from machines.ibm7094_kit import box, mark
from machines.ibm7094_wire import W

D, S, U = lay.DEPTH, lay.SOUTH, lay.UNDER
L10, E11, D11 = lay.LEN10, lay.END11, lay.DEPTH11
F, C, CAP = lay.FOOT, lay.COVER, lay.CAP
F10 = 76.0  # frame 10 stands on casters, its covers a little higher
BAY = -960.0  # post between the gates and the diskette drive of frame 10
EMC = D + 349.0  # frame 11: the enclosure of 13 3/4 in beside frame 10
BAY11 = 1500.0  # post between gate C and the diskette drive of frame 11


def tag(obs, name):
    for o in obs:
        o["part"] = name
    return obs


def tops(m):
    """White laminate on a slab, in three pieces: two joints show in the photos."""
    t = m["top"]
    a, b = lay.SEAMS
    z0, z1 = lay.TOP - lay.SLAB, lay.TOP
    g = 0.9
    # the corner piece carries frame 11: an L would do as well, but the joint in the photos crosses frame 10 only
    corner = box("top_11", g, E11, a + g, 0, z0, z1, t, 1.6)
    middle = box("top_10", 0, D, b + g, a - g, z0, z1, t, 1.6)
    end = box("top_12", 0, D, -S, b - g, z0, z1, t, 1.6)
    return tag([corner], "top_11") + tag([middle], "top_10") + tag([end], "top_12")


def panels(m):
    """What does not open: end panels, kneehole panels, sides of the cabinet."""
    k, b = m["char"], m["blue"]
    end12 = [
        box("cap", 0, D, -S, -S + CAP, F, U, k, 1.5),
        box("cap", D - 60, D, -S + CAP, -S + 70, F, U, k, 1.5),
        box("cap", 0, 60, -S + CAP, -S + 70, F, U, k, 1.5),
    ]
    end11 = [
        box("cap", E11 - CAP, E11, -D11, 0, F, U, k, 1.5),
        box("cap", E11 - 70, E11 - CAP, -D11, -D11 + 60, F, U, k, 1.5),
        box("cap", E11 - 70, E11 - CAP, -60, 0, F, U, k, 1.5),
    ]
    knee12 = [box("knee", lay.KNEE12 - C, lay.KNEE12, -S + CAP + 1, -L10 - C - 1, F, U - 60, b, 1.2)]
    x = D + 96  # joint seen in the press photo
    y = lay.KNEE11
    knee11 = [
        box("knee", x + 1, E11 - CAP - 1, y, y + C, F, U - 4, b, 1.2),
        box("knee", D + 1, x - 1, y, y + C, F, U - 4, b, 1.2),
    ]
    side = [
        box("side", 1, lay.KNEE12 - 1, -L10 - C, -L10, F10, U, k, 1.2),
        box("side", lay.KNEE12 + 1, D - 1, -L10 - C, -L10, F10, U, k, 1.2),
    ]
    side.append(box("side", D - C, D, -D11, y + C, F10, U, b, 1.2))  # beside the knees under display A
    north = [box("side", C + 2, D - 2, -C, 0, F10, U, k, 1.2)]
    out = (
        tag(end12 + knee12, "covers_12")
        + tag(end11 + knee11, "covers_11")
        + tag(side, "side_10")
        + tag(north, "north_10")
    )
    return out


def door(name, m, mat, x0, x1, y0, y1, z0=F10):
    """Sheet door with a folded edge and a dark lining, 20 mm thick."""
    ob = box(name, x0, x1, y0, y1, z0, U - 2, mat, 1.5)
    return ob


def doors(m, arts):
    """Doors by name: front (the one with the badge), rear a and b of frame 10, c and d of frame 11."""
    k, b = m["char"], m["blue"]
    out = {}
    y0, y1 = -L10 + 1.5, -D11 - 3
    front = [door("door", m, b, D - C, D, y0, y1)]
    q = W(arts["shut"], m["print"])
    q.on((D + 0.4, -1447.5, 632), (0, 1, 0)).label("badge", 50, 50)
    q.slab(-25.5, 25.5, -25.5, 25.5, -0.8, -0.1, "steel")
    q.on((D, y1 - 24, 391), (0, 1, 0))
    q.tube([(8, 0), (8, 1.6), (6.6, 2.2), (6.6, 1.2), (0.1, 1.2)], "steel", "z", 14)
    q.slab(-0.8, 0.8, -4.4, 4.4, 1.2, 1.35, "black")
    front.append(q.out("badge"))
    out["front"] = front
    mid = -L10 / 2
    for n, a0, a1 in (("a", mid + 0.4, -1.5), ("b", -L10 + 1.5, mid - 0.4)):
        out[n] = [door("door", m, k, 0, C, a0, a1), ribs(m, arts, (C, a0, a1))]
    mid = (D + E11 - CAP) / 2
    for n, a0, a1 in (("c", D + 1.5, mid - 0.4), ("d", mid + 0.4, E11 - CAP - 1.5)):
        out[n] = [box("door", a0, a1, -C, 0, F, U - 2, k, 1.5), ribs(m, arts, (a0, a1, -C), True)]
    out["front"].append(ribs(m, arts, (D - C, y0, y1), False, -1))
    return {n: tag(obs, f"door_{n}") for n, obs in out.items()}


def ribs(m, arts, at, north=False, s=1):
    """Stiffening channels and the pad on the inner side of a door."""
    k = W(arts["shut"], m["print"])
    k.at()
    z0, z1 = F10 + 30, U - 34
    if north:
        a0, a1, y = at
        for z, e in ((z0, 30), ((z0 + z1) / 2, 51), (z1, 30)):
            k.slab(a0 + e, a1 - e, y - 9, y, z - 11, z + 11, "frame", 1)
        for u in (a0 + 40, a1 - 40):
            k.slab(u - 11, u + 11, y - 9, y, z0 + 11, z1 - 11, "frame", 0)
    else:
        x, a0, a1 = at
        lo, hi = sorted((x, x + 9 * s))
        for z, e in ((z0, 30), ((z0 + z1) / 2, 51), (z1, 30)):
            k.slab(lo, hi, a0 + e, a1 - e, z - 11, z + 11, "frame", 0)
        for v in (a0 + 40, a1 - 40):
            k.slab(lo, hi, v - 11, v + 11, z0 + 11, z1 - 11, "frame", 0)
    return k.out("ribs")


def frames(m, arts):
    """Welded frames of square tube: installation drawings INST 100, 101 and 110."""
    t = 26.0
    out = []

    def bars(name, lines, col="frame"):
        k = W(arts["shut"], m["print"])
        k.at()
        for x0, x1, y0, y1, z0, z1 in lines:
            k.slab(x0, x1, y0, y1, z0, z1, col)
        out.extend(tag([k.out("bars")], name))

    def ring(x0, x1, y0, y1, z):
        return [
            (x0, x1, y0, y0 + t, z, z + t),
            (x0, x1, y1 - t, y1, z, z + t),
            (x0, x0 + t, y0 + t, y1 - t, z, z + t),
            (x1 - t, x1, y0 + t, y1 - t, z, z + t),
        ]

    x0, x1, y0, y1 = C + 11, D - C - 11, -L10 + 2, -C - 3
    lo, hi = F10 + 12, U - t - 2
    post = lambda x, y: (x, x + t, y, y + t, lo + t, hi)  # noqa: E731
    ten = ring(x0, x1, y0, y1, lo) + ring(x0, x1, y0, y1, hi)
    ten += [post(x, y) for x in (x0, x1 - t) for y in (y0, y1 - t, BAY)]
    ten += [(x0 + t, x1 - t, BAY, BAY + t, z, z + t) for z in (lo, hi)]
    ten += [(400, 400 + t, y0 + t, BAY, hi, hi + t)]
    bars("frame_10", ten)
    x0, x1, y0, y1 = D + 4, E11 - CAP - 3, lay.KNEE11 + C + 3, -C - 12
    lo = F + 8
    eleven = ring(x0, x1, y0, y1, lo) + ring(x0, x1, y0, y1, hi)
    eleven += [post(x, y) for x in (x0, x1 - t, EMC, BAY11) for y in (y0, y1 - t) if (x, y) != (EMC, y1 - t)]
    eleven += [(E11 - 66, E11 - CAP - 3, -D11 + 62, y0, hi, hi + t)]
    bars("frame_11", eleven)
    x0, x1, y0, y1 = 4, D - 4, -S + CAP + 40, -L10 - C - 3
    twelve = ring(x0, x1, y0, y1, hi) + [(lay.KNEE12 - C - t - 2, lay.KNEE12 - C - 2, y0, y1, F + 6, F + 6 + t)]
    bars("frame_12", twelve, "char")
    return out


def feet(m, arts):
    out = []

    def pad(x, y, name):
        k = W(arts["shut"], m["print"])
        k.at(x, y)
        k.tube([(21, 0), (22, 2), (22, 7), (14, 10)], "chrome", "z", 20)
        k.tube([(11.5, 9), (11.5, F + 4)], "chrome", "z", 16)
        out.extend(tag([k.out("pad")], name))

    for y in (-31, -D11 + 31):
        pad(E11 - 25, y, "frame_11")
    for x in (31, D - 31):
        pad(x, -S + 25, "frame_12")
    for i, (x, y) in enumerate(((76, -76), (D - 76, -76), (76, -L10 + 76), (D - 100, -L10 + 64))):
        k = W(arts["shut"], m["print"])
        k.at(x, y, 0, rz=(20, -35, 60, 5)[i])
        k.tube([(20, -15), (25, -12), (25, 12), (20, 15)], "rubber", "y", 20)
        k.f, k.t, n = k.f, k.t, len(k.v)
        for j in range(n):
            k.v[j].z += 25.2
        k.at(x, y, 0, rz=(20, -35, 60, 5)[i])
        for s in (-1, 1):
            k.slab(-14, 14, s * 20 - 2, s * 20 + 2, 14, 62, "steel")
        k.slab(-16, 16, -22, 22, 62, 66, "steel")
        k.at(x, y).tube([(8, 64), (8, 90)], "steel", "z", 12)
        out.extend(tag([k.out("caster")], "frame_10"))
    return out


def shadows(m):
    """Black stand-ins under the tops, where one could look between covers that never open."""
    v = m["void"]
    return [geo.box("fill_top", (D - 60, 400, 2), (D / 2, -L10 - 300, lay.TOP - lay.SLAB - 1.4), v, 0)]


def about(name):
    """Hinges of the doors, plan frame."""
    t = 1.4
    at = {
        "door_front": ((D, -L10 + 1.5, 400), (0, 0, 1), -92),
        "door_a": ((0, -1.5, 400), (0, 0, 1), -100),
        "door_b": ((0, -L10 + 1.5, 400), (0, 0, 1), 100),
        "door_c": ((D + 1.5, 0, 400), (0, 0, 1), 100),
        "door_d": ((E11 - CAP - 1.5, 0, 400), (0, 0, 1), -100),
    }[name]
    label = {
        "door_front": "Front door",
        "door_a": "Rear door at the gates",
        "door_b": "Rear door at the diskette drive",
        "door_c": "Rear door at gate C",
        "door_d": "Rear door at the second diskette drive",
    }
    return {"name": label[name], "at": lay.out(at[0]), "open": {"axis": at[1], "deg": at[2], "time": t}}


__all__ = ["about", "doors", "feet", "frames", "mark", "panels", "shadows", "tops"]
