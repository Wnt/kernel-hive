"""The O2's doubly curved outline as formulas. Fitted to seven photos with solved cameras, two of them straight from the side (sources in o2.sources.md).

Plan: x right seen from the front, y to the back, millimetres, z up from the desk. Both mouldings are symmetrical in x.
`section` is the outline at one height: bowed rear, corner, barrel-shaped side, corner, bowed front.
"""

import numpy as np

KEYS = ("xr", "xf", "yr", "yf", "bs", "bf", "br", "cr", "cf")  # half width at the rear and front, depths, bow of side, front and rear, corner radii
NSIDE, NC, NF = 9, 7, 9
# polynomials in (z / 300), constant first
BODY = {
    "xr": (103.961, 4.77, -23.346),
    "xf": (95.067, -9.387, -3.219),
    "yr": (111.603, 16.984, -14.042),
    "yf": (-119.14, -15.987, 8.918, -8.59, 34.763),
    "bs": (-3.449, -2.568, 12.759),
    "bf": (13.223, 16.953, -9.504),
    "br": (4.488, 6.268, 0.882),
    "cr": (17.599, -15.22, 6.123),
    "cf": (19.993, -8.741, -2.354),
}
# flare of the base, from its rear middle to its front middle: how far it stands out at the desk, and how much it swells on the way
FLARE = (19.03, 14.79, 9.43, 14.36, 19.6, 13.8, 8.1, 9.6)
SWELL = (0.03, 1, 1, 0.46, 0.67, 0, 0.29, 0.74)
TURN = (17.3, 8.3, 1.87)  # its turned-in lower edge: height, depth in front, depth at the sides
DESK = 1.9  # height at which FLARE is measured
TOP = {  # crown; depth (r) and height (h) of the rounding at the sides, front and rear
    "zc": 305.276,
    "ax": 6.492,
    "ay": 8.395,
    "y0": 1.327,
    "rs": 19.981,
    "rf": 20.846,
    "rr": 5.529,
    "hs": 35.187,
    "hf": 23.813,
    "hr": 12.534,
}


def along(n):
    """n places from the rear (0) to the front (1) of a side, closer together where the joint of the left side climbs."""
    q = np.linspace(0, 1, 400)
    d = 1 + 2.2 * np.exp(-(((q - 0.45) / 0.07) ** 2)) + 2.2 * np.exp(-((q / 0.08) ** 2))
    d = np.concatenate([[0], np.cumsum((d[1:] + d[:-1]) / 2)])
    return np.interp(np.linspace(0, 1, n), d / d[-1], q)


def spread(table, ns, nc, nf):
    """A table of eight values along half the outline, as one smooth value for each of its points."""
    q = np.concatenate([np.linspace(0, 1, nf), np.linspace(1, 2, nc + 2)[1:-1], 2 + 3 * along(ns), np.linspace(5, 6, nc + 2)[1:-1], np.linspace(6, 7, nf)])
    v = np.array(table, float)
    m = np.gradient(v)
    m[0] = m[-1] = 0
    i = np.clip(q.astype(int), 0, len(v) - 2)
    u = q - i
    return (2 * u**3 - 3 * u * u + 1) * v[i] + (u**3 - 2 * u * u + u) * m[i] + (3 * u * u - 2 * u**3) * v[i + 1] + (u**3 - u * u) * m[i + 1]


