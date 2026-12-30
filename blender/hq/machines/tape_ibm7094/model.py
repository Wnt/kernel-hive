"""Three IBM 729 II tape units side by side, addresses 1, 2 and 3. A companion of ibm7094.

Origin on the floor under the middle unit, front -Y, millimetres. Groups drive_1 .. drive_3. By hand: door_drive_n, the front door hinged at
the right, and door_window_n, the glass that slides down in it. The hall turns reel_file_n and reel_machine_n, each with its hub, and moves tape_n. Sources: sources.md.
"""

import openable
import pipeline as pl
from machines.ibm7094 import kit
from machines import paint
from machines.tape_ibm7094 import art as pic
from machines.tape_ibm7094 import case
from machines.tape_ibm7094 import run

PITCH = 750
LIT = {
    "address_power": "#ffe2ae",
    "selected": "#ffe45c",
    "ready": "#ffeec2",
    "density_high": "#ffeec2",
    "tape_indicate": "#ffeec2",
}


def art(a):
    return pic.artwork(a)


def open_art(a):
    from machines.tape_ibm7094 import inart as tape_ibm7094_inart

    return tape_ibm7094_inart.sheet(a)


def about(name):
    words = name.split("_")
    if words[0] == "reel":  # its origin on the shaft; the hub is latched to it
        x = case.HUBS[words[1] == "machine"]
        return {"at": (PITCH * (int(words[2]) - 2) + x, case.REELS + 10, case.HUBS[2]), "spins": (0, -1, 0)}
    if words[0] == "tape":
        return {"at": (PITCH * (int(words[1]) - 2), case.TAPE, 0), "runs": run.runs()}
    if words[0] == "lamp":
        return {"on": LIT.get("_".join(words[3:]), "#ff5a3c")}
    n = int(words[-1])
    x = PITCH * (n - 2)
    if words[1] == "window":
        return {
            "name": f"Sliding window, tape unit {n}",
            "rides": f"door_drive_{n}",
            "open": {"move": (0, 0, -case.WINDOW), "time": 1.4},
        }
    return {
        "name": f"Front door, tape unit {n}",
        "at": (x + case.W, case.F, 900),
        "open": {"axis": (0, 0, 1), "deg": 88, "time": 1.8},
    }


def materials(a):
    m = kit.flats(pic.FLAT)
    m["print"] = kit.print_material(a, "tape_ibm7094")
    m["legend"] = pl.material("tape_ibm7094_legend", "#ffffff", 0.6, tex=f"{a}/tape_ibm7094_legend.png", blend=True)
    m["glass"] = pl.material("tape_ibm7094_glass", "#ffffff", 0.08, tex=f"{a}/tape_ibm7094_glass.png", blend=True)
    m["ground"] = pl.material("tape_ibm7094_ground", pic.FLAT["side"][0], 0.6)
    return m


def drive(m, arts, n):
    """{part: [objects]} of unit n."""
    p, cx = m["print"], PITCH * (n - 2)
    parts = case.cabinet(m, arts, p, cx)
    parts["door"] = [kit.mark(o, f"door_drive_{n}") for o in case.front_door(arts, p, m["glass"], cx)]
    parts["window"] = [kit.mark(o, f"door_window_{n}") for o in case.window(arts, p, m["glass"], cx)]
    parts["panel"] = case.panel(m, arts, p, cx, n)
    (parts["reel_file"], parts["hub_file"]), (parts["reel_machine"], parts["hub_machine"]) = case.reels(arts, p, cx)
    for side in ("file", "machine"):
        for o in (*parts[f"reel_{side}"], *parts[f"hub_{side}"]):
            kit.mark(o, f"reel_{side}_{n}")
    parts["transport"] = case.transport(arts, p, cx)
    parts["tape"] = [kit.mark(o, f"tape_{n}") for o in case.tape(arts, p, cx)]
    parts["blue_cover"] = case.blue_cover(m, cx)
    parts["service"] = case.service(arts, p, cx)
    for k, obs in parts.items():
        kit.swatch(obs, arts, m)
        for o in obs:
            o["part"] = k
    return parts


def build(a, arts):
    m = materials(a)
    groups = {f"drive_{n}": [o for obs in drive(m, arts, n).values() for o in obs] for n in (1, 2, 3)}
    return {
        "groups": groups, "controls": kit.gather(groups, about), "ground": paint(m["ground"]), "far": lambda: far(m), "far_size": 1024,
        "ao_size": {g: (2048, 2048) for g in groups}, "under": 70,
    }  # fmt: skip


def far(m):
    kit.dull("tape_ibm7094_print")
    return case.far(m, m["ground"])


def open_kit(a, arts):
    from machines.tape_ibm7094 import open as tape_ibm7094_open

    return tape_ibm7094_open.kit(a, arts, openable.closed(build(a, arts), "drive_3"))
