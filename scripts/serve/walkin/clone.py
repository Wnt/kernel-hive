"""One walk-in clone, from empty directory to reaped.

The whole lifecycle lives here so that the pool (`broker.py`) never has to know
how a machine is made — it asks for one, hands it out, and asks for it to be
destroyed. Every step that could touch something that is not a clone goes
through `clone-guard`, with its clone root pointed at `/data/vms/walkin`
(`docs/lab/clone-guard.md` documents that override as the supported way to name
a different sandbox). The kill is by PIDFILE, never by name: `pkill -f` from a
box session matches the session's own ssh (rule 5).

Order matters, and it is the order the brief gives:

    prepare  claim slot -> mkdir root -> overlay backed by the READ-ONLY seed
             -> the clone's own L2 cell up (wi-clonecell, ledger §6) -> tap up
             through the station's own wi-tapnet.sh, onto the CELL bridge
    spawn    QEMU under walkin.slice, -loadvm golden -S: instant-ready, PAUSED
    resume   the claim is what un-pauses it; a pool member costs ~nothing until
             somebody is actually there
    kill     clone-guard kill-pidfile, then the unit, then the tap down
    discard  rm -rf the root — the overlay dies with it, which is what makes the
             next visitor's machine pristine

A clone is never handed to a second visitor, so `discard` has no "clean it up
and re-list it" path. Reuse is respawn.
"""

from __future__ import annotations

import contextlib
import json
import os
import re
import shutil
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path

from . import cell, claims, derive, naming, wake
from .qmp import QMP
from .spec import StationSpec

CLONE_GUARD = os.environ.get("CLONE_GUARD_BIN", "/usr/local/bin/clone-guard")
STREAMHOST_BIN = "/usr/local/lib/streamhost/stations/{station}/current"
# The daemon's ticket key. Mandatory (no `-` prefix): without it nobody gets in.
TICKET_ENV = os.environ.get("WALKIN_TICKET_ENV", "/etc/osgallery/stream-ticket.env")
STATIONS_ROOT = Path(os.environ.get("WALKIN_STATIONS_ROOT", "/data/vms/streamhost/stations"))

# brief §4: the museum's stations must not feel the walk-in plane. These are the
# defaults the slice imposes per clone; the slice itself carries the global cap.
# The plane's ARP-priming helper (ledger §6), as a command template. `{ip}`,
# `{tap}`, `{identity}`, `{slot}` and `{clonecell}` are filled in. The helper
# lives with the plane's tooling (`wi-clonecell prime`) rather than being copied
# into three station scripts; `WALKIN_ARP_PRIME` overrides it for a bring-up.
#
# A golden restores with a WARM ARP CACHE from its retronet capture — it
# believes 10.99.0.2 lives at CT 951's MAC, which exists on no walk-in segment —
# so the guest's first outbound flow is 100% lost until something speaks first.
# On the flat plane that something was CT 952 (wi-warm-arp); inside a cell the
# gateway's ARP cannot reach the guest (the NAT namespace terminates L2), so
# `wi-clonecell prime` broadcasts the gateway's ARP from the cell's own inner
# leg, proves the repair with the guest's reply, and pins the guest's MAC in
# the namespace in the same breath.
ARP_PRIME_CMD = os.environ.get(
    "WALKIN_ARP_PRIME",
    # NO `>/dev/null 2>&1`: `_run` captures both streams, so the redirect only
    # discarded the helper's diagnosis — which is why the unit pinning flat-plane
    # `wi-warm-arp` at a celled clone survived 17 days behind a log line that
    # never said why. Run with `bash -c`, NOT `-lc`: the unit has no HOME, so a
    # login shell took `~` from passwd and sourced root's dotfiles, whose
    # `. "$HOME/.cargo/env"` became `. /.cargo/env` — two errors in every line.
    "{clonecell} prime {slot} {ip} --wait 4",
)
# The per-clone L2 cell (ledger §6) lives in `cell.py`: what lets identical machines share a plane.
EMU_RUN = os.environ.get("WALKIN_EMU_RUN", "/usr/local/bin/kh-emu-run")  # docs/lab/ISOLATION.md; "" = without
CPU_QUOTA = os.environ.get("WALKIN_CPU_QUOTA", "100%")
MEMORY_MAX = os.environ.get("WALKIN_MEMORY_MAX", "1G")
TASKS_MAX = os.environ.get("WALKIN_TASKS_MAX", "96")


