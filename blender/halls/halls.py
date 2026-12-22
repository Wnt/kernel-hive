"""The three candidate halls. Each function fills a Kit and returns how to show it.

museum  the reference museum: an aula with one daylit room per era
spiral  one ramp winding up a round tower at night, lit by the screens
house   a doll's house: every era's room open towards the visitor at once
"""

import math

import numpy as np

ERA = ["#c8641f", "#a83232", "#2f6d9c", "#2b7a68", "#5d5a92", "#3d6f9e", "#8c5a2f", "#44494f"]
POSTERS = ["microdealer-1982", "commodore-1984", "terminal-1978",
           "business-pc-1985", "workstation-1991", "portable-1987"]


def rgb(hexa):
    c = np.array([int(hexa[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    return tuple(np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4))


def shared(kit):
    kit.material("beech", "#d9a565", "room/desk-albedo.jpg", 1.4)
    kit.material("whitetop", "#dcdad4")
    kit.material("steel", "#a9adb2")
    kit.material("dark", "#25272b")
    kit.material("trim", "#efece4")
    kit.material("oak", "#a8743c", "room/desk-albedo.jpg", 1.2)
    kit.material("leaf", "#4f7a3a")
    kit.material("pot", "#a4552f")
    for name in POSTERS:
        kit.material(f"poster-{name}", tex=f"dressing/{name}.jpg")


def framed(kit, poster, x, y, z, w=0.62, h=0.82, frame="dark"):
    """On a wall facing +z."""
    kit.box(frame, x, y - h / 2 - 0.025, z + 0.011, w + 0.05, h + 0.05, 0.022, skip="s", big=False)
    kit.wall(f"poster-{poster}", x - w / 2, x + w / 2, y - h / 2, y + h / 2, z + 0.0235, fit=True)


# ---------------------------------------------------------------------------
#  A: the museum
# ---------------------------------------------------------------------------
ROOM_W, ROOM_H, AULA_W, AULA_FRONT, WALL = 8.6, 2.8, 7.4, 4.2, 0.12
CORE, DOOR, DOOR_H = 1.42, 3.3, 2.25


def ceiling_with_lamps(kit, x0, x1, z0, z1, watts, pitch=2.4):
    """Suspended ceiling, recessed lamps in a grid."""
    nx = max(1, round((x1 - x0) / pitch))
    nz = max(1, round((z0 - z1) / pitch))
    kit.ceiling("ceiling", x0, x1, z0, z1, ROOM_H)
    for i in range(nx):
        for j in range(nz):
            x = x0 + (i + 0.5) * (x1 - x0) / nx
            z = z0 - (j + 0.5) * (z0 - z1) / nz
            kit.box("trim", x, ROOM_H - 0.012, z, 1.26, 0.012, 0.66, skip="t", big=False)
            kit.quad("lamp", (x - 0.59, ROOM_H - 0.014, z - 0.29), (x + 0.59, ROOM_H - 0.014, z - 0.29),
                     (x + 0.59, ROOM_H - 0.014, z + 0.29), (x - 0.59, ROOM_H - 0.014, z + 0.29))
            kit.area(x, ROOM_H - 0.02, z, (0, -1, 0), 1.18, 0.58, watts)


def window(kit, x, y, w, h, z, watts):
    """In a wall facing +z; bright street behind it."""
    kit.wall("street", x - w / 2, x + w / 2, y, y + h, z + 0.006, fit=True)
    for bx, bw in ((x - w / 2, 0.07), (x + w / 2, 0.07), (x, 0.05)):
        kit.box("trim", bx, y - 0.03, z + 0.035, bw, h + 0.06, 0.07, skip="s", big=False)
    for by, bh in ((y - 0.04, 0.07), (y + h - 0.03, 0.07), (y + h * 0.7, 0.045)):
        kit.box("trim", x, by, z + 0.035, w + 0.07, bh, 0.07, skip="s", big=False)
    kit.box("trim", x, y - 0.075, z + 0.12, w + 0.24, 0.035, 0.24, big=False)
    kit.area(x, y + h / 2, z + 0.09, (0, -0.25, 1), w, h, watts, (0.82, 0.92, 1.0))


def shelf_wall(kit, rng, bays, z):
    """Pine shelves full of boxed software and retail cartons, facing +z."""
    pitch, depth = 0.98, 0.42
    levels = (0.1, 0.55, 1.0, 1.46, 1.92)
    for bay in range(bays + 1):
        x = (bay - bays / 2) * pitch
        for dz in (0.03, depth - 0.03):
            kit.box("honey", x, 0, z + dz, 0.045, 2.0, 0.045, big=False)
    for bay in range(bays):
        x = (bay - (bays - 1) / 2) * pitch
        for level in levels:
            kit.box("honey", x, level, z + depth / 2, pitch - 0.05, 0.025, depth, big=True, skip="sew")
            left = x - pitch / 2 + 0.05
            roof = 0.4 if level < 1.9 else 0.42
            while True:
                kind = rng.random()
                w, h, d = ((rng.uniform(0.3, 0.42), rng.uniform(0.2, 0.34), 0.34) if kind < 0.5 else
                           (rng.uniform(0.05, 0.08), rng.uniform(0.24, 0.31), 0.2) if kind < 0.85 else
                           (rng.uniform(0.16, 0.24), rng.uniform(0.16, 0.3), 0.26))
                if left + w > x + pitch / 2 - 0.04:
                    break
                color = f"carton{rng.integers(0, 10)}"
                kit.box(color, left + w / 2, level + 0.026, z + 0.05 + d / 2 + rng.uniform(0, 0.04),
                        w, min(h, roof - 0.03), d, skip="sb", big=False)
                if kind < 0.5:
                    face = POSTERS[rng.integers(0, 6)]
                    s = min(h, roof - 0.03)
                    zz = z + 0.05 + d + 0.0415
                    kit.mesh(f"poster-{face}",
                             [(left + 0.03, level + 0.05, zz), (left + w - 0.03, level + 0.05, zz),
                              (left + w - 0.03, level + s, zz), (left + 0.03, level + s, zz)],
                             [(0, 1, 2, 3)], uv=[(0.05, 0.35), (0.95, 0.35), (0.95, 0.9), (0.05, 0.9)])
                left += w + rng.uniform(0.012, 0.05)


def museum(kit, layout):
    plan = layout["museum"]
    shared(kit)
    kit.material("carpet", "#4d5a6a", "room/carpet-albedo.jpg", 1.6)
    kit.material("tile", "#c6c4be", "room/tile-albedo.jpg", 1.5)
    kit.material("pine", "#e39a50", "room/pine-albedo.jpg", 1.15)
    kit.material("plaster", "#f1eee7", "room/plaster-albedo.jpg", 1.8)
    kit.material("ceiling", "#e4e5e3", "generated:ceiling", 1.2)
    kit.material("lamp", "#fffaf0", emit=5.0, )
    kit.material("street", "#ffffff", "generated:street", emit=2.6)
    kit.material("floral", tex="dressing/wallpaper-orange-floral.jpg", metres=1.2)
    kit.material("stripes", "#ffffff", "generated:stripes", 1.0)
    kit.material("honey", "#d2914a", "room/desk-albedo.jpg", 1.0)
    kit.material("frameoak", "#9a6632")
    kit.material("plinth", "#f4f2ec")
    chairs = [kit.material(f"chair{i}", c) for i, c in
              enumerate(("#d9752b", "#b5202a", "#3d4d63", "#c98f4e", "#c03328"))]
    for i, c in enumerate(("#c9a26d", "#b9853f", "#2f5da8", "#c23b32", "#e8e4d8",
                           "#3a3d44", "#e0a52d", "#2f7f77", "#7d4c91", "#d8d2c0")):
        kit.material(f"carton{i}", c)
    signs = []
    half, length = AULA_W / 2, plan["length"]

    # The aula.
    kit.floor("tile", -half, half, AULA_FRONT, -length)
    ceiling_with_lamps(kit, -half, half, AULA_FRONT, -length, 26)
    with kit.at(0, 0, -length):
        kit.wall("pine", -half, half, 0, ROOM_H)
        shelf_wall(kit, np.random.default_rng(3), 6, 0)
    with kit.at(0, 0, AULA_FRONT, math.pi):
        kit.wall("plaster", -half, half, 0, ROOM_H)
        window(kit, -2.1, 0.35, 2.4, 2.05, 0, 120)
        window(kit, 2.1, 0.35, 2.4, 2.05, 0, 120)
    for side in (-1, 1):
        with kit.at(side * half, 0, AULA_FRONT / 2, -side * math.pi / 2):
            kit.wall("pine", -AULA_FRONT / 2, AULA_FRONT / 2, 0, ROOM_H)
            if side < 0:
                framed(kit, POSTERS[0], -0.95, 1.65, 0, 0.72, 0.95)
                framed(kit, POSTERS[2], 0.85, 1.65, 0, 0.72, 0.95)
        with kit.at(side * (half - 0.45), 0, AULA_FRONT - 0.5):
            kit.plant("pot", "leaf", 1.5, 5 + side)
    signs.append({"text": "Kernel Hive", "style": "board", "pos": [half - 0.06, 1.75, AULA_FRONT / 2],
                  "rotY": -math.pi / 2, "size": [2.1, 0.7]})
    pitch = ROOM_W + WALL
    for bay in range(5):
        for side in (-1, 1):
            kit.box("plaster", side * half, 0, -bay * pitch, 0.3, ROOM_H, 0.3, skip="tb")
    for machine in plan["machines"]:
        if machine["room"] is None:
            x, _, z = machine["pos"]
            kit.box("plinth", x, 0.06, z, 1.42, 0.62, 0.82, skip="b")
            kit.box("dark", x, 0, z, 1.3, 0.06, 0.7, skip="tb", big=False)
            kit.box("beech", x, 0.68, z, 1.5, 0.04, 0.9)

    for room in plan["rooms"]:
        rng = np.random.default_rng(100 + room["index"])
        depth = room["depth"]
        x, _, z = room["origin"]
        with kit.at(x, 0, z, room["rotY"]):
            w = ROOM_W / 2
            kit.floor("carpet", -w, w, 0, -depth)
            ceiling_with_lamps(kit, -w, w, 0, -depth, 24)
            # Doorway wall: solid middle, an opening either side.
            for face, turn in ((WALL / 2, 0), (-WALL / 2, math.pi)):
                with kit.at(0, 0, face, turn):
                    kit.wall("plaster", -CORE, CORE, 0, ROOM_H)
                    for s in (-1, 1):
                        a, b = sorted((s * DOOR, s * w))
                        kit.wall("plaster", a, b, 0, ROOM_H)
                        a, b = sorted((s * CORE, s * DOOR))
                        kit.wall("plaster", a, b, DOOR_H, ROOM_H)
                    kit.box("trim", 0, 0, 0.008, CORE * 2, 0.09, 0.016, skip="sb", big=False)
            for s in (-1, 1):
                kit.box("frameoak", s * CORE, 0, 0, 0.05, DOOR_H, 0.17, skip="b", big=False)
                kit.box("frameoak", s * DOOR, 0, 0, 0.05, DOOR_H, 0.17, skip="b", big=False)
                kit.box("frameoak", s * (CORE + DOOR) / 2, DOOR_H, 0, DOOR - CORE + 0.05, 0.05, 0.17, big=False)
            signs.append({"text": room["label"], "style": "board-era", "color": ERA[room["index"]],
                          "sub": f"{sum(d['key'] is not None for d in room['desks'])} machines",
                          "pos": kit.place([(0, 1.6, WALL / 2 + 0.03)])[0].tolist(),
                          "rotY": room["rotY"], "size": [1.9, 1.42]})
            kit.box("dark", 0, 1.6 - 0.735, WALL / 2 + 0.012, 1.96, 1.47, 0.024, skip="s", big=False)
            # Far wall: two windows and the shelves between them.
            with kit.at(0, 0, -depth):
                kit.wall("plaster", -w, w, 0, ROOM_H)
                for s in (-1, 1):
                    window(kit, s * 2.85, 0.97, 2.0, 1.5, 0, 75)
                shelf_wall(kit, rng, 3, 0)
            # Long walls.
            with kit.at(w, 0, -depth / 2, -math.pi / 2):
                kit.wall("pine", -depth / 2, depth / 2, 0, ROOM_H)
                kit.box("frameoak", 0, 0, 0.008, depth, 0.09, 0.016, skip="sb", big=False)
                count = max(2, int(depth / 2.3))
                for i in range(count):
                    px = (i + 0.5 - count / 2) * depth / count + rng.uniform(-0.2, 0.2)
                    framed(kit, POSTERS[(i * 5 + room["index"]) % 6], px, 1.85, 0)
            with kit.at(-w, 0, -depth / 2, math.pi / 2):
                patch = 2.2
                middle = depth * 0.12
                kit.wall("plaster", -depth / 2, middle - patch / 2, 0, ROOM_H)
                kit.wall("plaster", middle + patch / 2, depth / 2, 0, ROOM_H)
                kit.wall("floral" if room["index"] % 2 == 0 else "stripes",
                         middle - patch / 2, middle + patch / 2, 0, ROOM_H)
                kit.box("trim", 0, 0, 0.008, depth, 0.09, 0.016, skip="sb", big=False)
                framed(kit, POSTERS[(room["index"] + 3) % 6], middle, 1.85, 0)
                framed(kit, POSTERS[(room["index"] + 1) % 6], -depth * 0.3, 1.85, 0)
            for desk in room["desks"]:
                if desk["key"] is None and desk["line"] in ("pine", "plaster"):
                    continue
                dx, _, dz = desk["local"]
                top = {"plaster": "whitetop"}.get(desk["line"], "beech")
                with kit.at(dx, 0, dz, desk["rotY"]):
                    kit.desk(top, "steel")
                    if desk["key"] and rng.random() < 0.74:
                        kind = int(room["index"] % 3 == 2)
                        colour = chairs[(room["index"] + (desk["line"] in ("pine", "islandLeft"))) % 5]
                        with kit.at(rng.uniform(-0.2, 0.2), 0, 0.62 + rng.uniform(0, 0.14), rng.uniform(-0.35, 0.35)):
                            kit.chair(colour, "steel", kind)
    return {"sky": (0, 0, 0), "screens": 0.9, "cards": True, "range": 6.0, "exposure": 1.0,
            "background": "#d9dcdc", "signs": signs}


# ---------------------------------------------------------------------------
#  B: the spiral
# ---------------------------------------------------------------------------
def spiral(kit, layout):
    plan = layout["spiral"]
    shared(kit)
    rise, wall, inner, end = plan["rise"], plan["wall"], plan["inner"], plan["end"]
    kit.material("ramp", "#a98a68", "room/desk-albedo.jpg", 1.6)
    kit.material("shell", "#4c608a", "room/plaster-albedo.jpg", 2.0)
    kit.material("under", "#7d8ba6")
    kit.material("parapet", "#c2a98a")
    kit.material("rail", "#c08a4c", "room/desk-albedo.jpg", 1.2)
    kit.material("pedestal", "#a7a3a0")
    kit.material("stone", "#a79c8c", "room/tile-albedo.jpg", 1.8)
    kit.material("cove", "#ffb46a", emit=2.6, bake=9.0)
    kit.material("globe", "#ffd6a0", emit=3.2, bake=0.0)
    kit.material("night", "#1c3566", emit=0.9, bake=16.0)
    kit.material("rib", "#1b2230")
    signs = []

    def at(angle, r, y=0.0):
        return (math.sin(angle) * r, angle / math.tau * rise + y, -math.cos(angle) * r)

    slab = 0.28
    roof = end / math.tau * rise + rise + 0.4
    last = end + 0.55
    middle = (0, roof / 2, 0)

    def band(material, a0, a1, r0, y0, r1, y1, front):
        """Between two lines that follow the ramp (y may be a function of angle)."""
        turns = np.linspace(a0, a1, max(2, int(math.ceil((a1 - a0) / 0.07)) + 1))
        row = lambda r, y: [at(t, r, y(t) if callable(y) else y) for t in turns]  # noqa: E731
        kit.strip(material, row(r0, y0), row(r1, y1), front)

    pieces = int(math.ceil(last / 0.9))
    for i in range(pieces):
        a, b = i * last / pieces, (i + 1) * last / pieces
        half = (a + b) / 2
        outside = at(half, 40)
        grounded = b <= math.tau + 0.4
        under = (lambda t: -min(slab, at(t, 0)[1])) if grounded else -slab
        band("ramp", a, b, inner + 0.12, 0, wall, 0, "up")
        if not grounded:
            band("under", a, b, inner, -slab, wall, -slab, "down")
        if grounded:  # the first turn stands on the ground
            under = lambda t: -at(t, 0)[1]  # noqa: E731
        band("parapet", a, b, inner, under, inner, 0.92, (0, at(half, 0)[1], 0))
        band("parapet", a, b, inner + 0.12, 0, inner + 0.12, 0.92, outside)
        band("rail", a, b, inner - 0.04, 0.96, inner + 0.17, 0.96, "up")
        band("rail", a, b, inner - 0.04, 0.9, inner - 0.04, 0.96, (0, at(half, 0)[1], 0))
        band("rail", a, b, inner + 0.17, 0.9, inner + 0.17, 0.96, outside)
        top = (lambda t: roof - at(t, 0)[1]) if b + math.tau > last else rise - slab
        band("shell", a, b, wall, 0, wall, top, middle)
        # A warm line of light where wall meets ceiling, behind a lip.
        band("cove", a, b, wall - 0.03, 2.76, wall - 0.03, 2.8, middle)
        band("rib", a, b, wall - 0.1, 2.7, wall - 0.1, 2.77, middle)
    for t in np.arange(0.1, last, 0.21):  # foot lights along the parapet
        kit.mesh("cove", [at(t - 0.02, inner + 0.125, 0.12), at(t + 0.02, inner + 0.125, 0.12),
                          at(t + 0.02, inner + 0.125, 0.16), at(t - 0.02, inner + 0.125, 0.16)], [(0, 1, 2, 3)], uv="flat")
    # The two raw ends of the ramp.
    kit.quad("parapet", at(last, inner, -slab), at(last, wall, -slab), at(last, wall, 0.92), at(last, inner, 0.92))
    kit.quad("shell", at(last, wall, -slab), at(last, inner, -slab), at(last, inner, 0.92), at(last, wall, 0.92))
    # Ground floor and night sky.
    sides = 48
    for i in range(sides):
        a, b = i * math.tau / sides, (i + 1) * math.tau / sides
        ring = lambda r, t, y: (math.sin(t) * r, y, -math.cos(t) * r)  # noqa: E731
        for r0, r1 in ((0.0001, 2.4), (2.4, 4.6), (4.6, inner)):
            kit.strip("stone", [ring(r0, a, 0), ring(r1, a, 0)], [ring(r0, b, 0), ring(r1, b, 0)], "up")
        for (r0, y0), (r1, y1) in (((wall, roof), (6.8, roof + 2.2)), ((6.8, roof + 2.2), (0.01, roof + 3.2))):
            kit.mesh("night", [ring(r0, a, y0), ring(r0, b, y0), ring(r1, b, y1), ring(r1, a, y1)], [(0, 1, 2, 3)], uv="flat")
        if i % 3 == 0:
            kit.tube("rib", ring(wall, a, roof), ring(6.8, a, roof + 2.15), 0.07, 6)
            kit.tube("rib", ring(6.8, a, roof + 2.15), ring(0.3, a, roof + 3.1), 0.05, 6)
        kit.tube("rib", ring(6.8, a, roof + 2.15), ring(6.8, b, roof + 2.15), 0.06, 6)
        kit.tube("rib", ring(wall, a, roof), ring(wall, b, roof), 0.12, 6)
    # A round bench under a cloud of lamps that hangs through all the floors.
    for i in range(24):
        a, b = i * math.tau / 24, (i + 1) * math.tau / 24
        ring = lambda r, t, y: (math.sin(t) * r, y, -math.cos(t) * r)  # noqa: E731
        kit.strip("rail", [ring(1.5, a, 0.44), ring(1.5, b, 0.44)], [ring(2.1, a, 0.44), ring(2.1, b, 0.44)], "up")
        kit.strip("parapet", [ring(2.02, a, 0), ring(2.02, b, 0)], [ring(2.02, a, 0.44), ring(2.02, b, 0.44)], ring(9, a, 0.2))
        kit.strip("parapet", [ring(1.58, a, 0), ring(1.58, b, 0)], [ring(1.58, a, 0.44), ring(1.58, b, 0.44)], (0, 0.2, 0))
    rng = np.random.default_rng(11)
    lamps = 46
    for i in range(lamps):
        t = i / (lamps - 1)
        a = i * 2.39996
        r = 0.35 + 1.75 * math.sqrt(rng.random())
        y = 2.3 + t * (roof - 3.4)
        size = rng.uniform(0.085, 0.17)
        x, z = math.sin(a) * r, math.cos(a) * r
        kit.ball("globe", x, y, z, size, 7, 12)
        kit.tube("rib", (x, y + size, z), (x, roof + 2.9, z), 0.006, 3)
        kit.point(x, y, z, size, 130 * (size / 0.12) ** 2, (1, 0.72, 0.42))
    # One plinth per machine, its top level although the ramp climbs.
    for machine in plan["machines"]:
        x, y, z = machine["pos"]
        with kit.at(x, y, z, machine["rotY"]):
            kit.box("pedestal", 0, -0.12, -0.02, 1.26, 0.8, 0.86, skip="b")
            kit.box("beech", 0, 0.68, -0.02, 1.34, 0.04, 0.94)
            # Its own lamp, from in front and above.
            kit.area(0, 2.62, 0.75, (0, -1, -0.42), 0.5, 0.2, 17, (1, 0.84, 0.64))
            kit.box("dark", 0, -0.14, 0.0, 1.2, 0.2, 0.86, skip="tb", big=False)
    for era in plan["eras"]:
        a = era["angle"] + 0.1
        x, y, z = at(a, wall - 0.06, 1.62)
        color = ["#ff9d4d", "#ff6b57", "#5cb8ff", "#46e0ba", "#a99bff", "#63c1ff", "#ffc46b", "#ff7fb0"][era["room"]]
        signs.append({"text": era["label"], "style": "neon", "color": color,
                      "pos": [x, y, z], "rotY": -a, "size": [2.5, 0.9]})
        with kit.at(x, y, z, -a):
            kit.glow.append((kit.place([(-0.9, -0.2, 0.05), (0.9, -0.2, 0.05), (0.9, 0.2, 0.05), (-0.9, 0.2, 0.05)]),
                             rgb(color), 2.2))
    return {"sky": (0, 0, 0), "screens": 3.4, "cards": True, "range": 5.0, "exposure": 1.25,
            "background": "#0a1226", "signs": signs, "view": {"roof": roof}}


# ---------------------------------------------------------------------------
#  C: the doll's house
# ---------------------------------------------------------------------------
STYLE = [  # wall, floor, table, seat, lamp, accent
    ("floral", "check", "whitetop", "#d9752b", "#ff9a4a"),
    ("pinewall", "shag", "beech", "#7a4a26", "#ffc27a"),
    ("stripes", "rose", "whitetop", "#2f9aa0", "#ffd9a8"),
    ("grey", "bluecarpet", "greytop", "#3d4d63", "#f2f4ff"),
    ("teal", "wood", "beech", "#caa23a", "#ffe0b0"),
    ("silver", "white", "glass", "#e06b2a", "#e8f1ff"),
    ("concrete", "ply", "oak", "#22252a", "#ffd0a0"),
    ("indigo", "slate", "dark", "#6a5cff", "#b49bff"),
]


def house(kit, layout):
    plan = layout["house"]
    shared(kit)
    w, h, d, t, slab = plan["w"], plan["h"], plan["d"], plan["wall"], plan["slab"]
    kit.material("floral", tex="dressing/wallpaper-orange-floral.jpg", metres=1.3)
    kit.material("pinewall", "#d98f4a", "room/pine-albedo.jpg", 1.15)
    kit.material("stripes", "#ffe9ee", "generated:stripes", 1.0)
    kit.material("grey", "#c3c7c6", "room/plaster-albedo.jpg", 1.8)
    kit.material("teal", "#3f8b86", "room/plaster-albedo.jpg", 1.8)
    kit.material("silver", "#dfe5ea", "room/plaster-albedo.jpg", 1.8)
    kit.material("concrete", "#a9a59d", "room/tile-albedo.jpg", 2.4)
    kit.material("indigo", "#4d5286", "room/plaster-albedo.jpg", 1.8)
    kit.material("check", "#ffffff", "generated:check", 0.8)
    kit.material("shag", "#a9622f", "room/carpet-albedo.jpg", 1.2)
    kit.material("rose", "#c98f94", "room/carpet-albedo.jpg", 1.4)
    kit.material("bluecarpet", "#5b6b7e", "room/carpet-albedo.jpg", 1.6)
    kit.material("wood", "#b07a43", "room/desk-albedo.jpg", 1.4)
    kit.material("white", "#e4e6e6", "room/tile-albedo.jpg", 1.2)
    kit.material("ply", "#d8b27c", "room/desk-albedo.jpg", 1.6)
    kit.material("slate", "#3c414b", "room/tile-albedo.jpg", 1.5)
    kit.material("greytop", "#c9c8c0")
    kit.material("glass", "#c4d6dc")
    kit.material("inside", "#efe9dc")
    kit.material("cut", "#f4efe4")
    kit.material("brick", "#a65440", "generated:brick", 1.0)
    kit.material("roof", "#5a3b33", "generated:brick", 1.6)
    kit.material("grass", "#7da552", "room/carpet-albedo.jpg", 2.0)
    kit.material("path", "#d5ccb8", "room/tile-albedo.jpg", 1.4)
    kit.material("door", "#2b7a68")
    kit.material("honey", "#d2914a", "room/desk-albedo.jpg", 1.0)
    for i, c in enumerate(("#c9a26d", "#b9853f", "#2f5da8", "#c23b32", "#e8e4d8",
                           "#3a3d44", "#e0a52d", "#2f7f77", "#7d4c91", "#d8d2c0")):
        kit.material(f"carton{i}", c)
    signs = []
    outer = 1.5 * w + 2 * t
    top = 3 * h + 2 * slab

    def lamp(name, color, x, y, z, watts, r=0.17, drop=None):
        kit.material(name, color, emit=4.0)
        kit.ball(name, x, y, z, r, 7, 16, 0.55)
        kit.tube("dark", (x, y + r * 0.7, z), (x, drop, z), 0.008, 4)
        kit.point(x, y, z, r, watts, rgb(color))

    # Structure: cells, floors, party walls. Cut edges are cream, like a model.
    for column in range(3):
        for storey in range(3):
            index = storey * 3 + column - 1
            x, y = (column - 1) * (w + t), storey * (h + slab)
            with kit.at(x, y, 0):
                style = STYLE[index] if index >= 0 else ("inside", "path", "oak", "#a83232", "#ffd9a0")
                kit.wall(style[0], -w / 2, w / 2, 0, h, -d)
                kit.floor(style[1], -w / 2, w / 2, 0, -d)
                kit.ceiling("inside", -w / 2, w / 2, 0, -d, h)
                side = style[0] if style[0] not in ("floral", "stripes") else "inside"
                with kit.at(-w / 2, 0, -d / 2, math.pi / 2):
                    kit.wall(side, -d / 2, d / 2, 0, h)
                with kit.at(w / 2, 0, -d / 2, -math.pi / 2):
                    kit.wall(side, -d / 2, d / 2, 0, h)
                if index < 0:
                    continue
                room = plan["rooms"][index]
                rng = np.random.default_rng(40 + index)
                rows = room["rows"]
                for k, row in enumerate(rows):
                    front = row["z"] + 0.95
                    if row["lift"]:  # a step up for every row behind the first
                        back = -d
                        kit.box(style[1], 0, row["lift"] - 0.5, (front + back) / 2, w, 0.5, front - back, skip="bsew")
                        kit.box("cut", 0, row["lift"] - 0.03, front, w, 0.03, 0.03, skip="b", big=False)
                    n = row["count"]
                    pitch = min(1.45, (w - 0.5) / n)
                    with kit.at(0, row["lift"], row["z"]):
                        kit.box(style[2], 0, 0.685, 0, n * pitch, 0.035, 0.76)
                        for s in (-1, 1):
                            kit.box("steel", s * (n * pitch / 2 - 0.03), 0, 0, 0.04, 0.685, 0.6, skip="tb", big=False)
                        for j in range(1, n, 2):
                            kit.box("steel", (j - n / 2) * pitch, 0, -0.2, 0.04, 0.685, 0.06, skip="tb", big=False)
                    # A few stools, low enough not to hide the row behind.
                    kit.material(f"seat{index}", style[3])
                    for j in range(n):
                        if rng.random() < 0.4:
                            with kit.at((j - (n - 1) / 2) * pitch + rng.uniform(-0.2, 0.2), row["lift"], row["z"] + 0.66):
                                kit.slab(f"seat{index}", 0.34, 0.05, 0.34, 0.16, 0.015, y=0.4)
                                for a in (0.5, 2.6, 4.7):
                                    kit.tube("steel", (math.cos(a) * 0.1, 0.4, math.sin(a) * 0.1),
                                             (math.cos(a) * 0.17, 0, math.sin(a) * 0.17), 0.011, 5)
                for px in (-2.45, 0, 2.45):
                    lamp(f"lamp{index}", style[4], px, h - 0.24, -0.95, 105, r=0.2, drop=h)
                    kit.area(px, h - 0.06, -0.7, (0, -1, -0.35), 1.8, 0.3, 48, rgb(style[4]))
                wall_y = 2.98
                for px, pick in ((-3.1, index), (3.1, index + 2)):
                    framed(kit, POSTERS[pick % 6], px, wall_y - 0.05, -d, 0.66, 0.86)
                color = ["#c8511f", "#8a4a1c", "#c04a72", "#33557f", "#f2d27a", "#e06b2a", "#2b2d31", "#c3b8ff"][index]
                signs.append({"text": room["label"], "style": "paint", "color": color,
                              "pos": [x, y + wall_y, -d + 0.02], "rotY": 0, "size": [3.9, 1.0]})
                if index == 7:  # today: light strips along the ceiling
                    kit.material("strip", "#7f6bff", emit=6.0)
                    kit.box("strip", 0, h - 0.05, -d + 0.04, w - 0.2, 0.03, 0.03, big=False)
                    kit.area(0, h - 0.1, -d + 0.1, (0, -1, 0.2), w - 0.3, 0.06, 60, (0.4, 0.3, 1))
                if index in (1, 4, 6):
                    with kit.at(w / 2 - 0.4, 0, -0.42):
                        kit.plant("pot", "leaf", 1.25, index)
    # The entrance hall, bottom left.
    with kit.at(-(w + t), 0, 0):
        kit.box("door", -1.9, 0, -d + 0.05, 1.15, 2.25, 0.08, skip="sb")
        kit.box("trim", -1.9, 2.25, -d + 0.05, 1.35, 0.1, 0.12, big=False)
        for s in (-1, 1):
            kit.box("trim", -1.9 + s * 0.63, 0, -d + 0.05, 0.1, 2.25, 0.12, skip="b", big=False)
        kit.ball("steel", -1.45, 1.05, -d + 0.13, 0.035, 5, 8)
        # Reception desk and stairs up to the next floor.
        kit.box("honey", 0.2, 0, -2.2, 2.2, 1.0, 0.7, skip="b")
        kit.box("whitetop", 0.2, 1.0, -2.2, 2.4, 0.05, 0.85)
        for i in range(12):
            kit.box("ply", 2.0 + i * 0.155, 0, -d + 0.75, 0.155, 0.3 * (i + 1), 1.2, skip="bs")
        shelf_z = -d
        with kit.at(0.2, 0, 0):
            shelf_wall(kit, np.random.default_rng(8), 2, shelf_z)
        with kit.at(-3.2, 0, -1.0):
            kit.plant("pot", "leaf", 1.6, 3)
        kit.slab("carton3", 1.9, 0.38, 0.75, 0.1, 0.03, x=-1.9, z=-1.2)
        kit.slab("carton3", 1.9, 0.5, 0.2, 0.08, 0.03, y=0.3, x=-1.9, z=-1.5)
        framed(kit, POSTERS[1], -3.2, 1.9, -d, 0.72, 0.95)
        for px in (-1.9, 1.4):
            lamp("lampE", "#ffd9a0", px, h - 0.24, -0.95, 120, r=0.2, drop=h)
            kit.area(px, h - 0.06, -0.7, (0, -1, -0.35), 1.8, 0.3, 45, (1, 0.85, 0.65))
        signs.append({"text": "Kernel Hive", "style": "paint", "color": "#a83232",
                      "pos": [-(w + t) + 0.1, 3.05, -d + 0.02], "rotY": 0, "size": [3.9, 1.0]})
    # Cut faces of slabs and walls.
    for storey in range(4):
        y = storey * (h + slab) - slab
        kit.box("cut", 0, y, -d / 2, outer * 2, slab, d, skip="s" + ("t" if storey < 3 else "") + ("b" if storey else ""))
    for k in range(4):
        x = (k - 1.5) * (w + t)
        x += {0: t / 2 - t, 3: t / 2}.get(k, 0) if k in (0, 3) else 0
        kit.wall("cut", x - t / 2, x + t / 2, 0, top, 0.001)
    # Brick ends and back are seen from the side only.
    with kit.at(-outer, 0, -d / 2, -math.pi / 2):
        kit.wall("brick", -d / 2, d / 2, -slab, top + slab)
    with kit.at(outer, 0, -d / 2, math.pi / 2):
        kit.wall("brick", -d / 2, d / 2, -slab, top + slab)
    # Low gable roof, chimney, aerial.
    ridge = top + slab + 2.5
    eave = top + slab
    lip = 0.45
    kit.quad("roof", (-outer - lip, eave, 0.3), (0, ridge, 0.3), (0, ridge, -d - 0.3), (-outer - lip, eave, -d - 0.3))
    kit.quad("roof", (0, ridge, 0.3), (outer + lip, eave, 0.3), (outer + lip, eave, -d - 0.3), (0, ridge, -d - 0.3))
    kit.quad("brick", (-outer, eave, 0), (outer, eave, 0), (0.01, ridge - 0.12, 0), (-0.01, ridge - 0.12, 0))
    for s in (-1, 1):
        kit.mesh("trim", [(s * (outer + lip), eave - 0.02, 0.32), (0, ridge - 0.02, 0.32), (0, ridge + 0.16, 0.32), (s * (outer + lip), eave + 0.16, 0.32)],
                 [(0, 1, 2, 3) if s < 0 else (1, 0, 3, 2)], uv="flat")
    kit.box("brick", 6.2, eave + 0.7, -2.4, 0.9, 1.9, 0.9, skip="b")
    kit.tube("steel", (-5.5, eave + 1.0, -1.5), (-5.5, eave + 3.4, -1.5), 0.03, 6)
    for k in range(5):
        kit.tube("steel", (-6.2 + k * 0.08, eave + 2.3 + k * 0.24, -1.5), (-4.8 - k * 0.08, eave + 2.3 + k * 0.24, -1.5), 0.016, 5)
    # Garden.
    kit.floor("grass", -34, 34, 16, -20, -slab)
    kit.floor("path", -(w + t) - 0.9, -(w + t) + 0.9, 16, 0, -slab + 0.01)
    rng = np.random.default_rng(2)
    for x in (-19, -16.6, 16.4, 19.3, 22):
        z = rng.uniform(-6, -1)
        kit.tube("oak", (x, -slab, z), (x, 2.4, z), 0.18, 8, 0.1)
        for _ in range(7):
            kit.ball("leaf", x + rng.uniform(-1, 1), rng.uniform(2.4, 4.8), z + rng.uniform(-0.9, 0.9), rng.uniform(0.8, 1.35), 6, 10)
    kit.area(-24, 26, 30, (24, -20, -32), 6, 6, 26000, (1.0, 0.86, 0.68))
    return {"sky": (0.62, 0.74, 0.92), "screens": 1.6, "cards": False, "range": 6.0, "exposure": 0.95,
            "background": "#bcd3e6", "signs": signs}
