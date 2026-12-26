"""What works on the PDP-11/70 racks: the lamps of the operator's console, of the three RL02 and of the TU56, and the
cartridge cover of RL02 unit 0, the only drive with room above it (docs/lab/HQ-LIVE-PARTS.md).
Sources: pdp1170.sources.md, "Lamps and parts that open".

The drawing code marks the objects of a control with `mark`; `controls` gathers the marks when everything stands in its place."""

import pipeline as pl
from machines import pdp1170_racks_boards as pb
from machines import pdp1170_racks_layout as lay
from machines import pdp1170_racks_power as pp

RED = "#ff3516"  # the console's lamps, from the running machine
STATUS = (
    "par_err",
    "adrs_err",
    "run",
    "pause",
    "master",
    "user",
    "super",
    "kernel",
    "data",
    "addressing_16",
    "addressing_18",
    "addressing_22",
)
SELECT = ("user_d", "super_d", "kernel_d", "cons_phy", "user_i", "super_i", "kernel_i", "prog_phy")
SOURCE = ("data_paths", "bus_reg", "micro_adrs", "display_register")
# in the order of pdp1170_art.lamps(): the printed bit numbers fall from the left
CONSOLE = [
    *STATUS,
    *(f"address_{21 - i}" for i in range(22)),
    *(f"data_{21 - i}" for i in range(6, 22)),
    "parity_high",
    "parity_low",
    *SELECT,
    *SOURCE,
]
KEYS = {"load": "#ffb52e", "ready": "#ffe9cf", "fault": "#ff2f45", "write_prot": "#ffc53a"}  # RL02
AMBER = "#ffb056"  # TU56

LAMPS = {f"lamp_{n}": {"on": RED} for n in CONSOLE}
LAMPS |= {f"lamp_{k}_{unit}": {"on": c} for unit in range(3) for k, c in KEYS.items()}
LAMPS |= {f"lamp_{k}_{side}": {"on": AMBER} for side in ("left", "right") for k in ("write", "remote_select")}

UP = (521.0, 0.0, 133.35)  # from unit 1, whose places are in pdp1170_racks_layout.py, to unit 0
LID_DEG = -60  # turned further it would come near the fan under the roof
PARTS = {"lid_rl0": {"name": "Cartridge cover", "open": {"axis": (1, 0, 0), "deg": LID_DEG, "time": 0.9}}}
HINGES = {"lid_rl0": (UP[0] - 260.5, lay.RL_HINGE, lay.RL[5] + UP[2])}


def mark(name, *obs):
    """These objects are (part of) the control `name`."""
    for ob in obs:
        ob["control"] = name
    return list(obs)


def unmark(obs):
    """The opened machine has no controls."""
    for ob in obs:
        ob.pop("control", None)


def controls(groups):
    """The kit's "controls" from the marked objects of {group: objects}."""
    found = {}
    for group, obs in groups.items():
        for ob in obs:
            if name := ob.pop("control", None):
                found.setdefault(name, (group, []))[1].append(ob)
    out = {}
    for name, about in (LAMPS | PARTS).items():
        group, obs = found.pop(name)
        co = [v.co for o in obs for v in o.data.vertices]
        middle = tuple((min(c[i] for c in co) + max(c[i] for c in co)) / 2 for i in range(3))
        out[name] = {"of": group, "parts": obs, "at": HINGES.get(name, middle), **about}
    assert not found, found
    return out


def drive(m, plain):
    """RL02 unit 0 behind its front, in place: body with the well and the spindle, and the cover over them. The shapes are
    those of the opened drive, unit 1."""
    body, lid = pb.Kit(plain, {}), pb.Kit(plain, {})
    pp.rl_body(body, rear=False)
    pp.rl_lid(lid)
    out = [body.make("fill_rl_body", m["paint"]), lid.make("rl_lid", m["paint"])]
    for ob in out:
        for v in ob.data.vertices:
            v.co.x, v.co.z = v.co.x + UP[0], v.co.z + UP[2]
    # the inside of the cover gets no baked shade: shut, it lies over the well, which would show on it as a stain
    under = pl.material("bare", "#343534", 0.6)
    under["noao"] = 1
    lid = out[1].data
    lid.materials.append(under)
    for f in lid.polygons:
        if f.normal.z < -0.9:
            f.material_index = len(lid.materials) - 1
    mark("lid_rl0", out[1])
    return out
