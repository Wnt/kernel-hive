"""The translucent plastic of the Power Macintosh G3 All-in-One: one sheet for the top, the rear panel and the door of the chassis carrier.

Drawn after photographs in neutral light: a milky, faintly warm grey through which the sheet steel shows dimly, set with staggered round
dimples, 11 mm apart in rows 8 mm apart. Nearly all of them are closed; a few near the fan and the power supply are open and look dark.
`sheets(a)` draws milk.png (colour and cover) and milk_n.png (normal map); `lay(parts, region)` puts a moulding on its region.
"""

import math
import random

import art

K = 2.8  # pixels a millimetre
SIZE = (2304, 1400)
PITCH, ROW, DOT = 11.0, 8.0, 2.35
#        first pixel, x at its left edge and direction, upper edge (y or z) and direction
REGIONS = {
    "lid": ((4, 4), -236.0, 1, 488.0),
    "rear": ((1356, 4), 164.0, -1, 412.0),
    "door": ((1356, 900), 153.0, -1, 272.0),
}
EXTENT = {"lid": (472.0, 488.0), "rear": (328.0, 318.0), "door": (306.0, 178.0)}
BODY = (214, 211, 204)
ALPHA = {"lid": 206, "rear": 176, "door": 176}  # of 255


def pixel(region, x, v):
    (px, py), x0, way, top = REGIONS[region]
    return px + (x - x0) * way * K, py + (top - v) * K


def spoon_half(z):
    """Half the width of the recess of the mains socket at height z."""
    if z >= 345:
        return 22.5 * math.sqrt(max(0.0, 1 - ((z - 345) / 33.0) ** 2))
    if z >= 288:
        t = (345 - z) / 57.0
        return 4.6 + 17.9 * (0.5 + 0.5 * math.cos(math.pi * t)) ** 0.9
    return 4.6


SPOON = 121.5  # x of its middle
CUT = [
    (-20, 229),
    (-69, 229),
    (-69, 224),
    (-139, 224),
    (-139, 116),
    (126, 116),
    (126, 150),
    (40, 150),
    (-20, 187),
]  # opening of the carrier's door


def inside(poly, x, y, margin=0.0):
    hit, n = False, len(poly)
    near = 1e9
    for i in range(n):
        (ax, ay), (bx, by) = poly[i - 1], poly[i]
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
            hit = not hit
        t = max(0, min(1, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)))
        near = min(near, math.hypot(ax + t * (bx - ax) - x, ay + t * (by - ay) - y))
    return hit or near < margin


def dots(region):
    """Centres of the dimples of a region, as (x, y or z)."""
    out = []
    if region == "lid":
        from machines.g3aio import form as f

        # places are ways along the skin: across from the middle, back along the crest
        table = [(f.way(y), y) for y in range(20, 448, 3)]
        far = table[-1][0]
        for r in range(60):
            v = far - 9.0 - r * ROW
            y = min(table, key=lambda q: abs(q[0] - v))[1]
            if y < 40:
                break
            w = f.girth(f.lid_side(y) * 0.9999, y) - 13
            for i in range(-22, 23):
                x = i * PITCH + (PITCH / 2 if r % 2 else 0)
                if abs(x) < w and y > f.brow(min(abs(x), 190)) + 22:
                    out.append((x, v))
    elif region == "rear":
        for r in range(8):
            z = 401.0 - r * ROW
            for i in range(-14, 15):
                x = i * PITCH + (PITCH / 2 if r % 2 else 0)
                if (
                    abs(x) < 148
                    and abs(x - SPOON) > spoon_half(z) + 6 + (3 if z > 345 else 0)
                    and math.hypot((x - SPOON) / 29, (z - 345) / 40) > 1
                ):
                    out.append((x, z))
    else:
        for r in range(20):
            z = 261.0 - r * ROW
            for i in range(-14, 15):
                x = i * PITCH + (PITCH / 2 if r % 2 else 0)
                if (
                    abs(x) < 146
                    and abs(x - SPOON) > 9
                    and z > 156
                    and not inside(CUT, x, z, 7)
                    and min(math.hypot(x - s * 83, z - 249) for s in (-1, 1)) > 10
                ):
                    out.append((x, z))
    return out


def dark(region, k):
    """A few dimples are open."""
    return region != "lid" and random.Random(k * 31 + len(region)).random() < 0.06