def section(p, z, ns=NSIDE, nc=NC, nf=NF, ins=(0.0, 0.0, 0.0)):
    """Half outline (x >= 0) at heights z (array): (len(z), n, 2), from the middle of the rear to the middle of the front.
    `ins` draws side, rear and front in, and the corners with them, so an inner outline never folds over."""
    z = np.atleast_1d(np.asarray(z, float))
    s = z / 300.0
    q = {k: sum(c * s**i for i, c in enumerate(p[k])) for k in KEYS}
    xr, xf, yr, yf = (q[k][:, None] for k in ("xr", "xf", "yr", "yf"))
    bs, bf, br, cr, cf = (q[k][:, None] for k in ("bs", "bf", "br", "cr", "cf"))
    xr, xf, yr, yf = xr - ins[0], xf - ins[0], yr - ins[1], yf + ins[2]
    cr, cf = np.maximum(cr - max(ins[0], ins[1]), 1.5), np.maximum(cf - max(ins[0], ins[2]), 1.5)

    def rear(x):
        return yr + br * (1 - (x / xr) ** 2)

    def front(x):
        return yf - bf * (1 - (x / xf) ** 2)

    def side(y):
        t = (y - yf) / (yr - yf)
        return xf + (xr - xf) * t + 4 * bs * t * (1 - t)

    u = np.linspace(0, 1, nf)[None, :]
    a = u * (xr - cr)
    b = (yr - cr) + along(ns)[None, :] * ((yf + cf) - (yr - cr))
    c = (1 - u) * (xf - cf)

    def corner(p0, pc, p1):
        t = np.linspace(0, 1, nc + 2)[None, 1:-1]
        w = 0.75  # rational quadratic: close to a circle
        d = (1 - t) ** 2 + 2 * w * t * (1 - t) + t * t
        return [((1 - t) ** 2 * p0[i] + 2 * w * t * (1 - t) * pc[i] + t * t * p1[i]) / d for i in (0, 1)]

    r0, r1 = (a[:, -1:], rear(a[:, -1:])), (side(b[:, :1]), b[:, :1])
    f0, f1 = (side(b[:, -1:]), b[:, -1:]), (c[:, :1], front(c[:, :1]))
    k1, k2 = corner(r0, (xr, yr), r1), corner(f0, (xf, yf), f1)
    x = np.concatenate([a, k1[0], side(b), k2[0], c], 1)
    y = np.concatenate([rear(a), k1[1], b, k2[1], front(c)], 1)
    return np.stack([x, y], -1)


def crown(t, x, y):
    """Height of the top."""
    return t["zc"] - t["ax"] * (x / 80) ** 2 - t["ay"] * ((y - t["y0"]) / 100) ** 2


def normals(c):
    """Outward normals in plan of half outlines (..., n, 2)."""
    d = np.gradient(c, axis=-2)
    d[..., 0, :] = d[..., -1, :] = (1, 0)
    d[..., -1, 0] = -1
    n = np.stack([-d[..., 1], d[..., 0]], -1)
    n[..., 0, :], n[..., -1, :] = (0, 1), (0, -1)
    return n / np.linalg.norm(n, axis=-1, keepdims=True)


def edge_radius(t, n):
    """Height of the rounding between wall and top: its own at front, sides and rear."""
    nx, ny = n[..., 0], n[..., 1]
    return t["hs"] * nx**2 + np.where(ny > 0, t["hr"], t["hf"]) * ny**2


def body_rings(p, t, z0, nz=14, nr=7, inset=0.0, **kw):
    """Rings (k, n, 3) of the blue shell from height z0 (number, or one a point) up and round the top edge."""
    c = section(p, [250.0], **kw)[0]
    r = edge_radius(t, normals(c))
    top = crown(t, c[:, 0], c[:, 1]) - r
    z0 = np.broadcast_to(np.asarray(z0, float), top.shape)
    at = np.arange(len(c))
    out = []
    for u in np.linspace(0, 1, nz):
        z = z0 + (top - z0) * u
        out.append(np.column_stack([section(p, z, ins=(inset,) * 3, **kw)[at, at], z]))
    for f in np.linspace(0, np.pi / 2, nr)[1:]:
        ins = [inset + (t[k] - inset) * (1 - np.cos(f)) for k in ("rs", "rr", "rf")]
        w = section(p, top, ins=ins, **kw)[at, at]
        out.append(np.column_stack([w, crown(t, w[:, 0], w[:, 1]) - r + (r - inset) * np.sin(f)]))
    return np.array(out)
