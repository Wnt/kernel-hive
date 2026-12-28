"""HP 98752A, the 19-inch colour monitor that Sony made for the 98550A board. A Trinitron: curved from side to side only.

Proportions from two photos whose camera was worked out; its overall size is that of Sony's sister model (hp370.sources.md).
"""

import math

import geo
import ports as pt
from machines import hp370_layout as L
from machines.hp370_case import RIGHT, bnc, bx, fuse, inlet, mark, stud

R = 850.0  # radius of the glass
F, BACK = L.MF, L.MF + L.MB + L.CD
TOP = L.CZ + L.CH


def bow(x):
    return L.BOW * (2 * x / L.MW) ** 2


def ring(w, h, r, y, cz, bent=True, n=10):
    return [geo.Vector((x, y + (bow(x) if bent else 0), z)) for x, z in geo.rrect_n(w, h, r, 4, n, 0, cz)]


def fx(q):
    """x on the rear, from the share of its width that a photo gives; the viewer's left is +x."""
    return L.CW / 2 - q * L.CW


def fz(q):
    return TOP - q * L.CH


def front(m, arts):
    w, h, cz = L.MW, L.MH, L.MZ + L.MH / 2
    c, g = m["cream"], m["grey"]
    gw, gh = L.GLASS
    e = 8.6
    back = F + L.MB
    loops = [
        ring(w - 60, h - 50, 10, back, cz, False),
        ring(w - 5, h - 5, 12, back, cz, False),
        ring(w, h, 14, back - 3, cz, False),
        ring(w, h, 14, F + 4, cz),
    ]
    loops += [
        ring(w - 2.2, h - 2.2, 13, F + 1.2, cz),
        ring(w - 7, h - 7, 11, F, cz),
        ring(w - 2 * e, h - 2 * e, 7, F, cz),
        ring(w - 2 * e, h - 2 * e, 7, F + 3, cz),
    ]
    out = [geo.loft("housing", loops, c, False, False)]
    e += 0.7
    loops = [
        ring(w - 2 * e, h - 2 * e, 6.5, F + 3, cz),
        ring(w - 2 * e, h - 2 * e, 6.5, F + 0.7, cz),
        ring(w - 2 * e - 1, h - 2 * e - 1, 6, F + 0.2, cz),
    ]
    loops += [ring(gw + 8, gh + 9, 6, F + 0.2, L.GZ), ring(gw + 6.5, gh + 7.5, 6, F + 0.8, L.GZ)]
    lip = [
        geo.Vector((x, geo.tube_y(x, z, L.GZ, F + 11, R, 0) + 0.5, z))
        for x, z in geo.rrect_n(gw, gh, 6, 4, 10, 0, L.GZ)
    ]
    out.append(geo.loft("mask", [*loops, lip], g, False, False))
    glass = geo.crt_face(gw + 4, gh + 4, R, F + 11, L.GZ, L.RASTER, m["screen"], m["tube"], 14, 0, 4.0)
    y = F + bow(-190) + 0.05
    turn = math.degrees(math.atan(2 * L.BOW * 2 * -178 / L.MW * 2 / L.MW))
    ob = geo.decal("d_badge", 58.0, 9.4, (0, 0, 0), (1, 0, 0), (0, 0, 1), m["print"], arts["b_mon"][0])
    x0 = -L.MW / 2 + 0.079 * L.MW + 31
    out.append(geo.move(ob, (x0, F + bow(x0) - 0.05 - 0.2, L.MZ + 0.069 * L.MH), (0, 0, turn)))
    del y
    return out, glass


