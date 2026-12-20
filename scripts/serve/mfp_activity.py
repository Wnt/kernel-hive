"""GET /mfp/<station>/api/activity?since=<seq> — what the printer's mechanism is doing.

The physical-activity feed behind the hpm477 page's printer sounds
(spa/src/ui/device/hpm477/sound/). A small, closed vocabulary of mechanism
events with HOST timestamps:

    {"seq": <latest>, "now": <host epoch s>, "events": [{"seq", "t", "kind", ...}]}

A call without `since` answers the cursor only (a page that opens mid-job does
not replay it), the same contract as /print-activity. `reset: true` says the
cursor the caller holds is not ours (the server restarted): start again.

WHERE THE EVENTS COME FROM (one `Tracker` per station, lazily started):

  * the front end's own `/api/events` (emulator delivery station-7): the engine
    model's page and jam records and, only there, what moves: `engine-start` /
    `engine-stop` (derived from the sheets: the first print command; 4 s after
    the last sheet left, at once on a jam, a door or power) and the scanner
    model's `carriage-*` / `feeder-*` (read once a second, so up to 1 s late; a
    copy started at the panel moves the carriage too). Each record has `wall`,
    the host time the front end read it (at most 0.4 s after it happened). The
    tracker long-polls it (`wait`), so it asks about once a second when idle;
  * the front end's `/api/state` every STATE_EVERY seconds, for documents put
    into or taken out of the feeder (`scanner.feeder.sheets`), the starting
    cursor (`events_seq`) and which launch it is (`supervisor_pid`: a new
    launch numbers its events from 0 again).

There is no fan, polygon or fuser-heater model: the page ties those to
engine-start / engine-stop as a stylisation. The thread stops IDLE_STOP seconds
after the last request, so nobody watching costs nothing; events live in a ring
of RING entries. `_engine_record` is the one place that maps a source record to
kinds; docs/guests/hpm477.md "Printer sounds" has the table.
"""

from __future__ import annotations

import collections
import re
import threading
import time

#: vocabulary -> where it comes from (also the SPA's ActivityKind union).
KINDS = (
    "power-on",  # {"dir": "start"}: the engine peer started (unit powered on)
    "engine-start",  # {"why"} the engine starts turning: motors, fuser drive (derived by the front end)
    "engine-stop",  # {"why": idle|jam|door|power} it stops
    "reserve",  # page reserved in an engine slot
    "pick",  # print command accepted, sheet picked from the tray
    "top",  # the sheet reaches the drum: engine /TOP
    "image-end",  # the video (laser) data of a side ended
    "duplex",  # the sheet goes into the duplexer / is re-fed
    "deliver",  # the sheet left the printer into the output bin
    "release",  # the engine released the slot (paper path empty of that sheet)
    "jam",  # a jam was raised: the paper drive stops
    "jam-clear",
    "door",  # {"door", "open"} an engine door sensor changed
    "tray",  # {"tray", "out"} tray 2 pulled / inserted
    "carriage-start",  # the scanner carriage under the glass moves (scanner model)
    "carriage-stop",
    "feeder-start",  # the document feeder's motor runs
    "feeder-stop",
    "adf-feed",  # {"sheet"} sheet n of the stack reached the feeder's scan window
    "adf-load",  # documents were put into / taken out of the feeder (/api/state)
)

STATE_EVERY = 1.5
IDLE_STOP = 45.0
RING = 256
WAIT = 1  # s a poll of /api/events waits for the next event (the thread's tick)
RETRY = 0.5  # s between polls when the front end does not answer
BATCH_MAX = 500  # events taken from one answer (the route's cap as well)
TOP_AHEAD_MAX = 1.5  # seconds an engine /TOP may be dated after the record that announced it
FEED_MAX_STEP = 2  # sheets the ADF can feed between two state reads
_STATION = re.compile(r"[a-z0-9][a-z0-9-]{0,40}\Z")

_PAGE = {
    "reserved": "reserve",
    "side2-reserved": "reserve",
    "picked": "pick",
    "top": "top",
    "video-ended": "image-end",
    "duplexer": "duplex",
    "refeed": "duplex",
    "delivered": "deliver",
    "released": "release",
}
_JAM = {"jam-raised": "jam", "misprint-raised": "jam", "jam-cleared": "jam-clear"}
_MOVES = {
    "engine-start": "engine-start",
    "engine-stop": "engine-stop",
    "carriage-start": "carriage-start",
    "carriage-stop": "carriage-stop",
    "feeder-start": "feeder-start",
    "feeder-stop": "feeder-stop",
    "feeder-sheet": "adf-feed",
}
_WHY = ("idle", "jam", "door", "power")


def _engine_record(r: dict) -> list[tuple[str, dict]]:
    """One front end event record -> [(kind, fields)]. The only mapping from the source to the vocabulary."""
    d, ev = r.get("dir"), r.get("event")
    slot = {"slot": r["slot"]} if type(r.get("slot")) is int else {}
    if d == "start":
        return [("power-on", {})]
    if d in ("engine", "scanner") and ev in _MOVES:
        f = {}
        if r.get("why") in _WHY:
            f["why"] = r["why"]
        if type(r.get("sheet")) is int:
            f["sheet"] = r["sheet"]
        return [(_MOVES[ev], f)]
    if d == "page" and ev in _PAGE:
        f = dict(slot)
        if ev == "delivered" and type(r.get("sides")) is int:
            f["sides"] = r["sides"]
        vns = r.get("vns")
        if ev == "top" and type(vns) is int and type(r.get("top_at")) is int and r["top_at"] > vns:
            # Logged at the pick with the time the sheet WILL reach the drum: date it ahead.
            f["_ahead"] = min(TOP_AHEAD_MAX, (r["top_at"] - vns) / 1e9)
        return [(_PAGE[ev], f)]
    if d == "jam":
        if ev in ("door-open", "door-closed") and isinstance(r.get("door"), str):
            return [("door", {"door": r["door"][:20], "open": ev == "door-open"})]
        if ev in ("tray-pulled", "tray-inserted"):
            return [("tray", {"tray": 2, "out": ev == "tray-pulled"})]
        if ev in _JAM:
            return [(_JAM[ev], {})]
    return []


