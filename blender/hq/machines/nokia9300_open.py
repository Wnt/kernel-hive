"""The Nokia 9300 opened, in the order it comes apart: battery cover, battery and cards; front cover; display shield and outer
display; wide screen; keyboard; the works out of the back cover; the works in pieces. Case, keys, sockets and hinge are the closed
machine's own objects (`openable.closed`), hollowed here. Works: nokia9300_works.py, nokia9300_inlid.py; places: nokia9300_inlay.py; pictures:
nokia9300_inart.py; sources: nokia9300.sources.md, "Inside".
The steel over the cards, its round holes and the ring round the microphone follow the manual's picture of the cover.
ESTIMATE: wall thicknesses, posts and pockets of the case, where the hinge side of the frame and of the keyboard ends."""

import math

import geo
import openable as op
import pipeline as pl
from commodore import swatch
from machines import nokia9300_inart as pictures
from machines import nokia9300_inlay as inl
from machines import nokia9300_inlid as inlid
from machines import nokia9300_layout as lay
from machines import nokia9300_works as works
from machines.nokia9300_body import GRID_X, GRID_Y, cuts, plate, turned

try:
    import bmesh
    import bpy
    from mathutils import Matrix, Vector
except ImportError:
    bmesh = bpy = Matrix = Vector = None


def open_art(a):
    return pictures.artwork(a)


def stem(o):
    return o.name.split(".")[0]


def take(obs, *names):
    """Remove the objects with these names from the list and return them."""
    out = [o for o in obs if stem(o) in names]
    obs[:] = [o for o in obs if o not in out]
    return out


def box(x0, x1, y0, y1, z0, z1):
    return geo.box("c", (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), None, 0)


def shell(inset, lo, hi, z0, z1):
    return plate("c", lay.ccw(works.outline(inset, lo, hi)), z0, z1, None)


def windows(ob, rects):
    """Take rectangles (x0, y0, x1, y1) out of a flat print."""
    for x0, y0, x1, y1 in rects:
        cuts(ob, (x0, x1), (y0, y1))
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    gone = [
        f
        for f in bm.faces
        if any(r[0] < f.calc_center_median().x < r[2] and r[1] < f.calc_center_median().y < r[3] for r in rects)
    ]
    bmesh.ops.delete(bm, geom=gone, context="FACES")
    bm.to_mesh(ob.data)
    bm.free()


# --- the closed machine, back in the frame of the shut phone --------------------------------------------------------


def shut_phone(a, arts):
    from machines import nokia9300 as phone

    kit = phone.build(a, arts)
    for im in bpy.data.images:
        if im.name in pictures.SMALLER:
            im.filepath = f"{a}/open_{im.name}"
            im.reload()
    for o in kit["groups"]["phone"]:  # the recesses under the foot rails are seen here
        o.name = o.name.removeprefix("fill_")
    kit["groups"]["screen"] = [kit.pop("glass")]
    c = op.closed(kit, "phone", "screen")
    back = Matrix.Translation((0, phone.TOE_Y, 0)) @ Matrix.Rotation(-math.radians(phone.LEAN), 4, "X")
    back = back @ Matrix.Translation((-phone.AT[0], -phone.AT[1] - phone.TOE_Y, -phone.AT[2] - phone.body.TOE))
    turn = (
        Matrix.Translation((0, 0, lay.PART))
        @ Matrix.Rotation(math.radians(phone.OPEN), 4, "X")
        @ Matrix.Translation((0, 0, -lay.PART))
    )
    for n, obs in c.items():
        for o in obs:
            o.data.transform((turn if n in ("panel_lid", "screen") else Matrix.Identity(4)) @ back)
    return phone, c


def stand(phone, parts, lid):
    if lid:
        phone.swing(parts)
    return phone.pose(parts)


# --- case -----------------------------------------------------------------------------------------------------------


def hollow_cover(cover, inner):
    room = cuts(shell(1.3, -99, 99, 14.0, 19.0), GRID_X, GRID_Y)
    for v in room.data.vertices:
        if v.co.z > 18:
            v.co.z = inlid.cover_height(v.co.x, v.co.y, 1.1)
    geo.cut(cover, [room], inner)
    geo.cut(cover, [works.hole(*lay.POWER, 2.55, 15, 30, 28)], inner)
    # the keys come up through real openings, with two thin bars between their columns
    for q in lay.phone_wells():
        geo.cut(cover, [plate("c", lay.inset(q, 0.03), 14, 20.6, None)], inner)
    geo.cut(cover, [plate("c", lay.inset(lay.ccw([lay.outer(*q) for q in lay.NAVPLATE]), 0.5), 14, 20.6, None)], inner)
    (cx, cy), side = lay.LCD
    e = side / 2 - 0.15
    geo.cut(cover, [box(cx - e, cx + e, cy - e, cy + e, 15, 30)], inner)


