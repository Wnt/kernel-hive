#!/usr/bin/env python3
"""Watches labhost during a load test and says when it must stop. See README.md beside this.

Runs on CT950. One `ssh lab` stays open and tells every second how labhost is; this writes it to
a file, and answers load.mjs on the home network: /status, /files (what a visitor loads first),
/step (which step is on, for the record). It takes nothing else and changes nothing.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

SERVE = Path("/data/vms/streamhost/serve")
STALE_SECS = 5

#: Sent to `python3 -` on labhost: one JSON line a second.
AGENT = r"""
import glob, json, re, sqlite3, subprocess, time
SLICE = "/sys/fs/cgroup/system.slice/system-streamhost.slice/"
def psi(path):
    out = {}
    for line in open(path):
        kind, *rest = line.split()
        out[kind] = int(rest[-1].split("=")[1])
    return out
def net(name):
    for line in open("/proc/net/dev"):
        if line.strip().startswith(name + ":"):
            return int(line.split(":")[1].split()[8])
    return 0
def main(unit):
    r = subprocess.run(["systemctl", "show", "-p", "MainPID", "--value", unit], capture_output=True, text=True)
    return int(r.stdout or 0)
def cpu(pid):
    try:
        f = open(f"/proc/{pid}/stat").read().rsplit(")", 1)[1].split()
        return (int(f[11]) + int(f[12])) / 100
    except OSError:
        return 0
def emulators():
    "Of the running emulators' threads: how long they ran, and how long they waited for a CPU."
    ran = waited = 0
    for procs in glob.glob(SLICE + "*/cgroup.procs"):
        for pid in open(procs).read().split():
            for sched in glob.glob(f"/proc/{pid}/task/*/schedstat"):
                try:
                    a, b, _ = open(sched).read().split()
                    ran += int(a); waited += int(b)
                except (OSError, ValueError):
                    pass
    return ran, waited
def stations():
    "Of the running stations: how much CPU they used, and how long each waited for more."
    used = waited = 0
    for group in glob.glob(SLICE + "*.service"):
        try:
            used += int(open(group + "/cpu.stat").readline().split()[1])
            waited += psi(group + "/cpu.pressure")["some"]
        except (OSError, ValueError, KeyError):
            pass
    return used, waited
def read():
    ticks = [int(n) for n in open("/proc/stat").readline().split()[1:9]]
    mem = dict(l.split(":", 1) for l in open("/proc/meminfo"))
    return {"t": time.time(), "ticks": sum(ticks), "idle": ticks[3] + ticks[4], "host": psi("/proc/pressure/cpu"),
            "memory": psi("/proc/pressure/memory"), "machines": psi(SLICE + "cpu.pressure"),
            "free": int(mem["MemAvailable"].split()[0]) / 1048576, "up": net(UPLINK),
            "web": cpu(WEB), "tunnel": cpu(TUNNEL),
            "emulators": emulators(), "stations": stations()}
def visitors():
    try:
        db = sqlite3.connect("file:/data/vms/streamhost/serve/state/visits.db?mode=ro", uri=True)
        since = (time.time() - 90,)
        return db.execute("SELECT count(*) FROM visit WHERE kind='visitor' AND last>?", since).fetchone()[0]
    except sqlite3.Error:
        return -1
def ping():
    r = subprocess.run(["ping", "-c1", "-W1", "1.1.1.1"], capture_output=True, text=True)
    m = re.search(r"time=([\d.]+)", r.stdout)
    return float(m[1]) if m else None
route = subprocess.run(["ip", "route", "get", "1.1.1.1"], capture_output=True, text=True).stdout
UPLINK = re.search(r"dev (\S+)", route)[1]
try:
    UPLINK = next(p.split("/")[-1] for p in glob.glob(f"/sys/class/net/{UPLINK}/brif/nic*"))
except StopIteration:
    pass
