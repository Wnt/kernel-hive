"""What lights on the SGI Indy set (docs/lab/HQ-LIVE-PARTS.md): the lamp in the light slot by the power button, the seven lamps
in the control strip of the monitor and the lock lamps of the keyboard. Sources: sources.md, "Lamps and parts that open".

Nothing opens: the diskette drive (a floptical) was an option, and this Indy does not have it; the slot in the right flank of the
lid is there on every machine. The drawing code in sgi.py and sgi_input.py marks the lamps with `tag`.
"""

from machines.shared.ibm_live import gather

LIT = "#b4e61e"  # off the lit power lamp and the lit Num Lock lamp in photos

LAMPS = {
    "lamp_power": {"on": LIT, "amber": "#ffa31a", "red": "#ff2a18"},
    "lamp_monitor": {"on": "#6fdc2e"},
    "lamp_saving": {"on": "#ffa31a"},
    **{f"lamp_adjust_{i}": {"on": "#6fdc2e"} for i in range(5)},
    "lamp_num": {"on": LIT},
    "lamp_caps": {"on": LIT},
    "lamp_scroll": {"on": LIT},
}


def controls(groups):
    return gather(groups, LAMPS, {})


__all__ = ["controls"]
