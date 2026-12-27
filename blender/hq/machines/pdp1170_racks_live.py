"""What works on the PDP-11/70 racks: the lamps of the operator's console, of the three RL02 and of the TU56; the RL02 slide
out of the racks with their lamps, and the cartridge cover of unit 0 opens (docs/lab/HQ-LIVE-PARTS.md).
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
LAMPS |= {f"lamp_{k}_{unit}": {"on": c, "rides": f"tray_rl{unit}"} for unit in range(3) for k, c in KEYS.items()}
LAMPS |= {f"lamp_{k}_{side}": {"on": AMBER} for side in ("left", "right") for k in ("write", "remote_select")}

# where each drive stands, from unit 1, whose places are in pdp1170_racks_layout.py; (x, z)
AT = ((521.0, 133.35), (0.0, 0.0), (0.0, -266.7))
# How far they slide. Unit 0: until its cartridge cover is clear of the rack, as unit 1 does in the opened racks. The VT100
# on the table is 6 mm in the way of unit 1, and its cord of unit 2: these two stop short of them. With the terminal 10 mm
# further left, unit 1 could come out as far as unit 0 and get a cover that opens: 1 into COVERS.
OUT = (lay.RL_TRAVEL, 255.0, 165.0)
COVERS = (0,)
PARTS = {
    f"tray_rl{i}": {
        "name": f"RL02 disk drive, unit {i}",
        "open": {"move": (0, -d, 0), "time": round(0.4 + d / 400, 1)},
    }
    for i, d in enumerate(OUT)
}
# with the drive in the rack the cover has the open bay above it; turned further it would come near the fan under the roof
PARTS |= {
    f"lid_rl{i}": {
        "name": f"Cartridge cover, unit {i}",
        "rides": f"tray_rl{i}",
        "open": {"axis": (1, 0, 0), "deg": -60, "time": 0.9},
    }
    for i in COVERS
}
HINGES = {f"lid_rl{i}": (AT[i][0] - 260.5, lay.RL_HINGE, lay.RL[5] + AT[i][1]) for i in COVERS}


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


def drive(m, plain, unit, front):
    """An RL02 in place: its front, the body with the well and the spindle behind it, and the cartridge cover over them. The
    shapes are those of the opened drive. All of it slides."""
    body, lid = pb.Kit(plain, {}), pb.Kit(plain, {})
    pp.rl_body(body, rear=False)
    pp.rl_lid(lid)
    new = [body.make("fill_rl_body", m["paint"]), lid.make("rl_lid", m["paint"])]
    dx, dz = AT[unit]
    for ob in new:
        for v in ob.data.vertices:
            v.co.x, v.co.z = v.co.x + dx, v.co.z + dz
    out = [*front, *new]
    mark(f"tray_rl{unit}", *(o for o in out if "control" not in o))
    if unit in COVERS:
        # the inside of the cover gets no baked shade: shut, it lies over the well, which would show on it as a stain
        under = pl.material("bare", "#343534", 0.6)
        under["noao"] = 1
        me = new[1].data
        me.materials.append(under)
        for f in me.polygons:
            if f.normal.z < -0.9:
                f.material_index = len(me.materials) - 1
        mark(f"lid_rl{unit}", new[1])
    return out


def bays(m, plain):
    """What the drives leave behind: the fixed length of each slide on the sides of the rack."""
    k = pb.Kit(plain, {})
    for dx, dz in AT:
        z = lay.RL[4] + 98 + dz
        for x in (-488.8, -35.3):
            k.bar(x + dx, x + dx + 1.3, -336, 304, z, z + 38, "steel")
    return [k.make("fill_slides", m["paint"])]