def sheets(a):
    import numpy as np
    from PIL import ImageFilter

    w, h = SIZE
    rgb = art.Image.new("RGB", SIZE, BODY)
    cover = art.Image.new("L", SIZE, 190)
    d, c = art.ImageDraw.Draw(rgb), art.ImageDraw.Draw(cover)
    height = np.zeros((h, w), np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    for region in REGIONS:
        (px, py), x0, way, top = REGIONS[region]
        ew, eh = EXTENT[region]
        c.rectangle((px - 3, py - 3, px + ew * K + 3, py + eh * K + 3), fill=ALPHA[region])
        # thicker, whiter rims where the wall turns down
        c.rectangle((px, py, px + ew * K, py + eh * K), outline=242, width=round(6 * K)) if region != "lid" else None
        for k, (x, v) in enumerate(dots(region)):
            cx, cy = pixel(region, x, v)
            r = DOT * K
            n = round(r + 4)
            X, Y = round(cx), round(cy)
            sl = np.s_[max(0, Y - n) : Y + n + 1, max(0, X - n) : X + n + 1]
            q = np.hypot(xx[sl] - cx, yy[sl] - cy) / r
            height[sl] = np.maximum(height[sl], 1.15 * K * np.sqrt(np.clip(1 - q**2, 0, 1)) ** 1.0 * (q < 1))
            c.ellipse((cx - r, cy - r, cx + r, cy + r), fill=min(240, ALPHA[region] + 30))
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(226, 223, 216))
            if region != "lid":  # hollow seen as a slightly darker well
                s = r * 0.62
                c.ellipse((cx - s, cy - s, cx + s, cy + s), fill=150)
            if dark(region, k):
                s = r * 0.8
                c.ellipse((cx - s, cy - s, cx + s, cy + s), fill=250)
                d.ellipse((cx - s, cy - s, cx + s, cy + s), fill=(26, 26, 26))
    out = rgb.filter(ImageFilter.GaussianBlur(0.7)).convert("RGBA")
    out.putalpha(cover.filter(ImageFilter.GaussianBlur(0.9)))
    out.save(f"{a}/milk.png")
    soft = height
    for _ in range(2):
        soft = (np.roll(soft, 1, 0) + np.roll(soft, -1, 0) + np.roll(soft, 1, 1) + np.roll(soft, -1, 1) + 2 * soft) / 6
    dx = (np.roll(soft, -1, 1) - np.roll(soft, 1, 1)) / 2
    dy = (np.roll(soft, -1, 0) - np.roll(soft, 1, 0)) / 2
    n = np.dstack([-dx, dy, np.ones_like(dx)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    art.Image.fromarray(((n * 0.5 + 0.5) * 255).round().astype("uint8")).save(f"{a}/milk_n.png")


def material(pl, a):
    m = pl.material("milk", "#ffffff", 0.34, tex=f"{a}/milk.png", blend=True)
    if "print" in m:
        del m["print"]
    nt = m.node_tree
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = pl.image(f"{a}/milk_n.png", True)
    uv = nt.nodes.new("ShaderNodeUVMap")
    uv.uv_map = "art"
    n = nt.nodes.new("ShaderNodeNormalMap")
    n.uv_map = "art"
    n.inputs["Strength"].default_value = 0.8
    nt.links.new(uv.outputs[0], t.inputs[0])
    nt.links.new(t.outputs[0], n.inputs["Color"])
    nt.links.new(n.outputs[0], nt.nodes["Principled BSDF"].inputs["Normal"])
    m.use_backface_culling = True
    m["noao"] = True
    m["flat"] = [0.60, 0.585, 0.55]
    return m


def inner_first(ob, axis):
    """See-through faces are drawn in the order they are stored: the inside of the wall before the outside, or the far wall covers the near one."""
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.normal_update()
    for f in bm.faces:
        f.index = int(f.normal[axis] > 0.02) * len(bm.faces) + f.index
    bm.faces.sort()
    bm.to_mesh(ob.data)
    bm.free()


def lay(obs, region):
    import pipeline as pl
    from machines.g3aio import form as f

    axis = 1 if region == "lid" else 2
    for ob in obs:
        inner_first(ob, 2 if region == "lid" else 1)
        uv = pl.layer(ob.data, "art").data
        for lp in ob.data.loops:
            co = ob.data.vertices[lp.vertex_index].co
            if region == "lid":
                y = min(max(co.y, 0.5), 447.0)
                u, v = pixel(
                    region, f.girth(max(-1, min(1, co.x / f.lid_side(y))) * f.lid_side(y) * 0.9999, y), f.way(y)
                )
            else:
                u, v = pixel(region, co.x, co[axis])
            uv[lp.index].uv = (u / SIZE[0], 1 - v / SIZE[1])
    return obs
