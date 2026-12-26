"""What works on the 7151 console (docs/lab/HQ-LIVE-PARTS.md): its lamps by IBM's bit numbers, the lit caps and the door of the customer
engineer's panel. Sources: ibm7094.sources.md, "Lamps and parts that open"."""

from machines.ibm7094_kit import LIT

CLEAR, YELLOW, RED = LIT, "#ffd84a", "#ff3b24"


def bits(name, n, first):
    return [f"{name}_{i}" for i in range(first, first + n)]


BOX = [bits(f"index_{c}", 15, 3) for c in "defg"]
UPPER = [bits(f"index_{c}", 15, 3) for c in "abc"]
STATUS = ["trap", "simulate", "accumulator_overflow", "quotient_overflow", "read_write_select", "divide_check"]
FLAGS = bits("sense", 4, 1)
INSTRUCTION = ["instruction_s", *bits("instruction", 17, 1)]
COUNTER = bits("counter", 15, 21)
STORAGE = ["storage_s", *bits("storage", 35, 1)]
ACCUMULATOR = ["accumulator_s", "accumulator_q", "accumulator_p", *bits("accumulator", 35, 1)]
MQ = ["mq_s", *bits("mq", 35, 1)]
CHANNEL = [
    [f"{w}_{c}" for c in "abcdefgh"] for w in ("channel_busy", "command_trap", "tape_check_trap", "channel_tape_check")
]
CAPS = {"program_stop": RED, "io_check": "#fff3d6", "ready": "#fff3d6", "automatic": YELLOW}
STRIP = {
    "power": RED,
    "mod_check_plus_6": YELLOW,
    "mod_check_minus_12": YELLOW,
    "cpr_power_check": YELLOW,
    "io_power_check": YELLOW,
    "console_power": RED,
}
# the customer engineer's panel behind its door, row by row
CE = [
    [f"address_{i}" for i in (3, 6, 9, 12, 15)],
    [f"address_{i}" for i in (4, 7, 10, 13, 16)],
    [f"address_{i}" for i in (5, 8, 11, 14, 17)],
    ["cycle_i", "cycle_l", "cycle_e", "cycle_b", "mult_time_error"],
    ["tally_1", "tally_2", "tally_3", "ce_dp2", "ce_dp1"],
    ["carry", "fp", "carry_9", "acc_9p", "carry_q"],
    ["master_stop", "end_operation", "diag_mode", "overlap_mode", "ce_ii"],
]


def about(name):
    from machines import ibm7094_layout as lay

    if name.startswith("lamp_"):
        return {"on": (CAPS | STRIP).get(name[5:], CLEAR)}
    if name == "door_ce":
        s = lay.UP
        x, v = lay.CE[1] - lay.C, 160
        at = (x, lay.FOOT[0] + s[1] * v - 8, lay.FOOT[1] + s[2] * v + 2)
        return {"at": at, "name": "Door of the customer engineer's panel", "open": {"axis": s, "deg": 118, "time": 1.1}}
    raise KeyError(name)