WEB, TUNNEL = main("osgallery-https"), main("forwarder-agent")
a = read()
while True:
    time.sleep(1)
    b = read()
    s = b["t"] - a["t"]
    share = lambda x, y: round((y - x) / s / 1e4, 1)
    ran, waited = (y - x for x, y in zip(a["emulators"], b["emulators"]))
    used, stood = (y - x for x, y in zip(a["stations"], b["stations"]))
    busy = 1 - (b["idle"] - a["idle"]) / max(1, b["ticks"] - a["ticks"])
    print(json.dumps({
        "t": round(b["t"], 1), "cpu": round(100 * busy, 1),
        "hostWait": share(a["host"]["some"], b["host"]["some"]),
        "machinesWait": share(a["machines"]["some"], b["machines"]["some"]),
        "machinesStall": share(a["machines"]["full"], b["machines"]["full"]),
        "stationsUse": round(used / 1e6 / s, 2), "stationsDelay": round(100 * max(0, stood) / max(1, used + stood), 1),
        "emulatorDelay": round(100 * max(0, waited) / max(1, ran + waited), 1),
        "memoryWait": share(a["memory"]["some"], b["memory"]["some"]), "freeGB": round(b["free"], 1),
        "upMbit": round((b["up"] - a["up"]) * 8 / 1e6 / s, 1), "webCpu": round(100 * (b["web"] - a["web"]) / s),
        "tunnelCpu": round(100 * (b["tunnel"] - a["tunnel"]) / s), "pingMs": ping(), "visitors": visitors(),
    }), flush=True)
    a = b
"""


def edge_totals(doc: dict) -> dict:
    """The edge's running totals from its own /proc files (forwarder, internal/server/edge.go)."""
    ticks = [int(n) for n in doc["stat"].split()[1:9]]
    net = [line.split(":")[1].split() for line in doc["net/dev"].splitlines() if re.match(r"\s*(eth|en)\w+:", line)]
    disks = [line.split() for line in doc["diskstats"].splitlines()]
    disks = [d for d in disks if re.fullmatch(r"(vd|sd)[a-z]+|nvme\d+n\d+", d[2])]
    free = re.search(r"MemAvailable:\s*(\d+)", doc["meminfo"])
    return {
        "t": doc["t"],
        "ticks": sum(ticks),
        "idle": ticks[3] + ticks[4],
        "steal": ticks[7],
        "in": sum(int(n[0]) for n in net),
        "out": sum(int(n[8]) for n in net),
        "disk": sum(int(d[5]) + int(d[9]) for d in disks) * 512,
        "free": int(free[1]) // 1024 if free else 0,
        "hits": (doc.get("cache") or {}).get("hits", 0),
    }


def edge_between(a: dict, b: dict) -> dict:
    secs, ticks = b["t"] - a["t"], max(1, b["ticks"] - a["ticks"])
    out = {
        "edgeCpu": round(100 - 100 * (b["idle"] - a["idle"]) / ticks, 1),
        "edgeSteal": round(100 * (b["steal"] - a["steal"]) / ticks, 1),
        "edgeFreeMB": b["free"],
        "edgeHits": b["hits"] - a["hits"],
    }
    for name, key in (("edgeInMbit", "in"), ("edgeOutMbit", "out"), ("edgeDiskMbit", "disk")):
        out[name] = round((b[key] - a[key]) * 8 / 1e6 / secs, 1)
    return out