def scanner_events(prev: int | None, state: dict) -> list[tuple[str, dict]]:
    """The feeder's sheet count in two /api/state snapshots -> documents put in or taken out (pure). A drop of
    one or two is the feeder feeding (the scanner model's feeder-sheet says that); anything else is a visitor."""
    if not isinstance(state, dict):
        return []
    feeder = (state.get("scanner") or {}).get("feeder") or {}
    sheets = feeder.get("sheets") if type(feeder.get("sheets")) is int else None
    if prev is None or sheets is None or sheets == prev or 0 < prev - sheets <= FEED_MAX_STEP:
        return []
    return [("adf-load", {"sheets": sheets})]


class Tracker:
    """The feed of one station. `fetch_state()` -> the front end's /api/state dict or None;
    `fetch_events(since, wait)` -> its /api/events list or None."""

    def __init__(self, station, fetch_state, fetch_events, clock=time.time, start_thread=True):
        self.station = station
        self.fetch_state = fetch_state
        self.fetch_events = fetch_events
        self.clock = clock
        self.ring: collections.deque = collections.deque(maxlen=RING)
        self.seq = 0
        self.lock = threading.Lock()
        self.last_ask = clock()
        self.cursor = None  # the front end's next event number; None: not known yet
        self.unit = None  # which launch the cursor belongs to (/api/state supervisor_pid)
        self.sheets = None
        self.state_at = 0.0
        self.thread = None
        self.start_thread = start_thread

    # -- the source side ---------------------------------------------------------------------
    def _add(self, kind, fields, t):
        self.seq += 1
        self.ring.append(dict(fields, seq=self.seq, t=round(t, 3), kind=kind))

    def read_state(self, force=False):
        now = self.clock()
        if not force and now - self.state_at < STATE_EVERY:
            return
        self.state_at = now
        st = self.fetch_state()
        if not isinstance(st, dict):
            return
        es, unit = st.get("events_seq"), st.get("supervisor_pid")
        if type(es) is int and (self.cursor is None or unit != self.unit):
            # The first look, or a new launch (its events number from 0 again): start at its present. Never
            # because es < cursor: the shared state answer is up to a second old (mfp_state_cache.py), and
            # stepping back on it replays events already read.
            self.cursor, self.unit = es, unit
        evs = scanner_events(self.sheets, st)
        feeder = (st.get("scanner") or {}).get("feeder") or {}
        self.sheets = feeder.get("sheets") if type(feeder.get("sheets")) is int else None
        with self.lock:
            for kind, fields in evs:
                self._add(kind, fields, now)

    def read_events(self, wait=WAIT) -> bool:
        """One poll of the front end's events; False when it did not answer."""
        if self.cursor is None:
            return False
        got = self.fetch_events(self.cursor, wait)
        if not isinstance(got, list):
            return False
        now = self.clock()
        found = []
        for rec in got[-BATCH_MAX:]:
            if not isinstance(rec, dict) or type(rec.get("seq")) is not int or not isinstance(rec.get("event"), dict):
                continue
            self.cursor = max(self.cursor, rec["seq"] + 1)
            ev = rec["event"]
            wall = ev.get("wall")
            t = float(wall) if type(wall) in (int, float) and abs(wall - now) < 300 else now
            for kind, fields in _engine_record(ev):
                found.append((kind, fields, t + fields.pop("_ahead", 0.0)))
        with self.lock:
            for kind, fields, t in found:
                self._add(kind, fields, t)
        return True

    def tick(self):
        self.read_state(force=self.cursor is None)
        if not self.read_events() and self.start_thread:
            time.sleep(RETRY)  # the front end is not answering: do not spin

    def _run(self):
        while self.clock() - self.last_ask < IDLE_STOP:
            self.tick()
        with self.lock:
            self.thread = None
            self.cursor = None  # the next start begins at the front end's present again

    # -- the caller side ---------------------------------------------------------------------
    def ask(self, since):
        with self.lock:
            self.last_ask = self.clock()
            if self.thread is None and self.start_thread:
                self.sheets = None
                self.thread = threading.Thread(target=self._run, name=f"mfp-activity-{self.station}", daemon=True)
                self.thread.start()
            out = {"seq": self.seq, "now": round(self.clock(), 3), "events": []}
            if since is None:
                return out
            if since > self.seq:
                out["reset"] = True
                return out
            out["events"] = [e for e in self.ring if e["seq"] > since]
            return out


_TRACKERS: dict = {}
_TRACKERS_LOCK = threading.Lock()


def tracker(station, fetch_state, fetch_events):
    with _TRACKERS_LOCK:
        t = _TRACKERS.get(station)
        if t is None:
            t = _TRACKERS[station] = Tracker(station, fetch_state, fetch_events)
        return t


def parse_since(query: str):
    """`since=<seq>` from a raw query string -> (int | None, error | None)."""
    for part in (query or "").split("&"):
        k, _, v = part.partition("=")
        if k == "since":
            if not v.isdigit() or len(v) > 12:
                return None, "since must be a sequence number"
            return int(v), None
    return None, None
