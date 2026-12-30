#!/usr/bin/python3 -I
"""The OpenVMS machine stops and runs with its display.

pause-follow.py LEADER.sock FOLLOWER.sock

streamhost pauses the QEMU whose QMP socket it knows, and here that is the display
(the bridge). This program has a monitor of its own on the display, hears its
STOP and RESUME, and does the same to the OpenVMS QEMU at once. Whoever stops or
continues the display (streamhost, labctl), the machine goes with it.

The follower's socket serves one client, so it is held only for the length of a
command. Both are compared every CHECK_SECS, which repairs a command that failed.
Whenever this program ends, the machine is left running.
"""

import json
import signal
import socket
import sys
import time

CHECK_SECS = 5.0
REPLY_SECS = 2.0


class Qmp:
    """One QMP connection."""

    def __init__(self, path):
        self.buf = b""
        self.events = []
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.settimeout(REPLY_SECS)
        try:
            self.sock.connect(path)
            self.message(REPLY_SECS)  # the greeting
            self.command("qmp_capabilities")
        except BaseException:
            self.sock.close()
            raise

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.sock.close()

    def message(self, wait):
        """The next message; TimeoutError when none comes, EOFError when QEMU is gone."""
        self.sock.settimeout(wait)
        while b"\n" not in self.buf:
            data = self.sock.recv(65536)
            if not data:
                raise EOFError("QMP closed")
            self.buf += data
        line, self.buf = self.buf.split(b"\n", 1)
        return json.loads(line)

    def command(self, name):
        self.sock.sendall(json.dumps({"execute": name}).encode() + b"\n")
        while True:
            reply = self.message(REPLY_SECS)
            if "event" in reply:
                self.events.append(reply["event"])
            elif "error" in reply:
                raise OSError(f"{name}: {reply['error'].get('desc')}")
            else:
                return reply["return"]

    def running(self):
        return bool(self.command("query-status")["running"])


def follow(path, running):
    """Make the QEMU at `path` run or stop; True when it had to change."""
    with Qmp(path) as qmp:
        if qmp.running() == running:
            return False
        qmp.command("cont" if running else "stop")
        return True


def attempt(path, running, seen):
    try:
        if follow(path, running):
            verb = "runs" if running else "is stopped"
            print(
                f"pause-follow: OpenVMS {verb}, {(time.monotonic() - seen) * 1000:.0f} ms after its display", flush=True
            )
        return True
    except (OSError, EOFError, ValueError) as e:
        print(f"pause-follow: {path}: {e}; trying again", flush=True)
        return False


def main(leader_path, follower_path):
    with Qmp(leader_path) as leader:
        want, done = leader.running(), False
        seen = time.monotonic()
        while True:
            # Events that came while a command waited for its reply are answered by the
            # command itself: query-status is newer than they are.
            leader.events.clear()
            if not done:
                done = attempt(follower_path, want, seen)
            try:
                event = leader.message(CHECK_SECS if done else 0.1).get("event")
            except TimeoutError:
                want, done, seen = leader.running(), False, time.monotonic()
                continue
            if event in ("STOP", "RESUME"):
                want, done, seen = event == "RESUME", False, time.monotonic()


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    try:
        main(*sys.argv[1:3])
    except (OSError, EOFError) as e:
        print(f"pause-follow: the display: {e}", flush=True)
    finally:
        try:
            follow(sys.argv[2], True)
        except (OSError, EOFError, ValueError):
            pass  # the machine is gone too
