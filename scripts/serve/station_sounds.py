"""GET /sounding/<station>: whether what stands beside a machine makes music now.

The 3D hall plays a machine's music to the whole room (spa/src/museum/useRoomSound.ts), and
for that it keeps a session open, which keeps the machine awake. An awake Atari ST takes most
of a core, so the hall asks here first. This only reads a file: it wakes nothing.

    {"sounding": true}

The file is the display of the synthesizer (SH_DISPLAY_TEXT, streamhost display_text.rs), where a
block marks each part that sounds. The display of a machine asleep in the middle of a song keeps
its blocks, so there must also have been a change of late: the first question after a pause is
answered with no, and the next one tells.

The gate is that of /prints: whoever may use the machine may hear it.
"""

from __future__ import annotations

import os
import threading
import time

try:
    import mfp_route
except ImportError:  # pragma: no cover - import shape only
    from serve import mfp_route

STATIONS = os.environ.get("STATIONS_DIR", "/data/vms/streamhost/stations")
#: The file of the display, and how many characters it has.
DISPLAYS = {"atarist": ("mt32.lcd", 20)}
PREFIX = "/sounding/"
BLOCK = 1
LOOK_S = 0.7
#: Music changes the display several times a second; a slow chord may stand a while.
STANDS_S = 12.0
LIMIT = (2.0, 10.0)

mfp_route.LIMITS.setdefault("station-sounds", LIMIT)


class Display:
    """What a display showed when it was last looked at, and when that was seen to change."""

    def __init__(self):
        self.looked = self.changed = float("-inf")
        self.text = b""
        self.blocks = False

    def saw(self, text: bytes, now: float) -> bool:
        if now - self.looked > STANDS_S:
            self.changed, self.blocks = float("-inf"), False  # nobody knows when it changed since
        elif text != self.text:
            self.changed, self.blocks = now, BLOCK in text or BLOCK in self.text
        self.looked, self.text = now, text
        return self.sounds(now)

    def sounds(self, now: float) -> bool:
        return self.blocks and now - self.changed <= STANDS_S


_lock = threading.Lock()
_seen = {station: Display() for station in DISPLAYS}


def sounding(station: str) -> bool:
    if station not in DISPLAYS:
        return False
    file, length = DISPLAYS[station]
    display = _seen[station]
    with _lock:
        now = time.monotonic()
        if now - display.looked < LOOK_S:
            return display.sounds(now)
        try:
            with open(os.path.join(STATIONS, station, file), "rb", buffering=0) as f:
                text = f.read(length)
        except OSError:
            text = b""
        return display.saw(text, now)


def dispatch(handler, path, auth, session_token, buckets=None):
    """Answers a path under PREFIX."""
    who, err = mfp_route._who(handler, auth, session_token)
    if err:
        return mfp_route._reply(handler, *err)
    if not (buckets or mfp_route.BUCKETS).allow(who, "station-sounds"):
        return mfp_route._rate_limited(handler)
    station = path[len(PREFIX) :]
    if station not in DISPLAYS:
        return mfp_route._reply(handler, 404, {"error": "no such sound"})
    return mfp_route._reply(handler, 200, {"sounding": sounding(station)})