def cabinet(m, arts):
    w, h, cz = L.CW, L.CH, L.CZ + L.CH / 2
    c = m["cream"]
    a = F + L.MB - 1
    loops = [ring(w + 8, h + 8, 14, a, cz, False, 1), ring(w + 1, h + 1, 12, a + 5, cz, False, 1), ring(w, h, 12, BACK - 4, cz, False, 1), ring(w - 2.4, h - 2.4, 11, BACK - 1.2, cz, False, 1),
             ring(w - 8, h - 8, 9, BACK, cz, False, 1)]  # fmt: skip
    body = geo.loft("cabinet", loops, c, False, True)
    slots = []
    for s in (-1, 1):
        for i in range(12):
            y = BACK - 22 - 7.0 * i
            slots.append(bx(*sorted((s * (w / 2 - 2.6), s * (w / 2 + 5))), y - 1.3, y + 1.3, L.CZ + 30, TOP - 30))
    geo.cut(body, slots, m["shade"])
    # the sunk panel, with a sloping upper wall
    x0, x1, z0, z1, dep = fx(0.898), fx(0.088), fz(0.862), fz(0.640), 11.0
    out_, in_ = ((x0 - 3, x1 + 3, z0 - 3, z1 + 16, BACK + 1), (x0, x1, z0, z1, BACK - dep))
    walls = [[(p, y, q) for p, q in ((a_, c_), (b_, c_), (b_, d_), (a_, d_))] for a_, b_, c_, d_, y in (out_, in_)]
    geo.cut(body, [geo.hull("c", *walls, None)], c)
    y = BACK - dep + 0.2
    panel = m["grey"]
    s = fx(0.253)
    out = [
        body,
        bx(x0 + 0.3, s - 0.4, y, y + 1.0, z0 + 0.3, z1 - 0.3, panel, 0, 1, "rpanel"),
        bx(s + 0.4, x1 - 0.3, y, y + 1.0, z0 + 0.3, z1 - 0.3, panel, 0, 1, "rpanel"),
    ]
    y += 1.0
    ix, iz, vx = fx(0.165), fz(0.803), [fx(q) for q in (0.322, 0.3855, 0.449)]
    out += inlet(m, ix, iz, y, 28.4, 20.6, False)
    out.append(bx(s + 2.5, x1 - 1.5, y, y + 0.8, fz(0.735), z1 - 1, c, 0, 1, "fuseplate"))
    yy = y + 0.8
    out += fuse(m, fx(0.163), fz(0.668), yy, 8.4)
    for ob in out[-3:]:
        if ob.name.startswith("fusecap"):
            ob.data.materials[0] = m["dark"]
    out.append(
        geo.decal(
            "m_fuse", 13.6, 7.8, (fx(0.219), yy + 0.06, fz(0.664)), RIGHT, (0, 0, 1), m["print"], arts["m_fuse"][0]
        )
    )
    out.append(mark(m, arts, "m_wired", 6.0, (ix, yy + 0.06, fz(0.703)), RIGHT))
    for a_, b_ in ((0.113, 0.680), (0.212, 0.683), (0.124, 0.718), (0.200, 0.722), (0.121, 0.803), (0.211, 0.803)):
        out.append(stud("rscrew", 2.9, y, yy + 1.6, m["dark"], (fx(a_), fz(b_))))
    out.append(mark(m, arts, "m_ac", 2.6, (ix, y + 0.06, fz(0.752)), RIGHT))
    out.append(
        geo.decal(
            "m_label",
            232 * 0.98,
            27 * 0.98,
            ((s + x0) / 2 + 9, y + 0.06, fz(0.692)),
            RIGHT,
            (0, 0, 1),
            m["print"],
            arts["m_label"][0],
        )
    )
    for x in vx:
        out += bnc(m, x, iz + 2, y, 6.6, False)
    out.append(mark(m, arts, "m_video", 13.2, (vx[1], y + 0.06, iz + 17.2), RIGHT))
    for x, z in ((190, TOP + 13), (-190, TOP + 13), (226, L.CZ - 16), (-226, L.CZ - 16)):
        out.append(geo.cylinder("hole", 3.6, F + L.MB - 2, F + L.MB + 0.3, "y", m["black"], (x, z), 12))
    return out


def stand(m, arts):
    """Pedestal: its front edge holds the controls and shows below the housing. What is under it, no photo shows."""
    c = m["cream"]
    x0, x1, y0, z0, z1 = -137.0, 149.0, F + 45.0, 8.0, L.MZ - 0.6
    out = [
        bx(x0, x1, y0, y0 + 270, z0, z1 + 4, c, 2.4, 2, "pod"),
        bx(x0 + 10, x1 - 10, y0 + 70, y0 + 270, z1, L.CZ + 1, c, 0, 1, "riser"),
    ]
    out.append(bx(x0 + 14, x1 - 14, y0 + 14, y0 + 262, 0, z0 + 1, m["dark"], 1.0, 1, "sole"))
    zc = 20.0
    for x in (-104, -69, -34, 60):
        out.append(bx(x - 7.5, x + 7.5, y0 - 1.6, y0 + 6, z0 + 1.6, z0 + 9, c, 1.4, 1, "knob"))
        out.append(bx(x - 8.6, x + 8.6, y0 - 0.15, y0 + 2, z0 + 0.8, z0 + 9.8, m["shade"], 0, 1, "knobgap"))
    out.append(mark(m, arts, "m_icons", 3.4, (-59, y0 - 0.06, zc + 5.0)))
    out.append(bx(101, 127, y0 - 0.2, y0 + 2, zc - 6.6, zc + 8.0, m["shade"], 0, 1, "swgap"))
    a = geo.prism(
        "live_button_monitor",
        [(y0 - 2.6, zc - 5.8), (y0 - 1.0, zc + 7.2), (y0 + 3, zc + 7.2), (y0 + 3, zc - 5.8)],
        "x",
        102,
        126,
        c,
    )
    geo.bevel(a, 0.5, 1)
    out.append(a)
    out.append(
        pt.turned(
            "lampring",
            [(pt.circle(2.6, 14), y0 + 0.1), (pt.circle(2.4, 14), y0 - 0.3), (pt.circle(1.8, 14), y0 - 0.3)],
            c,
            93,
            zc - 1,
        )
    )
    out.append(geo.cylinder("live_lamp_monitor", 1.8, y0 - 0.5, y0 + 1, "y", m["ledoff"], (93, zc - 1), 14))
    return out


__all__ = ["BACK", "cabinet", "front", "fx", "fz", "stand"]
