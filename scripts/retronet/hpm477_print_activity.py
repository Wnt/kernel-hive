#!/usr/bin/env python3
"""hpm477-print-activity — which retronet station is printing on hpm477, right now.

The printer's own page records carry no sender (emulator request E6 will add
one), so the hive watches the wire instead. Every byte a station sends the
printer crosses ONE interface on labhost: the printer's persistent tap
(`hpm477rn0`, registry `retronet.link`). This service holds an AF_PACKET socket
on that tap with a kernel BPF filter — TCP to or from the printer's address on
9100 (raw), 515 (LPD) or 631 (IPP), at most SNAPLEN bytes a frame — and turns connections
into jobs:

  * a connection becomes a JOB at its first client payload that IS a job:
    any byte on 9100; LPD command 0x02 ("receive a printer job") on 515, so an
    `lpq` status query is not one; an IPP Print-Job or Send-Document on 631, so
    a CUPS printer-attributes poll is not one;
  * `started` is emitted then, stamped with the SYN's time; `done` when both
    sides have sent FIN, either side RST, or the flow is idle for IDLE_S;
  * the source IP is mapped to a station id through the registry
    (`retronet.address`), re-read when a file changes. An address the registry
    does not know (labhost's own 10.99.0.1, e.g. the /mfp print button or the
    launcher's readiness probe) is not a station and is ignored.

WHY NOT conntrack or the guard chain. `vmbr-rn` is a plain L2 bridge and
`br_netfilter` is not loaded (bridge-nf-call-iptables=0), so station-to-printer
frames never enter netfilter: conntrack has no entry for them, and
`HPM477RN-IN` hooks INPUT, which sees only traffic addressed to labhost. Loading
br_netfilter would push every retronet frame through iptables to answer one
question; a packet socket on the printer's own tap costs nothing for frames
that do not match.

OUTPUT. The last MAX_EVENTS events (none older than KEEP_S) as one JSON
document, replaced atomically: OUT (default /run/hpm477-print-activity/events.json),
read by the HTTPS server's /print-activity route (scripts/serve/print_activity_route.py).
Each event is also one line on stdout, so the journal keeps the history.

PRIVILEGE. The unit runs as a DynamicUser with CAP_NET_RAW and nothing else;
it writes only its own RuntimeDirectory. Guests can send this parser anything,
so it reads fixed header offsets and never more than the captured frame.
"""

from __future__ import annotations

import ctypes
import json
import os
import re
import socket
import struct
import sys
import time
from pathlib import Path

PORTS = {9100: "raw", 515: "lpd", 631: "ipp"}
SNAPLEN = 2048  # a whole Ethernet frame: an IPP body can sit past the HTTP headers in one segment
IDLE_S = 300.0  # a job's connection idle this long is closed by us
UNQUALIFIED_S = 60.0  # a connection that never sent a job is forgotten
MAX_FLOWS = 256
MAX_EVENTS = 200
KEEP_S = 3600.0
IPP_SCAN = 4096  # client bytes inspected for an IPP operation
REGISTRY_EVERY_S = 30.0

# An IPP request: version (1.0-2.2), operation id, request id, then the
# operation-attributes group whose first attribute is always attributes-charset.
_IPP_OP = re.compile(rb"[\x01\x02][\x00-\x02]\x00([\x00-\xff])[\x00-\xff]{4}\x01\x47\x00\x12attributes-charset")
IPP_JOB_OPS = {0x02, 0x06}  # Print-Job, Send-Document

ETH_P_ALL = 0x0003
SO_ATTACH_FILTER = 26
TH_FIN, TH_SYN, TH_RST, TH_ACK = 0x01, 0x02, 0x04, 0x10


# ---- registry -------------------------------------------------------------------
def load_registry(directory: Path) -> tuple[dict[str, str], str | None, str | None]:
    """-> (retronet address -> station id, printer address, printer tap).

    The printer is the row with an `mfp` block whose retronet planes include
    `print`; its tap is the first word after "tap" in `retronet.link`."""
    by_ip: dict[str, str] = {}
    printer_addr = printer_tap = None
    for f in sorted(directory.glob("*.json")):
        try:
            row = json.loads(f.read_text())
        except (OSError, ValueError):
            continue
        rn = row.get("retronet") if isinstance(row, dict) else None
        if not isinstance(rn, dict):
            continue
        addr, sid = rn.get("address"), row.get("id")
        if not (isinstance(addr, str) and isinstance(sid, str)):
            continue
        if row.get("mfp") and "print" in (rn.get("planes") or []):
            printer_addr = addr
            m = re.search(r"\btap (\S+)", str(rn.get("link") or ""))
            printer_tap = m.group(1) if m else None
            continue
        by_ip[addr] = sid
    return by_ip, printer_addr, printer_tap


