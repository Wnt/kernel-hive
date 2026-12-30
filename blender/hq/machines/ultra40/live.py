"""What works on the Sun Ultra 40 set: its lamps and two buttons (docs/lab/HQ-LIVE-PARTS.md). Sources: sources.md.

The front has one lamp only. Of the two network ports the lower one is port 0, so its lamps come first.
"""

from machines.ultra45 import live as ultra45_live

TABLE = dict(ultra45_live.TABLE)
NETWORK = (
    ("net_1", "lanamber", 12.6),
    ("link_1", "langreen", 2.0),
    ("net", "lanamber", -2.0),
    ("link", "langreen", -12.6),
)