def nav_ring(ob, inner):
    """The plate round the scroll key is part of the cover: open its floor, and give it a back."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    floor = max(bm.faces, key=lambda f: len(f.verts))
    bmesh.ops.delete(bm, geom=[floor], context="FACES_ONLY")
    ob.data.materials.append(inner)
    back = bmesh.ops.duplicate(bm, geom=[*bm.verts, *bm.edges, *bm.faces])["geom"]
    faces = [f for f in back if isinstance(f, bmesh.types.BMFace)]
    for v in (v for v in back if isinstance(v, bmesh.types.BMVert)):
        v.co.z -= 0.12
    bmesh.ops.reverse_faces(bm, faces=faces)
    for f in faces:
        f.material_index = len(ob.data.materials) - 1
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def hollow_frame(frame, inner, edge):
    """Tray of the wide screen. Its hinge edge is sawn off: it stays with the hinge."""
    geo.cut(frame, [shell(1.4, -99, 99, 13.0, 30)], inner)
    x0, y0, x1, y1 = inlid.SCREEN_BOX
    geo.cut(frame, [box(x0 - 0.3, x1 + 0.3, y0 - 0.3, y1 + 0.3, 12.58, 20)], inner)
    for i in range(4):
        geo.cut(frame, [plate("c", lay.inset(lay.command_key(i), -0.22), 11, 14, None)], inner)
    return geo.part(frame, box(-56.0, 56.2, -3.75, 3, 10, 30), edge)


SIM_HOLE, MMC_HOLE = (-10.2, -36.6, 1.0, -27.8), (-44.4, -38.2, -28.7, -33.4)  # where the print is made anew
HOLE, SIDES = 0.95, 14
# steel plates over the cards, seen from inside: x0, x1, y0, y1, depth (the raised one is over the memory card)
PLATES = [(-22.6, 2.4, -44.7, -5.2, 3.8), (-49.6, -22.9, -45.4, -5.2, 3.86)]
# fields pressed into them: round the contacts of both cards, and the bed of the spring that holds the SIM card
PRESSED = [(-9.6, 1.3, -37.0, -28.2), (-45.4, -28.0, -40.6, -32.8), (-20.8, -0.9, -23.0, -10.4)]
DIMPLES = [
    *((-13.0 - 4.3 * i, -43.4) for i in range(8)),
    (-4.6, -7.4),
    (-7.6, -8.6),
    (-10.6, -7.4),
    (-16.0, -7.6),
    (-19.6, -7.6),
]
WINDOW = [
    (-28.9, -14.0),
    (-28.9, -15.2),
    (-30.6, -16.6),
    (-42.6, -16.6),
    (-44.3, -15.2),
    (-44.3, -14.0),
    (-42.6, -12.6),
    (-30.6, -12.6),
]


def sieve(w, like, area, rect, spots, name):
    """Steel seen from below, with a round hole for each spring: one cell round each hole.
    It borrows a plain part of the print `like`, which fills `area` of its picture."""
    z = like.data.vertices[0].co.z
    u0, v0, u1, v1 = area
    x0, y0, x1, y1 = rect
    across = sorted({round(q[0], 3) for q in spots}), sorted({round(q[1], 3) for q in spots})
    lines = [
        [lo, *((a + b) / 2 for a, b in zip(v, v[1:], strict=False)), hi]
        for v, lo, hi in zip(across, (x0, y0), (x1, y1), strict=True)
    ]
    k = w.kit()
    k.at()
    for i, cx in enumerate(across[0]):
        for j, cy in enumerate(across[1]):
            a, b, c, d = lines[0][i], lines[0][i + 1], lines[1][j], lines[1][j + 1]
            angles = {math.atan2(q - cy, p - cx) for p in (a, b) for q in (c, d)}
            angles |= {math.tau * n / SIDES - math.pi for n in range(SIDES)}
            rim, frame = [], []
            for t in sorted(angles):
                u, v = math.cos(t), math.sin(t)
                far = min(
                    ((b if u > 0 else a) - cx) / u if abs(u) > 1e-9 else 1e9,
                    ((d if v > 0 else c) - cy) / v if abs(v) > 1e-9 else 1e9,
                )
                rim.append((cx + u * HOLE, cy + v * HOLE, z))
                frame.append((cx + u * far, cy + v * far, z))
            m = len(rim)
            n = k._add(rim + frame)
            for e in range(m):
                f = (e + 1) % m
                q = [rim[e], rim[f], frame[f], frame[e]]
                grain = [(0.2 + 0.36 * (p[1] - y0) / (y1 - y0), 0.634 + 0.1 * (p[0] - x0) / (x1 - x0)) for p in q]
                uv = [(u0 + (u1 - u0) * s, v0 + (v1 - v0) * t) for s, t in grain]
                k.poly([n + e, n + f, n + m + f, n + m + e], uv)
    return k.make(name, like.data.materials[0])


def hollow_tray(tray, inner, steel):
    cut = [
        shell(1.45, -51.8, 99, 7.15, 13), shell(2.45, -59.6, -51.0, 7.15, 13),  # room of the shield
        shell(1.8, -51.8, 2.6, 3.9, 8), shell(2.45, -58.4, -51.0, 3.9, 8), box(-40, 3.9, -48.0, -2.9, 5.2, 8),  # and of the board
        plate("c", geo.rrect(lay.WELL[1] - lay.WELL[0], 41.2, 0.8, 2, sum(lay.WELL) / 2, -23.2), 5, 8, None),
        box(2.0, 4.2, -24.6, -10.0, 3.3, 8),  # battery springs
        shell(2.0, 46.1, 99, 2.7, 8),  # loudspeaker and antenna
        box(1.4, 47, -46.2, -44.7, 5.8, 8), box(1.4, 5.2, -46.2, -43.0, 4.5, 8),  # aerial lead
        box(-24.2, -1.8, -3.2, -1.3, 3.9, 13),  # lead through the hinge
        box(-63.4, -54.0, -40.0, -16.5, 6.2, 13),  # Pop-Port
        box(-62.4, -56.6, -15.0, -8.6, 2.55, 13),  # charging socket
        box(-58.4, -50.8, -14.5, -9.1, 3.85, 13),  # its rear half
        works.hole(*works.MIC, 4.0, 1.8, 8, 28),
        box(-9.0, -0.1, -48.0, -44.9, 3.1, 8),  # infrared module
        *(box(44.2, 45.8, y - 2.2, y + 2.2, 2.9, 8) for y in (-39.0, -21.9, -11.7)),  # slots for the tongues of the battery cover
    ]  # fmt: skip
    for c in cut:
        geo.cut(tray, [c], inner)
    for c in PLATES:
        geo.cut(tray, [box(*c, 8)], steel)
    for x0, x1, y0, y1 in PRESSED:
        geo.cut(tray, [plate("c", lay.ccw(works.rect(x0, y0, x1, y1, 1.6)), 3.68, 8, None)], steel)
    geo.cut(tray, [plate("c", lay.ccw(WINDOW), 2, 8, None)], steel)
    geo.cut(tray, [works.hole(x, y, 0.65, 3.6, 8, 10) for x, y in DIMPLES], steel)
    geo.cut(tray, [works.hole(x, y, HOLE, 2, 5, SIDES) for x, y in inl.SIM_HOLES + inl.MMC_HOLES], steel)
    for n in ("right_out", "left_out"):
        geo.cut(tray, [turned("c", lay.PODS[n], 0, lay.PART, None, 28, 0.05, 0.05)], inner)
    x0, x1, r = lay.TUBE
    geo.cut(tray, [turned("c", [(x0 - 0.1, r + 0.05), (x1 + 0.1, r + 0.05)], 0, lay.PART, None, 24)], inner)
    return geo.part(tray, box(-70, -60.5, -40.2, -16.3, 11.55, 13), inner)  # (tray, bar over the Pop-Port)


def posts(w):
    """Screw posts with their brass threads, and the ring that holds the microphone."""
    k = w.kit()
    for x, y in inl.CASE_SCREWS:
        low, top = (2.65, 6.8) if x > 40 else (3.85, 5.3)
        k.at(x, y).tube([(1.6, low), (1.4, top), (1.15, top)], "caseback", "z", 14)
        k.tube([(1.15, top - 0.02), (1.1, top + 0.06), (0.7, top + 0.06), (0.7, low + 0.5)], "gold", "z", 14)
    k.at(*works.MIC).tube(
        [(4.5, 3.8), (4.5, 4.75), (4.4, 4.85), (4.05, 4.85), (4.0, 4.7), (4.0, 3.8)], "caseback", "z", 28
    )
    film = [(-20.0, -11.0), (-1.6, -11.0), (-1.6, -22.4), (-17.6, -22.4), (-20.0, -20.0)]
    return [k.make("bits_posts", w.m), w.slab("bits_film", film, 3.6, 3.78, "dome")]


def hollow_deck(deck, inner):
    """Through under the keys and the joystick; its hinge edge is sawn off and stays with the shield."""
    geo.cut(deck, [plate("c", lay.board_well(), 8, 12.5, None)], inner)
    sx, sy = lay.STICK
    geo.cut(deck, [plate("c", geo.rrect(8.9, 8.9, 2.4, 4, sx, sy), 8, 12.5, None)], inner)
    return geo.part(deck, box(-56.0, 56.2, -3.8, 3, 8, 13), inner)


def ear_seal(w):
    """Pale gasket behind the slots of the earpiece."""
    x, y = lay.EAR
    top = inlid.cover_height(x, y, 1.1)
    k = w.kit()
    k.at(x, y, top + 0.05, 0, 0, 180).box(4.6, 12.0, 0.3, "ivory")
    for d in (-2.0, 2.0):
        k.at(x, y + d, top - 0.25, 0, 0, 180).box(1.0, 1.0, 0.03, "grey")
    return k.make("bits_earseal", w.m)


def pane(w):
    """Clear window over the outer display, part of the front cover."""
    (cx, cy), side = lay.LCD
    ob = geo.face(
        "p_pane",
        [(cx + a * side / 2, cy + b * side / 2, 20.0) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
        (0, 0, 1),
        w.clear,
    )
    cuts(ob, GRID_X, GRID_Y)
    for v in ob.data.vertices:
        v.co.z = lay.crown(v.co.x, v.co.y) - 0.06
    uv = pl.layer(ob.data, "art").data
    for q in uv:
        q.uv = (0.5, 0.5)
    return ob


# --- the kit ----------------------------------------------------------------------------------------------------------


def objects(a, arts):
    phone, c = shut_phone(a, arts)
    w = works.Works(a, arts)
    inner, dark = pl.material("caseback", "#787a79", 0.55), pl.material("plastic", "#2c2c2f", 0.6)
    lid, stay, door = c["panel_lid"], c["phone"], c["panel_battery"]
    (cover,), (frame,), (tray, ir), (deck,) = (
        take(q, n) for q, n in ((lid, "caps_cover"), (lid, "frame"), (stay, "tray"), (stay, "deck"))
    )
    silver = pl.material("coversilver", "#b9bcbf", 0.3, 0.75)
    hollow_cover(cover, silver)
    frame, frame_edge = hollow_frame(frame, dark, inner)
    grey = frame_edge.data.materials.find(inner.name)
    for f in frame_edge.data.polygons:  # the dark of the shut seam would read as a black bar here
        if f.normal.z > 0.3:
            f.material_index = grey
    tray, bar = hollow_tray(tray, inner, w.steel)
    deck, deck_edge = hollow_deck(deck, inner)
    geo.cut(ir, [box(-30, 20, -48.9, -40, -2, 20)])  # the infrared window was sawn from the tray
    for o in take(
        stay, "contactblock", "spring"
    ):  # their real place is a little further along: they stand on the board
        bpy.data.objects.remove(o)
    for o in stay:
        if stem(o) == "p_simplate":
            windows(o, [SIM_HOLE, MMC_HOLE])
            print_, area = o, arts["simplate"][0]
    stay.append(sieve(w, print_, area, SIM_HOLE, inl.SIM_HOLES, "p_simholes"))
    stay.append(sieve(w, print_, area, MMC_HOLE, inl.MMC_HOLES, "p_mmcholes"))
    (idle,) = take(lid, "p_idle")
    (lx, ly), _ = lay.LCD
    top = inlid.cover_height(lx, ly, 0) - 1.13
    for v in idle.data.vertices:
        v.co.z = top
    obs = {
        "panel_cover": [cover, nav_ring(*take(lid, "navplate"), silver), ear_seal(w), pane(w)],
        "keypad": [
            *take(lid, "keycap", "ridge", "gap", "navring", "navgroove", "navball", "tick"),
            *inlid.keypad_mat(w, lay.phone_wells()),
        ],
        "earpiece": [*inlid.earpiece(w), *inlid.power_key(w, take(lid, "power", "p_power"))],
        "shield_ui": inlid.display_shield(w),
        "screws_shield": works.screws(w, inl.LID_SCREWS, 17.75, 2.6),
        "display_outer": inlid.outer_display(w, idle),
        "command_keys": inlid.command_strip(w, take(lid, "command")),
        "display_inner": inlid.wide_display(w, take(lid, "panel_edge")[0]),
        "chassis": [*inlid.lid_chassis(w), frame_edge, *take(lid, "pod")],
        "screen": c["screen"],
    }
    obs["panel_frame"] = [frame, *lid]  # insert, ledges, dark seam
    base = {
        "shield": [
            *works.shield(w),
            *works.gasket(w),
            deck_edge,
            *take(stay, "pod", "tube", "stick", "p_label"),
            hinge_arms(w),
        ],
        "screws_case": works.screws(w, inl.CASE_SCREWS, 8.9, 4.4),
        "keyboard": [
            deck,
            bar,
            *take(stay, "keytop", "ridge", "latch", "strip", "lug"),
            *inlid.key_mat(w, lay.board_well()),
        ],
        "dc_jack": works.socket_works(w, take(stay, "jack", "pin")),
        "mainboard": [
            *works.board(w),
            *works.popport(w, take(stay, "frame", "lining", "plastic", "contact", "rib", "pocket", "stub")),
        ],
        "shield_can": works.can(w),
        "antenna": works.antenna(w),
        "microphone": works.microphone(w),
        "cable_hinge": works.hinge_flex(w),
        "battery": works.battery(w),
        "cards": works.cards(w),
        "panel_battery": door,
        "release": take(stay, "release", "catch_top"),
    }
    base["base"] = [tray, ir, *posts(w), *stay]
    for group, up in ((obs, True), (base, False)):
        for parts in group.values():
            swatch(parts, w.uv, w.m)
            stand(phone, parts, up)
    return phone, obs | base


def hinge_arms(w):
    k = w.kit()
    for x0, x1 in ((38.6, 47.0), (-50.4, -42.0)):
        k.at((x0 + x1) / 2, -3.0).box(x1 - x0, 1.2, 1.9, "magnesium", z=7.9, floor=True)
    return k.make("bits_arms", w.m)


NOTES = {
    "panel_battery": ("Battery cover", "It covers the battery, the SIM card and the memory card in one go."),
    "release": ("Release button", "Pressed in, it lets the battery cover slide."),
    "battery": ("BP-6M battery", "Lithium-polymer, 3.7 V."),
    "cards": ("SIM card and memory card", "The memory card is a MultiMediaCard; both sit beside the battery."),
    "base": ("Back cover", "The infrared window is in its front edge, the holes for a strap at its end."),
    "panel_cover": ("Front cover", "The keys of the phone reach through it from below."),
    "keypad": ("Phone keys", "The scroll key in the middle works in four directions and is pressed to select."),
    "shield_ui": ("Display shield", "The round holes let the keys reach the switches underneath."),
    "screws_shield": ("Shield screws", "They hold the metal shield to the circuit board."),
    "earpiece": ("Earpiece and power key", "The earpiece is for calls with the phone shut."),
    "display_outer": ("Outer display", "128 x 128 pixels: all one needs for a call."),
    "panel_frame": ("Screen frame", "The frame round the inner display."),
    "command_keys": (
        "Command keys",
        "Four keys beside the screen; what they do is written next to them on the picture.",
    ),
    "display_inner": ("Wide display", "640 x 200 pixels."),
    "screen": ("Picture", "What the inner display shows."),
    "chassis": ("Keypad board and lid frame", "A flexible board: the switches are metal domes under the white sheet."),
    "keyboard": ("Keyboard", "Every key presses a rubber pad on a switch of the board below."),
    "shield": (
        "Keyboard board on its shield",
        "The metal plate carries the hinge, the key switches and the joystick, and closes the main board underneath with a conductive seal.",
    ),
    "screws_case": ("Case screws", "They hold the case together."),
    "mainboard": (
        "Main board",
        "Telephone and computer on one board; the black square chip is the processor, a Texas Instruments OMAP with an ARM core.",
    ),
    "shield_can": ("Shield can", "It keeps radio noise in; the holes let air through."),
    "antenna": ("Loudspeaker and antenna", "A thin white lead joins the antenna to the board."),
    "dc_jack": ("Charging socket", "The charger plugs in here."),
    "microphone": ("Microphone", "Picks up the voice in a call."),
    "cable_hinge": ("Lead through the hinge", "All the signals of the lid pass through this one flat lead."),
}

WIDE, ROW, LIFT, TILT = 138.0, 56.0, 72.0, 60.0


def spin(deg, v):
    return Matrix.Rotation(math.radians(deg), 3, "X") @ Vector(v)


def open_kit(a, arts):
    phone, obs = objects(a, arts)
    lean, side = phone.LEAN, (1, 0, 0)
    axis, mid = phone.pose_at((0, 0, lay.PART)), phone.pose_at((0, lay.CY, 10.0))
    hinge_at = Vector((0, 0, lay.PART))

    def go(step, by, a0, a1):
        """Move in the axes of the shut phone (x to the earpiece, y to the hinge, z out of the face)."""
        return op.move(step, tuple(spin(lean, by)), (a0, a1))

    def path(step, *legs):
        return [go(step, by, a0, a1) for by, a0, a1 in legs]

    def turn(step, deg, a0, a1):
        return op.hinge(step, axis, side, deg, (a0, a1))

    def flat(ref, col, row, opened, z=0.0):
        """What is left to go for a lid part that ends face down (turned 180 degrees about the hinge) on its tile; `opened` is what it has moved."""
        ref = Vector(ref)
        now = hinge_at + spin(-180, ref - hinge_at) + Vector(opened)
        return tuple(Vector((ref.x + col * WIDE, lay.CY + row * ROW, z)) - now)

    # everything shuts and turns over in step 1; what leaves from the back stays that way up
    over = [op.move(1, (0, 0, LIFT), (0, 0.5)), op.hinge(1, mid, side, -180 + TILT - lean, (0.25, 1))]

    def back(step, by, a0, a1):
        return op.move(step, tuple(spin(TILT - 180, by)), (a0, a1))

    def aside(step, by, a0, a1):
        return op.move(step, tuple(spin(TILT, by)), (a0, a1))

    shut = [turn(1, phone.OPEN, 0, 0.55)]
    n = tuple(spin(-phone.OPEN, (0, 0, -1)))  # out of the opened lid
    out = [tuple(c * q for c in n) for q in (30.0, 24.0)]
    works_up = path(9, ((0, 0, 60), 0.35, 0.75), ((0, -ROW, 0), 0.6, 1.0))
    wide = [*shut, turn(7, -phone.OPEN, 0, 0.4)]
    to_frame, to_wide = flat((0, lay.CY, 13), 0, 2, out[0], 6), flat((0, lay.CY, 13), -1, -1, out[1], 6)
    m = {
        "base": [*over, op.hinge(4, mid, side, 180, (0, 0.5))],
        "panel_battery": [*over, back(2, (0, 6, 0), 0.12, 0.35), back(2, (0, 0, -26), 0.35, 0.62), aside(2, (WIDE, 2 * ROW, 0), 0.5, 0.9), aside(2, (0, 0, -36), 0.8, 1)],
        "release": path(2, ((0, 0, 1.8), 0, 0.12), ((0, 0, -1.8), 0.45, 0.6)),
        "battery": [*over, back(3, (0, 0, -24), 0, 0.4), aside(3, (WIDE, 0, 0), 0.3, 0.85), aside(3, (0, 0, -34), 0.75, 1)],
        "cards": [*over, back(3, (0, 0, -24), 0.2, 0.5), aside(3, (WIDE, 0, 0), 0.42, 0.9), aside(3, (0, 0, -34), 0.8, 1)],
        "panel_cover": [*shut, *path(4, ((0, 0, 40), 0.5, 0.7), ((-WIDE, 2 * ROW, 0), 0.62, 0.92), ((0, 0, -40), 0.84, 1))],
        "keypad": [*shut, *path(4, ((0, 0, 20), 0.62, 0.78), ((-WIDE, 0, 0), 0.7, 0.95), ((0, 0, -34), 0.86, 1))],
        "shield_ui": [*shut, *path(5, ((0, 0, 40), 0.35, 0.6), ((-WIDE, ROW, 0), 0.5, 0.85), ((0, 0, -46), 0.8, 1))],
        "screws_shield": [op.move(5, tuple(spin(lean - phone.OPEN, (0, 0, 12))), (0, 0.35))],
        "earpiece": [*shut, *path(5, ((0, 0, 20), 0.55, 0.75), ((3 - WIDE, 0, 0), 0.68, 0.95), ((0, 0, -34), 0.86, 1))],
        "display_outer": [*shut, *path(6, ((0, 0, 22), 0, 0.4), ((-WIDE, 0, 0), 0.3, 0.85), ((0, 0, -34), 0.75, 1))],
        "panel_frame": [*wide, *path(7, (out[0], 0.4, 0.62), (to_frame, 0.55, 0.9)), turn(7, -25, 0.55, 0.9)],
        "command_keys": [*wide, *path(7, (out[1], 0.5, 0.7), ((0, 0, 34), 0.55, 0.75), (to_wide, 0.66, 0.92), ((0, 0, -34), 0.84, 1)), turn(7, -25, 0.66, 0.92)],
        "display_inner": [*wide, *path(7, (out[1], 0.5, 0.7), ((0, 0, 34), 0.55, 0.75), (to_wide, 0.66, 0.92), ((0, 0, -34), 0.84, 1)), turn(7, -25, 0.66, 0.92)],
        "screen": [],
        "keyboard": path(8, ((0, 0, 32), 0, 0.35), ((WIDE, 0, 0), 0.28, 0.7), ((0, ROW, 0), 0.6, 0.9), ((0, 0, -34), 0.82, 1)),
        "screws_case": [go(9, (0, 0, 12), 0, 0.35)],
        "shield": [*works_up, *path(10, ((0, 0, -60), 0.7, 1))],
        "chassis": [*wide, *works_up, *path(10, ((0, 0, 20), 0, 0.2), ((0, 2 * ROW, 0), 0.1, 0.6), ((0, 0, -86), 0.6, 0.95)), turn(10, phone.OPEN, 0.1, 0.62)],
        "mainboard": [*works_up, *path(10, ((0, 0, -30), 0, 0.3), ((WIDE, 0, 0), 0.25, 0.65), ((0, 0, -30), 0.6, 0.85))],
        "shield_can": [*works_up, *path(10, ((0, 0, -22), 0, 0.3), ((-WIDE - 36, ROW, 0), 0.25, 0.8), ((0, 0, -38), 0.78, 1))],
        "cable_hinge": [*works_up, *path(10, ((0, 0, -30), 0, 0.3), ((-WIDE - 42, ROW + 1, 0), 0.25, 0.85), ((0, 0, -30), 0.82, 1))],
        "antenna": [*works_up, *path(10, ((0, 0, -30), 0, 0.3), ((WIDE, 0, 0), 0.25, 0.65), ((0, 0, -30), 0.6, 0.85))],
        "dc_jack": path(10, ((4.2, 0, 0), 0, 0.2), ((0, 0, 24), 0.2, 0.45), ((WIDE - 4.2, 0, 0), 0.4, 0.85), ((0, 0, -24), 0.82, 1)),
        "microphone": path(10, ((0, 0, 26), 0.1, 0.45), ((WIDE, 0, 0), 0.4, 0.88), ((0, 0, -26), 0.84, 1)),
    }  # fmt: skip
    parent = {n: "base" for n in m} | {
        "base": None,
        "panel_battery": None,
        "battery": None,
        "cards": None,
        "screws_shield": "shield_ui",
        "screws_case": "shield",
        "screen": "display_inner",
    }
    ao = {
        "base": 1024,
        "panel_battery": 512,
        "panel_cover": 1024,
        "panel_frame": 512,
        "chassis": 1024,
        "keyboard": 1024,
        "shield": 1024,
        "mainboard": 1024,
        "keypad": 512,
        "shield_ui": 512,
        "battery": 256,
        "antenna": 256,
        "display_outer": 256,
        "display_inner": 256,
    }
    parts = [
        op.Part(i, NOTES[i][0], obs[i], m[i], parent[i], ao=(ao[i],) * 2 if i in ao else None, note=NOTES[i][1])
        for i in NOTES
    ]
    return {"parts": parts, "steps": inl.STEPS, "replaces": ["phone", "screen"], "at": (0, 0, 0)}