# ---- the kernel filter ----------------------------------------------------------
def bpf_program(printer_addr: str) -> list[tuple[int, int, int, int]]:
    """`tcpdump -dd -s 2048 'ip and tcp and host <printer> and (port 9100 or port 515 or port 631)'`
    on an Ethernet link, with the printer's address put into the two host tests."""
    a = struct.unpack("!I", socket.inet_aton(printer_addr))[0]
    return [
        (0x28, 0, 0, 0x0000000C),
        (0x15, 0, 18, 0x00000800),
        (0x30, 0, 0, 0x00000017),
        (0x15, 0, 16, 0x00000006),
        (0x20, 0, 0, 0x0000001A),
        (0x15, 2, 0, a),
        (0x20, 0, 0, 0x0000001E),
        (0x15, 0, 12, a),
        (0x28, 0, 0, 0x00000014),
        (0x45, 10, 0, 0x00001FFF),
        (0xB1, 0, 0, 0x0000000E),
        (0x48, 0, 0, 0x0000000E),
        (0x15, 6, 0, 9100),
        (0x15, 5, 0, 515),
        (0x15, 4, 0, 631),
        (0x48, 0, 0, 0x00000010),
        (0x15, 2, 0, 9100),
        (0x15, 1, 0, 515),
        (0x15, 0, 1, 631),
        (0x6, 0, 0, SNAPLEN),
        (0x6, 0, 0, 0x00000000),
    ]


def open_socket(tap: str, printer_addr: str) -> socket.socket:
    s = socket.socket(socket.AF_PACKET, socket.SOCK_RAW, socket.htons(ETH_P_ALL))
    prog = bpf_program(printer_addr)
    insns = ctypes.create_string_buffer(b"".join(struct.pack("HBBI", *i) for i in prog))
    fprog = struct.pack("HL", len(prog), ctypes.addressof(insns))
    s.setsockopt(socket.SOL_SOCKET, SO_ATTACH_FILTER, fprog)  # the kernel copies the program
    s.bind((tap, ETH_P_ALL))
    s.settimeout(2.0)
    return s


# ---- frames -> segments ---------------------------------------------------------
def parse_frame(frame: bytes):
    """Ethernet/IPv4/TCP -> (src, sport, dst, dport, flags, payload_len, payload) or None."""
    if len(frame) < 14 + 20 or frame[12:14] != b"\x08\x00":
        return None
    ip = frame[14:]
    ihl = (ip[0] & 0x0F) * 4
    if ip[0] >> 4 != 4 or ihl < 20 or ip[9] != 6 or len(ip) < ihl + 20:
        return None
    total = struct.unpack("!H", ip[2:4])[0]
    tcp = ip[ihl:]
    sport, dport = struct.unpack("!HH", tcp[0:4])
    doff = (tcp[12] >> 4) * 4
    flags = tcp[13]
    payload_len = max(0, total - ihl - doff)
    payload = tcp[doff:][:payload_len]
    return socket.inet_ntoa(ip[12:16]), sport, socket.inet_ntoa(ip[16:20]), dport, flags, payload_len, payload


def qualifies(proto: str, head: bytes) -> bool | None:
    """Is this connection a print job? True / False / None (not enough bytes yet)."""
    if not head:
        return None
    if proto == "raw":
        return True
    if proto == "lpd":
        return head[0] == 0x02
    m = _IPP_OP.search(head)
    if m:
        return m.group(1)[0] in IPP_JOB_OPS
    return False if len(head) >= IPP_SCAN else None


