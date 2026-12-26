"""What works on the PDP-1: the 119 lamps of the operator panel, the 49 of the in-out panel above it, and the plain switches beside
the lamps (docs/lab/HQ-LIVE-PARTS.md). Sources: pdp1.sources.md, "Lamps and switches".

Bits have DEC's numbers: 0 is the leftmost and most significant one, 17 the last. The program counter and the memory address have 12
bits, 6 to 17; bits 2 to 5 are their extensions, the EPC and EMA of the manual. Order: row by row, as the emulator tells them."""

import math

LIT = "#ffb75a"  # an incandescent bulb behind a cream lens, from a photo of the running machine


def bits(name, n, first=0):
    return [f"{name}_{i}" for i in range(first, first + n)]


REGISTERS = {
    "pc": bits("pc", 16, 2),
    "ma": bits("ma", 16, 2),
    "mb": bits("mb", 18),
    "ac": bits("ac", 18),
    "io": bits("io", 18),
}
STATUS = (
    "run",
    "cycle",
    "defer",
    "hs_cycle",
    "brk_ctr_1",
    "brk_ctr_2",
    "overflow",
    "read_in",
    "seq_break",
    "extend",
    "io_halt",
    "io_comds",
    "io_sync",
)
MODES = ("power", "single_step", "single_inst")
SENSE, FLAGS, IR = bits("sense", 6, 1), bits("flag", 6, 1), bits("ir", 5)
# the in-out panel, row by row as in pdp1_art.header_lamps()
HEADER = [
    bits("ptr_buffer", 18),
    [
        "ptr_binary",
        "ptr_nac",
        "ptr_rc_1",
        "ptr_rc_2",
        "ptr_clutch",
        "mem_read",
        "mem_strobe",
        "mem_inhibit",
        "mem_write",
    ],
    ["tyi_status", "tyo_black", "tyo", "tyo_nac", *bits("tyi_buffer", 6, 12)],
    [*bits("ptp_buffer", 8, 1), "ptp_on", "ptp_nac", "defer_2", "ov_2"],
]
LAMPS = [n for row in (*REGISTERS.values(), STATUS, MODES, SENSE, FLAGS, IR, *HEADER) for n in row]

THROW = round(2 * math.degrees(math.atan(0.42)), 1)  # from one side to the other, see pdp1_console.toggle
UP = {"axis": (1, 0, 0), "deg": -THROW, "time": 0.12}


def left(down):
    """To the left on a panel whose slope runs along `down`."""
    return {"axis": down, "deg": THROW, "time": 0.12}


def levers(down):
    out = {
        f"lever_{n}": {"name": f"{t} switch", "open": left(down)}
        for n, t in zip(MODES[1:], ("SINGLE STEP", "SINGLE INST."), strict=True)
    }
    out |= {f"lever_{n}": {"name": f"SENSE SWITCH {i}", "open": UP} for i, n in enumerate(SENSE, 1)}
    return out | {"lever_extend": {"name": "EXTEND switch", "open": UP}}


FOOT = 6  # corners of the ring in which a lever begins: its middle is the pivot


def mark(name, *obs):
    """These objects are (part of) the control `name`."""
    for ob in obs:
        ob["control"] = name
    return list(obs)


def controls(groups, down):
    """The kit's "controls" from the marked objects of {group: objects}, when everything stands in its place."""
    found = {}
    for group, obs in groups.items():
        for ob in obs:
            if name := ob.pop("control", None):
                found.setdefault(name, (group, []))[1].append(ob)
    out = {}
    for name, about in (levers(down) | {f"lamp_{n}": {"on": LIT} for n in LAMPS}).items():
        group, obs = found.pop(name)
        co = [v.co for v in obs[0].data.vertices]
        if "open" in about:
            at = tuple(sum(c[i] for c in co[:FOOT]) / FOOT for i in range(3))
        else:
            at = tuple((min(c[i] for c in co) + max(c[i] for c in co)) / 2 for i in range(3))
        out[name] = {"of": group, "parts": obs, "at": at, **about}
    assert not found, found
    return out