class Watch:
    def __init__(self, args):
        self.args, self.lock = args, threading.Lock()
        self.last, self.heard, self.step = {}, 0.0, ""
        self.strikes: dict[str, int] = {}
        self.why = ""
        self.edge: dict = {}
        self.log = Path(args.out).open("a", encoding="utf-8")  # noqa: SIM115 - open as long as the watch

    def follow_edge(self) -> None:
        """Every two seconds. The edge answers the home network alone; without it the test goes on."""
        was = None
        while True:
            try:
                with urllib.request.urlopen(f"https://{self.args.edge}/__forwarder/v1/edge", timeout=3) as answer:
                    now = edge_totals(json.load(answer))
                self.edge = edge_between(was, now) if was and now["t"] > was["t"] else {}
                was = now
            except (OSError, ValueError, KeyError, IndexError):
                self.edge, was = {}, None
            time.sleep(2)

    def follow(self) -> None:
        run = subprocess.Popen(["ssh", "lab", "python3 -"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        run.stdin.write(AGENT)
        run.stdin.close()
        for line in run.stdout:
            now = {**json.loads(line), **self.edge}
            with self.lock:
                self.last, self.heard = now, time.time()
                self._judge(now)
                self.log.write(json.dumps({**now, "step": self.step}) + "\n")
                self.log.flush()
        self.heard = 0.0

    def _judge(self, now: dict) -> None:
        """One bad second is chance; three in a row are not."""
        limits = self.args
        bad = {
            f"labhost's CPU is over {limits.cpu} %": now["cpu"] > limits.cpu,
            f"home sends over {limits.up} Mbit/s": now["upMbit"] > limits.up,
            "the home line is slow for others": now["pingMs"] is None or now["pingMs"] > limits.ping,
            "a real visitor is in the museum": now["visitors"] > limits.visitors or now["visitors"] < 0,
        }
        for why, is_bad in bad.items():
            self.strikes[why] = self.strikes.get(why, 0) + 1 if is_bad else 0
        self.why = next((why for why, n in self.strikes.items() if n >= 3), "")

    def status(self) -> dict:
        with self.lock:
            why = self.why if time.time() - self.heard < STALE_SECS else "labhost does not answer"
            return {"ok": not why, "why": why, **self.last}


def first_files(release: str) -> list[str]:
    """What a phone loads before it shows the hall: the biggest of it, by the published release."""
    hall = SERVE / "webroot" / "hall" / release
    names = ["tour.json", "aula.json", "aula.bin.gz", "phone/aula-light.webp", "phone/atlas.webp"]
    names += [f"hq/{p.name}" for p in sorted(hall.glob("hq/*.far.glb.gz"))[:8]]
    return [f"/hall/{release}/{n}" for n in names if (hall / n).is_file()]


def serve(watch: Watch, files: list[str], port: int) -> None:
    class Answer(BaseHTTPRequestHandler):
        def do_GET(self):
            url = urlparse(self.path)
            if url.path == "/step":
                asked = parse_qs(url.query)
                step = "-".join(asked.get(k, [""])[0] for k in ("kind", "n"))
                if re.fullmatch(r"[a-z]{1,10}-\d{1,5}", step):
                    watch.step = step
            doc = {"/status": watch.status, "/files": lambda: {"files": files}, "/step": lambda: {"ok": True}}.get(
                url.path
            )
            body = json.dumps(doc() if doc else {"error": "not found"}).encode()
            self.send_response(200 if doc else 404)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *_):
            pass

    ThreadingHTTPServer(("0.0.0.0", port), Answer).serve_forever()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", type=int, default=8791)
    ap.add_argument("--edge", default="kernelhive.fi", help="the museum's host, whose edge tells its load")
    ap.add_argument("--out", default="load-test-watch.jsonl")
    ap.add_argument("--cpu", type=float, default=85, help="stop above this CPU use of labhost, percent")
    ap.add_argument("--up", type=float, default=400, help="stop above this much sent from home, Mbit/s")
    ap.add_argument("--ping", type=float, default=80, help="stop when the home line answers slower than this, ms")
    ap.add_argument("--visitors", type=int, default=0, help="go on with this many real visitors in the museum")
    args = ap.parse_args()
    release = json.loads((Path(__file__).parents[3] / "spa/src/museum/hall/release.json").read_text())["version"]
    files = first_files(release)
    if not files:
        sys.exit(f"watch: the hall's release {release} is not published")
    watch = Watch(args)
    threading.Thread(target=watch.follow, daemon=True).start()
    threading.Thread(target=watch.follow_edge, daemon=True).start()
    serve(watch, files, args.port)
    return 0


if __name__ == "__main__":
    sys.exit(main())
