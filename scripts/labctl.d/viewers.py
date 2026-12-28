"""Is anybody using a station? The one place that reads it from the daemon's journal.

kh-viewers prints it for a person or a script, fleet-rollout-probe.sh imports it. A
wrong "free" puts a repair on top of a visitor, so whatever is not known counts as busy.
"""

import os
import subprocess
import threading
import time
from concurrent.futures import ThreadPoolExecutor

SESSION_LINES = (
    r"SESSION_ACCEPTED|SESSION_ENDED|WebRTC session lease (started|ended)|^\[streamhost\] tile=|-> guest paused"
)
STATIONS = "/data/vms/streamhost/stations"
RECENT_S = 600  # a visitor who reloads the page, or is about to come back


def journal(name, *more):
    return ["journalctl", "-u", "streamhost@%s.service" % name, "-r", "--no-pager", *more]


def busy_from(newest_first):
    """None when the lines end before they settle it.

    A browser often opens two connections and closes one, so the last line alone says
    nothing: every end is paired with a start.
    """
    ended = 0
    for line in newest_first:
        if "SESSION_ENDED" in line or "lease ended" in line:
            ended += 1
        elif "SESSION_ACCEPTED" in line or "lease started" in line:
            if not ended:
                return True
            ended -= 1
        else:  # a fresh daemon, or one that saw no sessions for its grace
            return False
    return None


def session_activity(name):
    """Is a visitor connected RIGHT NOW. None: the journal did not answer, nothing is known.

    The journal is read from its end backwards, session lines only, up to the first one
    that settles it: a start without its end, or a line that says nobody was there. A
    visitor may have come an hour ago, so no number of lines is enough to look at.
    """
    try:
        argv = journal(name, "-g", SESSION_LINES, "-o", "cat")
        with subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True) as lines:
            stop = threading.Timer(60, lines.kill)
            stop.start()
            busy = busy_from(lines.stdout)
            if busy is None:  # the journal ended by itself, or was cut off
                busy = None if lines.wait() < 0 else False
            stop.cancel()
            lines.kill()
            return busy
    except OSError:
        return None


def last_left(name, recent=RECENT_S):
    """Seconds since a visitor left, None when nobody did in the last `recent` seconds."""
    argv = journal(name, "-g", "SESSION_ENDED|lease ended", "-n", "1", "-o", "short-unix", "--since", "-%ds" % recent)
    out = subprocess.run(argv, capture_output=True, text=True, timeout=60).stdout
    stamps = [line.split()[0] for line in out.splitlines() if "SESSION_ENDED" in line or "lease ended" in line]
    return time.time() - float(stamps[0]) if stamps else None


def at_work(name, wake="/run/streamhost/wake"):
    """Does something hold its wake lease: a fax call, a printing, a driver? It is as busy as with a visitor."""
    try:
        return time.time() - os.stat("%s/%s.lease" % (wake, name)).st_mtime < 90  # LEASE_TTL of idle.rs
    except OSError:
        return False


def verdict(name, stations=STATIONS):
    """ "free <name>", or "BUSY <name>: <why>"."""
    if not os.path.isdir(os.path.join(stations, name)):
        return "BUSY %s: no such station, so nothing is known" % name
    connected = session_activity(name)
    if connected is None:
        return "BUSY %s: the journal did not answer, so nothing is known" % name
    if connected:
        return "BUSY %s: a visitor is connected" % name
    try:
        left = last_left(name)
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return "BUSY %s: the journal did not answer, so nothing is known" % name
    if left is not None:
        return "BUSY %s: a visitor left %d s ago" % (name, left)
    return "free %s" % name


def verdicts(names):
    with ThreadPoolExecutor(8) as pool:
        return list(pool.map(verdict, names))
