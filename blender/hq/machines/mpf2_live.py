"""What lights on the Multitech MPF-II: the lamp on the computer's lid, the lamp of its power supply, and the television's mark.
Nothing on the set opens: the cartridge slot is an open one. docs/lab/HQ-LIVE-PARTS.md; mpf2.sources.md, "Lamps and parts that open".
"""

from commodore_live import named

RED = "#ff2a35"


def middle(parts):
    co = [v.co for o in parts for v in o.data.vertices]
    return tuple((min(c[i] for c in co) + max(c[i] for c in co)) / 2 for i in range(3))


def controls(top, psu):
    """The placed parts of the lid and of the supply."""
    out = {}
    for key, group, obs, name in (("lamp_power", "system", top, "lamp"), ("lamp_supply_0", "psu", psu, "psulamp")):
        parts = named(obs, name)
        out[key] = {"of": group, "parts": parts, "at": middle(parts), "on": RED}
    return out