class CloneError(RuntimeError):
    """A clone that could not be built, or one we refuse to touch."""


def _is_running(conn) -> bool:
    status = conn.execute("query-status")
    return bool(isinstance(status, dict) and status.get("running"))


def _guard_env() -> dict:
    return {**os.environ, "CLONE_GUARD_CLONE_ROOT": str(naming.WALKIN_ROOT)}


def _run(argv: list, env: dict | None = None, check: bool = True) -> subprocess.CompletedProcess:
    proc = subprocess.run(argv, capture_output=True, text=True, env=env or os.environ.copy(), check=False)
    if check and proc.returncode != 0:
        raise CloneError(f"{argv[0]} failed ({proc.returncode}): {(proc.stderr or proc.stdout).strip()[:400]}")
    return proc


def guard(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    if not Path(CLONE_GUARD).exists():
        raise CloneError(f"clone-guard is not installed at {CLONE_GUARD}; refusing to run unguarded")
    return _run([CLONE_GUARD, *args], env=_guard_env(), check=check)


@dataclass
class Clone:
    """A single pool member. Created by `build`, destroyed by `destroy`."""

    plan: derive.ClonePlan
    spec: StationSpec
    argv: list
    slot_claim: claims.SlotClaim
    env: dict = field(default_factory=dict)  # the launcher's `export`s — README §1
    unit: str = ""
    daemon_unit: str = ""
    primed: bool = False
    #: Why the last prime failed, for the caller's log line. "" when it did not.
    prime_error: str = ""

    @property
    def identity(self) -> str:
        return self.plan.identity

    # -- construction ----------------------------------------------------

    def prepare(self) -> None:
        root = self.plan.root
        guard("assert-path", str(root))
        root.mkdir(parents=True, exist_ok=True)
        root.chmod(0o750)
        self._make_overlay()
        self._cell("up")
        self._tapnet("up")

    def _make_overlay(self) -> None:
        """The clone's writable disks: COPIES of the seeds, not backing overlays.

        This is the one place the obvious design does not work, and it is worth
        the paragraph. A pool member boots `-loadvm golden`, and a qcow2's
        snapshots live in the image's OWN snapshot table — a `qemu-img create -b
        seed` overlay inherits the seed's data and none of its snapshots, so QEMU
        answers `Snapshot 'golden' does not exist in one or more devices` and the
        clone never starts. Measured on the box against the os2warp seed, and
        independently by lanes 7, 8 and 10.

        So each disk is copied with `cp --reflink=ALWAYS`: on a reflink-capable
        filesystem this IS copy-on-write — hundreds of megabytes in tens of
        milliseconds for a kilobyte of new space, snapshot table included.
        `always`, not `auto`, on purpose: `auto` degrades silently to a full
        copy, and a pool that refills on a timer would spend minutes and
        gigabytes doing it without a word. A reflink across datasets fails
        `EXDEV`, so the seeds must be staged inside the same dataset as the clone
        root (ledger §5.2).

        EVERY seed is copied, because `loadvm` needs the snapshot present in
        every attached image: win311 restores `win311-golden` and `games-golden`
        together, and half a restore is not a restore.

        The seeds themselves are never opened for writing by anything here.
        """
        for seed_path, target in zip(self.spec.seed_disks, self.plan.disks):
            seed = Path(seed_path)
            if not seed.exists():
                raise CloneError(f"seed disk {seed} is missing — a pool member has nothing to be a copy of")
            if target.exists():
                target.unlink()
            proc = _run(["cp", "--reflink=always", str(seed), str(target)], check=False)
            if proc.returncode != 0:
                raise CloneError(
                    f"reflink copy of {seed} -> {target} failed: "
                    f"{(proc.stderr or proc.stdout).strip()[:200]} — stage the seed in the same dataset as "
                    f"{naming.WALKIN_ROOT} (a cross-dataset reflink is EXDEV, and a full copy per clone is not a pool)"
                )
            target.chmod(0o600)

    def _cell(self, verb: str) -> None:
        """The clone's own L2 cell: `wibr<slot>` + the NAT namespace (ledger §6).

        Built BEFORE the tap (the tap script enslaves onto the cell's bridge)
        and torn down AFTER it. `wi-clonecell` is the plane's helper — shared,
        like wi-isolate, because a cell is a property of the plane's topology,
        not of any station — and it verifies its own locks before reporting up.
        """
        if self.spec.netdev.type != "tap":
            return
        ip = self.guest_ip()
        if verb == "up":
            if not ip:
                raise CloneError(f"{self.identity}: no guest address readable — cannot build its cell")
            _run([cell.CLONECELL, "up", str(self.plan.slot), ip])
        else:
            _run([cell.CLONECELL, "down", str(self.plan.slot)], check=False)

    def _tapnet(self, verb: str) -> None:
        if self.spec.netdev.type != "tap" or not self.spec.tapnet:
            return
        script = STATIONS_ROOT / self.spec.station / Path(self.spec.tapnet).name
        if not script.exists():
            raise CloneError(f"{script} is not on the box — the walk-in tap script has not been deployed")
        if verb == "up" and Path(f"/sys/class/net/{self.plan.tap}").exists():
            # "It exists" is not "it is mine" (rule 7). Tap names are global on
            # the box, and the scripts' up is idempotent enough to RE-HOME an
            # existing tap — measured 2026-08-26: a dev broker whose empty root
            # made it pick index 1 stole the LIVE pool's wi-os2warp-1 onto its
            # own cell bridge, and the reap then deleted it out from under the
            # live guest. Refuse, and let the index cycle move on.
            raise CloneError(
                f"{self.identity}: tap {self.plan.tap} already exists — another clone "
                "(possibly another broker's) owns it; refusing to adopt it"
            )
        # `WI_TAP_IF` is what the landed wi-tapnet.sh scripts read; the rest are
        # context a future one may want. The GUEST_IP is deliberately NOT passed:
        # the script owns the address (it scopes its guard chain to it), and the
        # broker reads it back out rather than dictating it.
        _run(
            ["bash", str(script), verb],
            env={
                **os.environ,
                "WI_TAP_IF": self.plan.tap,
                # The tap joins the clone's own cell, never vmbr-wi directly:
                # identical restored MACs may not share an FDB (ledger §6).
                "WI_TAP_BRIDGE": naming.cell_bridge(self.plan.slot),
                "WI_IDENTITY": self.identity,
            },
            check=(verb == "up"),
        )

    # -- running ---------------------------------------------------------

    def spawn(self) -> None:
        """Start QEMU under `walkin.slice`, restored to the golden and PAUSED."""
        self.unit = naming.unit_name(self.identity)
        runner = f"{EMU_RUN} --slot {self.plan.slot} --dir {self.plan.root} {self.identity} --".split()
        cmd = [
            "systemd-run", f"--unit={self.unit}", f"--slice={naming.SLICE}", "--collect",
            f"--property=CPUQuota={CPU_QUOTA}", f"--property=MemoryMax={MEMORY_MAX}",
            f"--property=TasksMax={TASKS_MAX}", "--property=Delegate=no",
            f"--property=WorkingDirectory={self.plan.root}",
            f"--property=StandardOutput=append:{self.plan.logfile}",
            f"--property=StandardError=append:{self.plan.logfile}",
            *[f"--setenv={k}={v}" for k, v in sorted(self.env.items())], "--",
            *(runner if EMU_RUN else []), *self.argv,
        ]  # fmt: skip
        _run(cmd)

    def qmp(self) -> QMP:
        return QMP(self.plan.qmp_socket)

    def wait_ready(self, timeout: float = 30.0) -> str:
        deadline = time.time() + timeout
        last = ""
        while time.time() < deadline:
            if self.plan.qmp_socket.exists():
                try:
                    with self.qmp() as conn:
                        return conn.status()
                except Exception as exc:  # the socket exists before QEMU answers on it
                    last = str(exc)
            time.sleep(0.5)
        raise CloneError(f"{self.identity}: QMP never answered ({last or 'no socket'}) — see {self.plan.logfile}")

    def resume(self) -> None:
        """Un-pause under a wake lease, and PROVE the vCPUs moved.

        A pool member has its own streamhost attached and no visitor, so the
        daemon believes it should be paused and re-asserts that on a reconciler.
        A bare `cont` here is undone underneath us and the visitor connects to a
        frozen machine — with an OK on the wire and nothing in the log. The
        lease holds the daemon off; `wake` verifies with query-status rather
        than trusting the ack (`docs/lab/walkin/CONTRACT-LEDGER.md` §7.1).
        """
        with wake.lease(self.identity), self.qmp() as conn:
            wake.wake(conn.execute, self.identity)
            wake.assert_running(conn.execute, self.identity, "the claim's resume")

    def pause(self) -> None:
        with self.qmp() as conn:
            conn.pause()

    def screenshot(self, out: Path | None = None) -> Path:
        target = Path(out) if out else self.plan.root / "frame.ppm"
        with self.qmp() as conn:
            return conn.screendump(target)

    def pid(self) -> int:
        try:
            return int(self.plan.pidfile.read_text().strip())
        except (OSError, ValueError):
            return 0

    def alive(self) -> bool:
        pid = self.pid()
        if not pid:
            return False
        try:
            exe = Path(f"/proc/{pid}/exe").resolve()
        except OSError:
            return False
        # Resolve through /proc/<pid>/exe, never a cmdline grep (rule 5).
        return "qemu-system" in exe.name or exe.name == Path(self.argv[0]).name

    # -- the network plane -----------------------------------------------

    def guest_ip(self) -> str:
        """The address this golden was captured with, read from the station's
        own `wi-tapnet.sh` rather than restated here.

        The tap script is where the address is ASSERTED — it scopes the guard
        chain to it — so a second copy in the broker is a second thing to get
        wrong. `WALKIN_GUEST_IP_<STATION>` overrides for a bring-up.
        """
        override = os.environ.get(f"WALKIN_GUEST_IP_{self.spec.station.upper()}", "")
        if override:
            return override
        if not self.spec.tapnet:
            return ""
        script = STATIONS_ROOT / self.spec.station / Path(self.spec.tapnet).name
        try:
            text = script.read_text()
        except OSError:
            return ""
        found = re.search(r"WI_TAP_GUEST_IP:-([0-9][0-9.]+)", text)
        return found.group(1) if found else ""

    def prime_network(self, attempts: int = 5, settle: float = 0.5) -> bool:
        """Repair the clone's ARP cache before any visitor touches it.

        A golden carries a WARM ARP CACHE from its retronet capture, so it
        believes `10.99.0.2` lives at CT 951's MAC — an address on no walk-in
        segment — and its first outbound flow is lost until it hears the real
        gateway's ARP. `wi-clonecell prime` speaks that ARP from inside the
        clone's OWN cell and takes the guest's reply as proof (ledger §6); CT
        952 cannot, since the cell's NAT namespace terminates L2.

        Two things are easy to get wrong:
        * **The guest must be RUNNING to answer.** A pool member sits
          `-loadvm golden -S` and a stopped vCPU processes no frames, so this
          resumes under a wake lease and restores the pause it found. A
          restored guest answers ~0.26 s after `cont`; a short `settle` costs
          only a retry.
        * **A missing tap or cell is not a slow guest.** Retrying one is 27 s
          of stall that cannot succeed — and on 2026-09-11 that stall re-phased
          the builder into the next orphan sweep and made the next victim. It
          fails at once now, naming the half that is gone.

        Done while the member is unclaimed, so the visitor never waits; one
        that cannot be primed is still returned, and the caller logs why.
        """
        if self.spec.netdev.type != "tap":
            return True  # no bridge, no stale neighbour to repair
        ip = self.guest_ip()
        if not ARP_PRIME_CMD or not ip:
            self.primed = False
            missing = "WALKIN_ARP_PRIME is empty (priming disabled)" if not ARP_PRIME_CMD else "no guest ip"
            self.prime_error = f"{missing} for {self.spec.station}"
            return False
        if gone := cell.missing_half(self.plan):
            self.primed = False
            self.prime_error = f"{gone} is gone — nothing to prime"
            return False
        command = ARP_PRIME_CMD.format(
            ip=ip, tap=self.plan.tap, identity=self.identity, slot=self.plan.slot, clonecell=cell.CLONECELL
        )
        with wake.lease(self.identity), self.qmp() as conn:
            was_stopped = not _is_running(conn)
            try:
                wake.wake(conn.execute, self.identity)
                time.sleep(settle)  # the guest's stack has to see the link first
                for _ in range(attempts):
                    proc = _run(["bash", "-c", command], check=False)  # `-c`: see ARP_PRIME_CMD
                    if proc.returncode == 0:
                        self.primed = True
                        self.prime_error = ""
                        break
                    self.prime_error = " ".join(((proc.stderr or "") + " " + (proc.stdout or "")).split())[:300]
                    time.sleep(1.0)
            finally:
                if was_stopped:
                    conn.pause()
        return self.primed

    # -- teardown --------------------------------------------------------

    def kill(self) -> None:
        """Stop the guest and its daemon, by pidfile, under a wake lease.

        The lease matters here because a RESET is this path followed straight by
        a fresh build, and the visitor pressed a button to get it. Lane 7 met the
        un-leased version of this race as
        `Could not load snapshot 'golden' on 'ide0-hd0': Invalid argument` on a
        healthy station whose daemon had paused it seconds earlier — three
        attempts to reproduce it on a sandbox clone failed, and one attempt
        inside a lease succeeded (ledger §7.1). Offered to a stranger, that is a
        Reset button that says "failed" for no reason the visitor can act on.
        """
        with wake.lease(self.identity):
            if self.plan.pidfile.exists():
                guard("kill-pidfile", str(self.plan.pidfile), check=False)
            if self.unit:
                _run(["systemctl", "stop", self.unit], check=False)
            if self.daemon_unit:
                _run(["systemctl", "stop", self.daemon_unit], check=False)
            self._tapnet("down")
            self._cell("down")

    def discard(self) -> None:
        """Destroy the overlay by destroying the whole clone root.

        Guarded twice on purpose: `clone-guard assert-path`, and then a literal
        check that the path really is under the walk-in root. An `rm -rf` built
        from a variable is the shape of the incident clone-guard exists for, and
        this one runs unattended, on a timer, forever.
        """
        root = self.plan.root
        guard("assert-path", str(root))
        if naming.WALKIN_ROOT not in root.parents:
            raise CloneError(f"refusing to remove {root}: not under {naming.WALKIN_ROOT}")
        shutil.rmtree(root, ignore_errors=True)

    def destroy(self) -> None:
        try:
            self.kill()
            if self.spec.overlay_discard_on_kill:
                self.discard()
        finally:
            self.slot_claim.release()


def build(spec: StationSpec, index: int, repo_root: Path, preferred_slot: int | None = None) -> Clone:
    """Everything up to (not including) `spawn`, in the order that fails safest.

    The slot is claimed FIRST: a clone that cannot have a number should never
    have had a directory. The command line is derived (and its device set
    checked) BEFORE anything is created, so a bad override costs nothing.
    """
    ident = naming.identity(spec.station, index)
    slot_claim = claims.claim_slot(ident, preferred_slot)
    clone = None
    try:
        plan = derive.plan_for(spec, index, slot_claim.slot)
        base = derive.read_launcher(spec, repo_root)
        argv = derive.derive_argv(base, plan, spec)
        clone = Clone(plan=plan, spec=spec, argv=argv, slot_claim=slot_claim, env=base.exports)
        clone.prepare()
        write_manifest(clone)
        return clone
    except Exception:
        # A build that fails half-way has to give back EVERYTHING it took, not
        # just the slot: a tap that stayed up and a directory that stayed on disk
        # are what turn one bad build into a watchdog rebuilding and re-failing
        # every tick. `destroy` is written to tolerate a half-built clone, and it
        # releases the claims itself.
        if clone is not None:
            with contextlib.suppress(Exception):
                clone.destroy()
        else:
            slot_claim.release()
        raise


def station_env(clone: Clone) -> str:
    """The clone's `station.env`, derived from the station's own.

    Same derivation rule as the command line: read what the station actually
    runs with and re-point it, rather than writing a second copy that drifts.
    """
    source = STATIONS_ROOT / clone.spec.station / "station.env"
    if not source.exists():
        raise CloneError(f"{source} is missing — cannot derive a daemon config for {clone.identity}")
    station_dir = str(STATIONS_ROOT / clone.spec.station)
    out = []
    for line in source.read_text().splitlines():
        if not line.startswith("SH_"):
            continue
        key, _, value = line.partition("=")
        value = value.replace(station_dir, str(clone.plan.root))
        if key == "SH_STATION":
            value = clone.identity
        elif key == "SH_PORT":
            value = str(clone.plan.udp_port)
        out.append(f"{key}={value}")
    return "\n".join(out) + "\n"


def spawn_daemon(clone: Clone) -> None:
    """Start this clone's streamhost, on the SAME versioned binary the station
    runs — the golden, the binary and the device set are one combination."""
    binary = STREAMHOST_BIN.format(station=clone.spec.station)
    if not Path(binary).exists():
        raise CloneError(f"{binary} is missing — the station has no deployed daemon to clone")
    env_file = clone.plan.root / "station.env"
    env_file.write_text(station_env(clone))
    clone.daemon_unit = f"walkin-daemon@{clone.identity}.service"
    _run(
        [
            "systemd-run",
            f"--unit={clone.daemon_unit}",
            f"--slice={naming.SLICE}",
            "--collect",
            f"--property=EnvironmentFile={env_file}",
            f"--property=EnvironmentFile={TICKET_ENV}",
            f"--property=CPUQuota={CPU_QUOTA}",
            f"--property=MemoryMax={MEMORY_MAX}",
            f"--property=TasksMax={TASKS_MAX}",
            f"--property=StandardOutput=append:{clone.plan.root}/streamhost.log",
            f"--property=StandardError=append:{clone.plan.root}/streamhost.log",
            "--",
            binary,
        ]  # fmt: skip
    )


MANIFEST = "clone.json"


def write_manifest(clone: Clone) -> None:
    """A crumb in the clone root naming everything a reap needs.

    Without it an ORPHAN — a clone whose broker died or was restarted — is
    un-reapable: the directory says which station it came from but not which
    claims to release, and a leaked slot is 1/49th of the pool gone until
    someone notices. Written at prepare time, before anything is running.

    Slot, port, tap and IP are all recorded even though port and IP are
    derivable, because the reader of a crumb is by definition a process that did
    not build the clone — a later broker, or an operator with a wedged pool at
    two in the morning — and making it re-derive a value we already knew is how
    a crumb ends up not answering the one question it was written for.
    """
    (clone.plan.root / MANIFEST).write_text(
        json.dumps(
            {
                "identity": clone.identity,
                "station": clone.spec.station,
                "index": clone.plan.index,
                "slot": clone.plan.slot,
                "udpPort": clone.plan.udp_port,
                "port": clone.plan.udp_port,
                "tap": clone.plan.tap,
                "ip": clone.guest_ip(),
                "bridge": clone.spec.netdev.bridge,
                "cellBridge": naming.cell_bridge(clone.plan.slot),
                "peer": naming.cell_peer_ip(clone.plan.slot),
                "unit": naming.unit_name(clone.identity),
                "createdAt": time.time(),
            },
            indent=1,
        )
        + "\n"
    )


def read_manifest(root: Path) -> dict:
    try:
        return json.loads((Path(root) / MANIFEST).read_text())
    except (OSError, ValueError):
        return {}


def reap_orphan(root: Path) -> dict:
    """Destroy a clone this process does not own. Returns what it removed.

    Every step is the guarded one, and every step tolerates the previous step
    having already happened: an orphan is by definition in an unknown state.
    """
    root = Path(root)
    info = read_manifest(root)
    guard("assert-path", str(root))
    pidfile = root / "qemu.pid"
    if pidfile.exists():
        guard("kill-pidfile", str(pidfile), check=False)
    for unit in (info.get("unit"), f"walkin-daemon@{info.get('identity', '')}.service"):
        if unit and "@." not in unit:
            _run(["systemctl", "stop", unit], check=False)
    # The tap is part of the clone, and until 2026-08-25 the teardown paths did
    # not say so: a build that failed after `tapnet up` left its interface on
    # vmbr-wi for good. Fifteen of them accumulated on the live plane during one
    # afternoon's rebuild storm, and because a tap name carries the clone's pool
    # index, the next clone at that index cannot be created at all.
    tap = info.get("tap", "")
    if tap and cell.TAP_RE.match(tap):
        cell.tapnet_down(cell.TAP_RE.match(tap).group("station"), tap, info.get("bridge", ""))
    # The cell is keyed by SLOT, and a leaked one blocks the next claim of that
    # slot the same way a leaked tap blocks its pool index.
    slot_hint = info.get("slot")
    if isinstance(slot_hint, int):
        _run([cell.CLONECELL, "down", str(slot_hint)], check=False)
    if naming.WALKIN_ROOT in root.parents:
        shutil.rmtree(root, ignore_errors=True)
    slot = info.get("slot")
    port = info.get("port") or info.get("udpPort")
    if isinstance(slot, int):
        claims.release(claims.SLOT_CLASS, slot, force=True)
        if not isinstance(port, int):
            port = naming.udp_port(slot)
    if isinstance(port, int):
        claims.release(claims.PORT_CLASS, port, force=True)
    return info
