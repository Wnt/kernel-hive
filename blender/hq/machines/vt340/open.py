"""The VT-340 as separate parts with their motions. No service manual was found: the order follows what the outside shows (four side screws hold
the hood, the front is one moulding) and the technique of its day; the insides are marked in sources.md. Desk frame, millimetres."""

import openable as op
from machines.vt340 import inside as vi
from machines.vt340 import keys as vk
from machines.vt340 import layout as lay
from machines.vt340 import tube as vt
from machines.vt100.open import base, share
from machines.vt340.inart import open_art

STEPS = (
    "Unplug the keyboard and set it aside",
    "Undo four screws and lift off the blue hood",
    "Take off the rear sheet",
    "Pull out the three logic boards",
    "Slide out the power supply",
    "Take off the black front",
    "Free the picture tube and take out the video board",
    "Open the keyboard",
)
HOOD = ("hood", "washer", "sidescrew")
FRONT = ("front", "ring", "joint", "collar", "strip", "lampplate", "d_plate", "collar_lamp", "knob", "knobcap", "knobmark", "frame_power", "powerkey", "powerlens", "d_power", "lowerplate", "soffit")
CHASSIS = ("floorsheet", "foot")
KBCORD = ("kbcord", "plugface", "plughood", "plugneck", "plugscrew")
COVER = ("cover", "badge", "d_badge")


def sort(obs):
    out = {n: [] for n in ("hood", "front", "chassis", "rear", "edge")}
    for o in obs:
        n = base(o)
        far = max(abs(v.co.x) for v in o.data.vertices) > 195
        if n in HOOD or (n == "slot" and far):
            out["hood"].append(o)
        elif n in FRONT or n.startswith("lens_"):
            out["front"].append(o)
        else:
            out["chassis" if n in CHASSIS else "edge" if n == "tube_edge" else "rear"].append(o)
    return out