# ---- connections -> jobs --------------------------------------------------------
class Tracker:
    """Pure state machine: segments in, events out. Clock injectable for tests."""

    def __init__(self, printer_addr: str, by_ip: dict[str, str], clock=time.time):
        self.printer = printer_addr
        self.by_ip = by_ip
        self.clock = clock
        self.flows: dict[tuple, dict] = {}
        self.events: list[dict] = []
        self._seq = 0

    def _emit(self, ev: dict) -> dict:
        self._seq = max(self._seq + 1, int(self.clock() * 1000))
        ev = {"seq": self._seq, **ev}
        self.events.append(ev)
        cutoff = (self.clock() - KEEP_S) * 1000
        self.events = [e for e in self.events[-MAX_EVENTS:] if e["seq"] >= cutoff]
        return ev

    def segment(self, src, sport, dst, dport, flags, payload_len, payload) -> list[dict]:
        now = self.clock()
        if dst == self.printer and dport in PORTS:
            client, cport, proto, from_client = src, sport, PORTS[dport], True
        elif src == self.printer and sport in PORTS:
            client, cport, proto, from_client = dst, dport, PORTS[sport], False
        else:
            return []
        station = self.by_ip.get(client)
        if station is None:
            return []
        key = (client, cport, proto)
        flow = self.flows.get(key)
        out: list[dict] = []
        if flow is None:
            if flags & TH_RST or (flags & TH_FIN and not payload_len) or not from_client:
                return []
            if len(self.flows) >= MAX_FLOWS:
                self.flows.pop(min(self.flows, key=lambda k: self.flows[k]["last"]))
            flow = self.flows[key] = {
                "station": station, "proto": proto, "syn": now, "last": now, "bytes": 0,
                "head": b"", "job": None, "fin_c": False, "fin_p": False,
            }  # fmt: skip
        flow["last"] = now
        if from_client and payload_len:
            flow["bytes"] += payload_len
            if flow["job"] is None and len(flow["head"]) < IPP_SCAN:
                flow["head"] += payload
                verdict = qualifies(proto, flow["head"])
                if verdict:
                    flow["job"] = f"{client}:{cport}:{int(flow['syn'] * 1000)}"
                    out.append(self._emit({
                        "phase": "started", "job": flow["job"], "station": station, "proto": proto,
                        "started_at": int(flow["syn"] * 1000),
                    }))  # fmt: skip
                elif verdict is False:
                    flow["job"] = ""  # not a job; keep tracking only to see it close
        if flags & TH_FIN:
            flow["fin_c" if from_client else "fin_p"] = True
        if flags & TH_RST or (flow["fin_c"] and flow["fin_p"]):
            out += self._close(key, "reset" if flags & TH_RST else "closed")
        return out

    def _close(self, key, how) -> list[dict]:
        flow = self.flows.pop(key)
        if not flow["job"]:
            return []
        return [self._emit({
            "phase": "done", "job": flow["job"], "station": flow["station"], "proto": flow["proto"],
            "started_at": int(flow["syn"] * 1000), "ended_at": int(flow["last"] * 1000),
            "bytes": flow["bytes"], "how": how,
        })]  # fmt: skip

    def sweep(self) -> list[dict]:
        now, out = self.clock(), []
        for key, flow in list(self.flows.items()):
            idle = now - flow["last"]
            if (flow["job"] and idle > IDLE_S) or (not flow["job"] and idle > UNQUALIFIED_S):
                out += self._close(key, "idle")
        return out

    def document(self) -> dict:
        return {"printer": "hpm477", "seq": self._seq, "events": self.events}


def write_atomic(path: Path, doc: dict) -> None:
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(doc, separators=(",", ":")))
    os.chmod(tmp, 0o644)
    os.replace(tmp, path)


def main() -> int:
    registry = Path(os.environ.get("KH_REGISTRY", "/data/kernel-hive/registry/stations"))
    out = Path(os.environ.get("PRINT_ACTIVITY_OUT", "/run/hpm477-print-activity/events.json"))
    by_ip, printer, tap = load_registry(registry)
    if not (printer and tap):
        print("hpm477-print-activity: no printer row (mfp + retronet print plane) in the registry", file=sys.stderr)
        return 2
    tracker = Tracker(printer, by_ip)
    write_atomic(out, tracker.document())
    print(f"hpm477-print-activity: watching {tap} for {printer}; {len(by_ip)} retronet stations", flush=True)
    sock, ifindex, last_reg, last_sweep = None, None, time.monotonic(), time.monotonic()
    while True:
        if sock is None:
            try:
                sock, ifindex = open_socket(tap, printer), socket.if_nametoindex(tap)
            except OSError as e:
                print(f"hpm477-print-activity: {tap}: {e}; retrying", file=sys.stderr, flush=True)
                time.sleep(5)
                continue
        events: list[dict] = []
        try:
            seg = parse_frame(sock.recv(SNAPLEN))
            if seg:
                events += tracker.segment(*seg)
        except TimeoutError:
            pass
        except OSError as e:  # the tap went away (station restart): reopen on the new one
            print(f"hpm477-print-activity: {tap}: {e}; reopening", file=sys.stderr, flush=True)
            sock.close()
            sock = None
        if time.monotonic() - last_sweep > 2.0:
            last_sweep = time.monotonic()
            events += tracker.sweep()
            try:
                if socket.if_nametoindex(tap) != ifindex and sock is not None:
                    sock.close()
                    sock = None
            except OSError:
                pass
        if time.monotonic() - last_reg > REGISTRY_EVERY_S:
            last_reg = time.monotonic()
            tracker.by_ip = load_registry(registry)[0] or tracker.by_ip
        for ev in events:
            print(json.dumps(ev), flush=True)
        if events:
            write_atomic(out, tracker.document())


if __name__ == "__main__":
    sys.exit(main())
