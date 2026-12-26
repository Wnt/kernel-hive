"""What works on the PDP-7: every lamp of the operator's console and of the indicator panel, the plain switches under the registers, the
two controls of the tape reader (docs/lab/HQ-LIVE-PARTS.md). Sources: pdp7.sources.md, "Lamps and switches".

Bits have DEC's numbers: 0 is the leftmost and most significant one, 17 the last. PC and MA have 15 bits, 3 to 17. The link is `link_0`,
because plain `link` is the lamp of a network."""

import math

LIT = "#ffcf94"  # an incandescent bulb behind a white lens, from the running machine


def bits(name, n, first=0):
    return [f"{name}_{i}" for i in range(first, first + n)]


# row by row, in the order of pdp7_layout.LAMPS and ILAMPS
CONSOLE = [
    bits("mb", 18),
    bits("ac", 18),
    bits("mq", 18),
    ["link_0", "pie", "run", "fetch", "defer", "execute", "break", *bits("ir", 4)],
    bits("pc", 15, 3),
    bits("ma", 15, 3),
]
INDICATOR = [
    bits("break_started", 16),  # printed in octal: 0 to 7, 10 to 17
    bits("channel_on", 16),
    ["tt_flag", *bits("tt_buffer", 8)],
    ["ptp_act", "ptp_binary", "ptp_flag", *bits("ptp_buffer", 8)],
    ["read_1", "read_2", "inh", "write_1", "write_2", "ptr_run", "ptr_binary", "ptr_flag"],
    bits("ptr_buffer", 18),
]
SWITCHED = ("trap", "extend", "single_step", "single_inst", "repeat", "power")  # lamps beside a switch

THROW = 2 * math.degrees(math.atan2(0.42 * 12, 11.1))  # from down to up, see pdp7_front.toggle
FLIP = {"axis": (1, 0, 0), "deg": -round(THROW, 1), "time": 0.12}
LEVERS = {
    "lever_trap": {"name": "TRAP switch", "open": FLIP},
    "lever_extend": {"name": "EXTEND switch", "open": FLIP},
    "lever_punch": {"name": "PUNCH switch", "open": FLIP},
    "lever_single_step": {"name": "SINGLE STEP switch", "open": FLIP},
    "lever_single_inst": {"name": "SINGLE INST switch", "open": FLIP},
    "lever_repeat": {"name": "REPEAT switch", "open": FLIP},
    "lever_reader_power": {"name": "Tape reader POWER ON switch", "open": FLIP},
    "lever_reader_load": {"name": "READY/LOAD lever", "open": {"axis": (0, 1, 0), "deg": 50, "time": 0.3}},
}
LAMPS = [f"lamp_{n}" for row in (*CONSOLE, *INDICATOR, SWITCHED) for n in row]
FOOT = 6  # corners of the ring in which a lever begins: its middle is the pivot


def mark(name, *obs):
    """These objects are (part of) the control `name`."""
    for ob in obs:
        ob["control"] = name
    return list(obs)


def controls(groups):
    """The kit's "controls" from the marked objects of {group: objects}, when everything stands in its place."""
    found = {}
    for group, obs in groups.items():
        for ob in obs:
            if name := ob.pop("control", None):
                found.setdefault(name, (group, []))[1].append(ob)
    out = {}
    for name, about in (LEVERS | {n: {"on": LIT} for n in LAMPS}).items():
        group, obs = found.pop(name)
        co = [v.co for v in obs[0].data.vertices]
        if "open" in about:
            at = tuple(sum(c[i] for c in co[:FOOT]) / FOOT for i in range(3))
        else:
            at = tuple((min(c[i] for c in co) + max(c[i] for c in co)) / 2 for i in range(3))
        out[name] = {"of": group, "parts": obs, "at": at, **about}
    assert not found, found
    return out
