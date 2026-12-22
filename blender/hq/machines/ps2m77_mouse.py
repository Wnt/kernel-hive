"""IBM PS/2 mouse 33G5430 for the Model 77, in the frame of `valuepoint_mouse` (cord and buttons at +Y, z 0 the desk),
whose underside, logo and size it shares. The shell is its own: the video frames show the mouse from the side, where
its back and the joint between base and top are both arched. Sources: ps2m77.sources.md.
"""

import math

import geo

from machines import valuepoint_mouse as vpm

L, W, CORD = vpm.L, vpm.W, vpm.CORD
END = 31.0  # length of the rounded ends
SIDE = (-23.5, -8.0, 8.0)  # points along the straight sides, so that the arch bends there too


def outline(i, n=11):
    """Outline inset by i, from the middle of the right side round by the cord end."""
    a, e, s = W / 2 - i, max(END - i, 0.4), L / 2 - END
    right = [(a, y) for y in SIDE[1:]]
    arc = [(a * math.copysign(abs(math.cos(t)) ** 0.93, math.cos(t)), s + e * math.sin(t)) for t in (math.pi * k / (2 * n) for k in range(2 * n + 1))]
    left = [(-x, -y) for x, y in right]
    return right + arc + left + [(-x, -y) for x, y in arc]


def joint(y):
    """Height of the joint: 23 mm in the middle, 15 at the cord, 17 at the hand."""
    q = y / (L / 2)
    return 23.0 - (8.0 if y > 0 else 6.0) * q * q


def back(x, y):
    q = y / (L / 2)
    return 34.9 - (10.0 if y > 0 else 6.5) * q * q - 1.6 * (x / (W / 2)) ** 2


def ring(i, z):
    return [geo.Vector((x, y, z(x, y) if callable(z) else z)) for x, y in outline(i)]


def up(k, d=0.0):
    """A share k of the way from the joint to the back."""
    return lambda x, y: joint(y) + d + k * (back(x, y) - joint(y) - d)


def low(k, d=0.0):
    return lambda x, y: k * joint(y) + d


def ridge(ob):
    """Weld the last, almost closed ring to a line, so that no sliver of a face runs along the middle."""
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(ob.data)
    for v in bm.verts:
        if abs(v.co.x) < 0.5 and abs(v.co.y) < L / 2 - END + 0.6 and v.co.z > 20:
            v.co.x = 0
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.05)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=0.01)
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def mouse(m, arts):
    base = geo.loft("mbase", [ring(5.4, 0.9), ring(3.4, 1.5), ring(1.2, 5), ring(0.3, low(0.6)), ring(0.2, low(1, -0.7)), ring(1.6, low(1, -0.7)), ring(1.6, low(1, 1))], m["mbase"])
    rim = [ring(1.4, low(1, -0.4)), ring(0.4, low(1, -0.4)), ring(0, low(1))]
    for q in range(1, 6):
        t = math.pi / 2 * q / 5
        rim.append(ring(9.5 * (1 - math.cos(t)), up(0.12 + 0.88 * math.sin(t))))
    rim += [ring(i, back) for i in (17, 25, 33)]
    top = ridge(geo.loft("mtop", rim, m["ivory"]))
    ys = L / 2 - vpm.SEAM * L
    geo.cut(top, [geo.box("s", (W + 10, 0.7, 40), (0, ys, joint(ys) + 2.6), None, 0)], m["void"])
    geo.cut(top, [geo.box("s", (0.7, L, 40), (0, ys + L / 2 + 0.2, joint(L / 2) + 2.6), None, 0)], m["void"])
    fill = geo.loft("mfill", [ring(3.0, low(1)), ring(3.4, up(0.35)), ring(10, up(0.8))], m["void"])
    for ob in (base, top):
        geo.shade(ob, math.radians(40))
    y = -L * 0.30
    slope = (back(0, y + 1) - back(0, y - 1)) / 2
    out = [base, fill, top, geo.decal("d_mlogo", 19, 8, (0, y, back(0, y) + 0.2), (1, 0, 0), (0, 1, slope), m["decal"], arts["vp_mlogo"][0])]
    out += vpm.bottom(m, arts)
    boot = [geo.xz([(r * math.cos(2 * math.pi * i / 16), CORD[2] + r * math.sin(2 * math.pi * i / 16)) for i in range(16)], L / 2 + d) for r, d in ((3.6, -3), (3.4, 1.4), (2.6, 2.2))]
    out.append(geo.loft("mboot", boot, m["mbase"]))
    return out


def far(mat):
    """Its own silhouette, rounder than the shared one."""
    def thin(i, z):
        p = ring(i, z)
        return [p[q] for q in range(0, len(p), 2)]

    return [geo.loft("f", [thin(3.0, 0.8), thin(0, joint_far), thin(4.0, up(0.7)), thin(14.0, back)], mat, False, True)]


def joint_far(x, y):
    return joint(y)