def open_kit(a, arts):
    from machines.vt340 import model as vt340

    at = vt340.AT
    closed = op.closed(vt340.build(a, arts), "terminal", "keyboard", "cables")
    m = vi.metals(a)
    uv, rects, br = arts["in_uv"], arts["in_rects"], arts["in_boards"]
    o = sort(closed["terminal"])
    kb = {"cover": [], "caps": [], "tray": []}
    for q in closed["keyboard"]:
        kb["cover" if base(q) in COVER else "caps" if base(q).startswith("caps") else "tray"].append(q)
    cords = {"kb": [], "mains": []}
    for q in closed["cables"]:
        cords["kb" if base(q) in KBCORD else "mains"].append(q)
    new = {
        "frame": vi.frame(m), "panel": vi.back_of_panel(m, uv, rects), "cage": vi.cage(m, br, uv, rects), "supply": vi.supply(m, uv, rects),
        "video": vi.video(m, br, uv, rects), "crt": vt.crt(m, uv, rects), "yoke": vt.yoke(m, uv, rects), "neck": vt.neck_socket(m, uv, rects),
        "keys": vi.key_unit(m, br, uv, rects), "keylogic": vi.key_logic(m, br, uv, rects), **{f"logic{i}": vi.logic(m, br, uv, rects, i) for i in range(3)},
    }  # fmt: skip
    mine = [q for v in new.values() for q in v]
    for q in mine:
        for v in q.data.vertices:
            v.co.y += at[1]
        q.data.update()
    share([q for v in closed.values() for q in v], mine)
    share(mine[:1], mine)

    P, mv = op.Part, op.move
    p, z0, _ = vi.flat_height()
    edge = (0, p[1] + at[1], z0)
    vx, vy, vz = lay.VIDEO_AT
    vy += at[1]

    def flat(dx, low, deep):
        """Up, aside, level, down: a layer of the keyboard whose underside lies `deep` below the cover's rim."""
        return [mv(8, (0, 0, 90), (low, low + 0.25)), mv(8, (dx, 0, 0), (low + 0.18, low + 0.5)),
                op.hinge(8, edge, (1, 0, 0), -vk.SLOPE, (low + 0.3, low + 0.52)), mv(8, (0, 0, -90 - z0 + deep), (low + 0.45, low + 0.6))]  # fmt: skip

    def card(i, dx, dy, low):
        z = lay.LEVELS[i]
        return [mv(4, (0, 432, 0), (low, low + 0.22)), mv(4, (0, 0, 60), (low + 0.18, low + 0.28)), mv(4, (dx, 0, 0), (low + 0.24, low + 0.42)),
                mv(4, (0, dy - 432, 0), (low + 0.36, low + 0.54)), mv(4, (0, 0, -60 - z + 4), (low + 0.5, low + 0.62))]  # fmt: skip

    parts = [
        P("chassis", "Steel frame", [*o["chassis"], *new["frame"]], [], ao=(1024, 1024), note="Pale painted steel on four rubber feet. The holed plates beside the screen are seen in photographs of the factory."),
        P("cage", "Backplane and card cage", new["cage"], [], "chassis", ao=(512, 512), note="Hundreds of wires wrapped on pins join the logic boards."),
        P("hood", "Blue hood", o["hood"], [mv(2, (0, 0, 385), (0, 0.45)), mv(2, (-445, 0, 0), (0.4, 0.8)), mv(2, (0, 0, -405), (0.72, 1))], ao=(1024, 1024),
          note="One steel sheet bent over the top and both sides, with 48 slots in each side."),
        P("panel_rear", "Rear sheet", o["rear"], [mv(3, (0, 0, 95), (0, 0.2)), mv(3, (0, 60, 0), (0.18, 0.4)), mv(3, (-440, 0, 0), (0.35, 0.8)), mv(3, (0, -34, 0), (0.75, 0.88)), mv(3, (0, 0, -115.6), (0.82, 1))], ao=(1024, 1024),
          note="No photograph of the rear was found, so its sockets are placed by estimate."),
        P("cable_mains", "Mains cord", cords["mains"], [mv(3, (0, 0, 20.6), (0.85, 1))], "panel_rear", note="In the real terminal it stays fixed to the supply."),
        P("front", "Front with lamps", [*o["front"], *new["panel"]], [mv(6, (0, -118, 24.3), (0, 0.35)), mv(6, (0, -44, 0), (0.33, 0.48)), mv(6, (-445, 0, 0), (0.45, 0.9)), mv(6, (0, 0, -47.1), (0.86, 1))], ao=(1024, 1024),
          note="Six lamps show the line and the printer. The green button switches the mains."),
        P("crt", "Picture tube", [*new["crt"], *o["edge"]], [mv(7, (0, -100, 0), (0, 0.3))], ao=(1024, 1024), note="A 12-inch tube with green phosphor. The glass is under vacuum."),
        P("screen", "Screen", closed["screen"], [], "crt", note="Shows 16 lines of 80 characters."),
        P("yoke", "Deflection yoke", new["yoke"], [], "crt", note="Copper coils that steer the electron beam."),
        P("connector_neck", "Tube socket", new["neck"], [mv(7, (0, 24, -5), (0, 0.12))], "crt", note="Fits over the pins at the end of the tube."),
        P("board_video", "Video and deflection board", new["video"],
          [mv(7, (16, 0, 0), (0.3, 0.38)), mv(7, (0, 0, 330), (0.36, 0.56)), mv(7, (919, 0, 0), (0.52, 0.8)), op.turn(7, (vx, vy, vz), ((0, 1, 0), -90), ((0, 0, 1), 90), span=(0.6, 0.84)),
           mv(7, (0, -192, 0), (0.7, 0.88)), mv(7, (0, 0, -330 - vz + 4), (0.86, 1))], ao=(512, 512), note="Makes the sweep of the beam and the high voltage of the tube."),
        P("board_logic_2", "Upper logic board", new["logic2"], card(2, 717, -52, 0), "chassis", ao=(1024, 1024), note="Ordinary logic chips do all the work: the terminal has no microprocessor."),
        P("board_logic_1", "Middle logic board", new["logic1"], card(1, 717, 258, 0.18), "chassis", ao=(1024, 1024), note="The memory chips hold the 1,280 characters of the picture."),
        P("board_logic_0", "Lower logic board", new["logic0"], card(0, 485, 258, 0.38), "chassis", ao=(1024, 1024), note="Gilt contacts along its front edge plug into the backplane."),
        P("supply", "Power supply", new["supply"], [mv(5, (0, 440, 0), (0, 0.35)), mv(5, (0, 0, 72), (0.33, 0.44)), mv(5, (263, 0, 0), (0.42, 0.64)), mv(5, (0, -498, 0), (0.6, 0.9)), mv(5, (0, 0, -94), (0.88, 1))], "chassis", ao=(1024, 512),
          note="The three round capacitors can be seen in a photograph of the factory."),
        P("keyboard", "Keyboard case", kb["tray"], [mv(1, (0, -228, 0), (0, 0.45))], ao=(1024, 1024), note="A heavy metal casting. The whole keyboard weighs 3.9 kg."),
        P("keyboard_cover", "Keyboard cover", kb["cover"], flat(-420, 0, 0), "keyboard", ao=(512, 512), note="Black, with an opening cut round each group of keys."),
        P("switches", "Key switches", new["keys"], flat(400, 0.35, 10.6), "keyboard", ao=(1024, 512), note="The switches have no contacts that touch: magnets work them, made by RAFI of Germany."),
        P("keys", "Keys", kb["caps"], [], "switches", ao=(1024, 512), note="73 keys. Each cap is moulded in two colours, so that its letter cannot wear off."),
        P("board_keyboard", "Keyboard logic board", new["keylogic"], [], "keyboard", ao=(512, 512), note="Twelve chips turn a key into the code that goes to the terminal."),
        P("cable_keyboard", "Keyboard cord", cords["kb"], [mv(1, (0, 12, 0), (0.45, 0.6)), mv(1, (86, 0, 0), (0.6, 0.9))], note="Ends in a 36-way plug, the kind that later joined printers to computers."),
    ]  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["terminal", "keyboard", "screen", "cables"], "at": (0, 0, 0)}


__all__ = ["open_art", "open_kit"]
