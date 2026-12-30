# The HP M477 printer as a station (`hpm477`) — continuation brief

**Status (2026-12-20, end of day): LIVE as a hidden station.** `hpm477` runs on
labhost on the retronet at `10.99.0.50`, other stations print to it, and since
emulator deliveries station-1 (E1) and station-2 (E3) its panel takes touch
through the stream; since station-4 (E5) every launch resumes a checkpoint
(Restore ~11 s to Ready since station-5) and a unit that dies, or a visitor's
power-off, restarts the station; since station-5 (E4) the scanner takes the
library's documents on the glass and in the feeder, scans to the visitor's
browser and copies at the panel (checklist item 6). The facts that stay true are in
[`docs/guests/hpm477.md`](../guests/hpm477.md); this brief is the original
hand-off, kept for its plan, checklist and the operator's defaults. Sections
below that say "not started" or "until E3" describe the state the day it was
written.

Written 2026-12-20 by Claude (Mythos 5.2) from the emulator project's session,
at the operator's request, against this repo at **6b6b2eb1** (`origin/main` was
the same commit). Every "verified" below was run or read on that day unless a
date says otherwise; §9 lists what was not.

**This file is untracked in the shared clone.** The operator asked for it to be
written here directly. Your first act after `scripts/dev/here.sh` is
`scripts/dev/wt.sh new hpm477`, then copy this file into that stack and commit
it there with a row in `docs/README.md`. Do not commit it on the shared clone.

---

## 1. The goal, in the operator's words

> "I want to have the latest version of our Finnish high fidelity model in
> kernel hive with a fully interactive web UI."

- **The model**: an emulation of the HP Color LaserJet Pro MFP M477fdw (2015;
  colour laser, scanner with document feeder, fax, 4.3-inch touch panel). The
  printer's own firmware runs unmodified on a patched QEMU. "Finnish
  high-fidelity model" is the emulator project's default target since
  2026-12-13: the newest emulator build plus a unit set up on its own touch
  panel the way the operator's real printer is (English, country Finland). §2
  pins it.
- **Fully interactive**: a visitor opens the station, sees a drawing of the
  whole printer with the live panel in it, and can do with it what a person
  standing at the printer can. §3 is the checklist.
- **A station of a new kind**: a shared peripheral. Other stations print to it
  over the retronet; it has no desktop of its own.

Earlier decisions by the operator that still hold (2026-12-07): the first guest
to print is the emulator side's choice and station images may be cloned for the
proof (chosen: `ubuntu`); the printer station needs a device drawing like
`nokia9300`'s.

## 2. What exists today

### 2.1 Where it is

The emulator project is **not in this repo and must not be** (HP's firmware is
not ours to publish; rule 13 applies: box-local assets only). Its working copy
is on CT950 at `~/hp-emu`.

**`~/hp-emu` is a pushed mirror, not a checkout.** The emulator project's source
of truth is elsewhere, and its push deletes what it does not know. Read it, run
it, copy from it — never edit it in place. Changes you need there go into §6 as
requests; the operator relays them.

| What | Where (CT950) |
|---|---|
| How to run the model: the entry document | `~/hp-emu/hw-emu/RUN.md` |
| Live (real-time) mode, the web front end, the one-command MFP | `~/hp-emu/hw-emu/RUN-ON-MAC.md` §13, §14, §15 |
| The station plan this brief continues (stations, network, UI, risks, sketches of the registry entry and launcher) | `~/hp-emu/hw-emu/research/hive/S7-PLAN.md` |
| The emulator side's reading of this repo at 6b6b2eb1 | `~/hp-emu/hw-emu/research/hive/kernel-hive-notes.md` |
| Two patches for this repo: the printer as a device drawing | `~/hp-emu/hw-emu/research/hive/proposals/device-drawing/` (README + 2 patches) |
| Proofs: measurements, the Ubuntu guest printing, pictures of the drawing | `~/hp-emu/hw-emu/proofs/hive/{m0,m1-ubuntu,drawing}/` |
| The front end and its drawing | `~/hp-emu/hw-emu/harness/live/ui/` (`frontend.py`, `device/`) |

`S7-PLAN.md` was written on 2026-12-06/07 against the previous build. Where it
and this brief differ, this brief is newer.

### 2.2 The model, pinned

| | |
|---|---|
| Emulator | QEMU 11.1.4 + the project's patch series 0001–0136 ("main25"), machine `hp-neptune`, TCG, one vCPU. Binary `~/hp-emu/tools/out/qemu-build/qemu-system-arm` (a link to `qemu-main25/build`), sha256 `8e43dd924e62…` |
| Firmware | HP's stock image, build 20201022 — the version on the operator's printer |
| Unit `m477` | `~/hp-emu/tools/out/goldens/m477/unit/` (flash, EEPROM, engine memory, history). First-run wizard done on the panel: English, Finland, self-managed. Wi-Fi module present (no radio), European board strap, healthy flash, eleven earlier power cycles. About 250 KB on disk |
| Extra machine arguments the unit needs | `-device usb-bcm43143,port=1 -global hp-neptune-faxspi.gpio-in=2` |
| Identity | a synthetic, locally administered MAC (not the real printer's). The MAC lives in the unit's EEPROM |

Station-wise this is the hive's "one combination" (rule 6): **binary + firmware
build + unit seed**. Record all three wherever the station is described, and
move to a newer build only as a deliberate re-pin, the way `ES40_FORK_PIN`
moves. "Latest" on 2026-12-20 is main25; ask the operator before assuming a
newer one.

### 2.3 What it does, verified 2026-12-20

One run on CT950: a copy of the unit, the front end, real-time pace, own ports.
The unit was stopped and the copy removed afterwards.

    cd ~/hp-emu; ulimit -f 2097152
    cp -a tools/out/goldens/m477/unit tools/out/<yours>/units/m477-live      # never run the default unit itself
    nice -n 10 venv/bin/python3 -I hw-emu/harness/live/ui/frontend.py start \
        --unit tools/out/<yours>/units/m477-live --ui-port 31477 --port-base 31000 \
        --pace 1 --snmp-s 0 --wait-ready --timeout 420 \
        --qemu-arg=-device --qemu-arg=usb-bcm43143,port=1 \
        --qemu-arg=-global --qemu-arg=hp-neptune-faxspi.gpio-in=2
    venv/bin/python3 -I hw-emu/harness/live/ui/frontend.py stop --unit tools/out/<yours>/units/m477-live

| Check | Result |
|---|---|
| Start to Ready | 43 s for the command; the printer was Ready 30 s after power-on |
| Services | raw 9100, IPP 631, LPD 515, HTTP 80 and 8080, HTTPS 443 open; each forwarded to a loopback port, SNMP 161 too |
| Panel picture | `GET /api/screen.png`: 480×272, the home screen (Copy, Scan, Jobs, Fax), no start-up notice |
| Touch, key, swipe | each changed the picture: first change after 0.13–0.94 s, settled 0.2 s later (polled PNG) |
| A door | `POST /api/door` open/close applied; the engine reported the event |
| The project's own drawing page | `GET /device/` → 200 |
| Printing | a one-page PostScript job sent to port 9100: its page image was in the output tray after 24 s |

**The first two minutes are slow.** After Ready the stock firmware keeps
computing; the guest ran at 0.05–0.9 of real time until about 60 s of guest
uptime (about 2 minutes of wall time), and a touch in that window took over 4 s
to show. A station must not be shown as ready before that; see §8 question 7.

Measured earlier on CT950 with the previous build (2026-12-07,
`proofs/hive/m0/`, the fleet running): a restart 51–59 s; idle 0.23 of a core;
one page in 16–18 s; ten pages in about 125 s (5.5 pages a minute; the real
printer does 28); QEMU 522 MB after twenty jobs, peak 1136 MB, helpers 382 MB;
a touch during a ten-page job shows after 0.5–6 s. While it prints or scans the
unit is not real-time: QEMU fills one core and the page-image workers use more.
Budget **2 cores while it works, 2 GB**. These
numbers are from CT950, not from a station launched on labhost, and not from
main25: re-measure both.

Also proven on 2026-12-07 (`proofs/hive/m1-ubuntu/`): a **clone** of the
`ubuntu` station on the unit's network segment got a lease and printed the
GNOME test page, a gedit document and Firefox pages over raw 9100, IPP and LPD.
The live CD's CUPS needs a repair before anything prints;
`proofs/hive/m1-ubuntu/hive-printer.sh` does it and adds the queue. The real
`ubuntu` station was not touched.

### 2.4 The front end's API (one process per unit, loopback only, no auth)

    GET  /api/state  /api/screen.png  /api/pages  /api/events?since=N  /pages/<png>  /device/
    POST /api/touch {"x","y"} or {"x","y","x2","y2"}     /api/key {"key":"back|home|help"}
    POST /api/door {"name":"front|rear","open":bool}      /api/tray {"tray":2,"out":bool}
    POST /api/paper {"tray":N,"level":0..100}             /api/remove {"what":"all"}
    POST /api/take   (sheets out of the bin; returns their records)   /api/feeder   /api/phone
    POST /api/power /api/jam /api/supplies /api/print /api/snmp /api/scan   GET /api/line
    harness controls, never routed to a browser: /api/pace  /api/shutdown  (and /api/events, /device/)

`harness/live/ui/device/mock.py` serves the same paths with canned answers and
needs no emulator: use it for UI work.

## 3. Done means: the checklist

A visitor who opens the `hpm477` station (first in a staging slot), with no
instructions:

1. sees the printer drawn from the front and the back with the control panel,
   and the **live panel picture** inside the drawn screen;
2. **touches the panel** (tap and swipe) and presses Back, Home, Help, and the
   firmware's own menus respond;
3. opens and closes the front and rear door, pulls tray 2, loads and removes
   paper, plugs the phone cord;
4. sees a sheet arrive in the output bin when any station prints, **takes the
   sheets and looks at the printed pages**;
5. sees a jam, opens the right door, pulls the sheet, closes the door, and the
   printer reprints;
6. puts a document on the glass or in the feeder, presses Copy on the panel,
   and gets the copy in the bin; scans a document and downloads the scan
   (**done 2026-12-20**, live with E4 / delivery station-5, proven through the
   real SPA: `docs/guests/hpm477.md` "station-5: the scanner");
7. prints to it from at least one retronet guest (`ubuntu`), then `winxp`;
8. and the operator can restore it to its seed state from the gallery.

Items 1–5 need nothing new from the emulator. Item 6 needed §6 E4 (done). Item 7 needs
E1. Item 8 works: since E5 (station-4) a Restore resumes a checkpoint.

## 4. The shape: two planes

| Plane | Carries | Through |
|---|---|---|
| **Panel** | the 480×272 LCD picture and touch | `streamhost`: the LCD is an ordinary QEMU graphic console, so `SH_CAPTURE=qemu` with `-display dbus,p2p=on` should capture it like any tier-1 station (the build has `CONFIG_DBUS_DISPLAY`; unproven, §9) |
| **Hardware** | doors, trays, paper, jams, the output bin and its page images, scanner originals | the front end's HTTP API behind a new gated route on the HTTPS origin, `/mfp/<station>/…` |

The drawing is the UI for both: the stream is composited into the drawn screen
and every drawn part is a control that calls the hardware plane. That is what
the two proposal patches implement on the SPA side.

**Touch rides the stream (E3, delivered 2026-12-20).** With
`-global hp-neptune-panel.abs-input=on` the panel is an absolute pointer of
QEMU's input layer, so the daemon runs `SH_INPUT_BACKEND=dbus-abs` and a tap on
the drawn screen is the stream's own pointer (tap to frame ~0.25 s on the rig).
Until then it was `POST /mfp/hpm477/api/touch` (0.1–0.9 s), which still works.

## 5. Hive-side work (this repo)

Each item is its own commit or stack; "proof" is what closes it.

| # | Work | Notes | Proof |
|---|---|---|---|
| H1 | Land the device drawing | `git am` the two patches in your stack (they applied cleanly to 6b6b2eb1 with `git apply --check` on 2026-12-20). 0001 extends `spa/src/ui/device/` with hardware parts; 0002 adds `hpm477/`. `Outline.tsx`, `m477.json`, `flags.vectors.json` are generated by `~/hp-emu/hw-emu/harness/live/ui/device/export_hive.py <repo>/spa/src/ui/device/hpm477` (`--check` says whether they are current): never hand-edit. Read the patches' README first | SPA gates green; the drawing on `/staging/<session>/` against `mock.py` |
| H2 | The route `/mfp/<station>/…` | In `scripts/serve/osgallery-https-server.py`: same session gate as `/signal`, **a per-endpoint allowlist, no generic proxying**, rate limits. One tier, every invited visitor (operator decision 2026-12-20, §8 Q4): GET `api/state`, `api/pages`, `api/line`, `pages/<file>`, `api/screen.png`; POST `api/touch`, `key`, `door`, `tray`, `paper`, `remove`, `phone` (cord, hangup, ring, cng), `take`, `feeder`, `power`, `jam`, `supplies`, `snmp`, `scan`, `print`. Not routed: `api/shutdown`, `api/pace` (emulator controls, not printer features), `api/events`, `/device/`. The upstream is a loopback port on the host that runs the station | tests for allow and deny; a call with no session, or from a walk-in, is refused |
| H3 | Registry entry, launcher, env fixture | Sketches in `S7-PLAN.md` Appendix A and B. Tier 1 direct QEMU, `ui: other`, `stream.touch: true`, `lifecycle: experiment`, `listing: hidden`, `resetMode: restart`. Needs schema additions: `retronet.planes` gains `print`; a pointer method for the panel. The launcher must present what the tooling expects (`qmp.sock`, `qemu.pid`, `signaling.json`, `station.env.fixture`) although the binary is not pve-qemu | `stations-registry.py generate` clean; `station-up.sh hpm477` on a rig |
| H4 | **Always on** (until 2026-12-30; it sleeps now, `docs/guests/hpm477.md` "Asleep and awake") | `SH_IDLE_PAUSE_SECS=0`: a printer must answer other stations while nobody watches it, and a QMP stop would break its real-time pacing and its lease. This is an exception to the fleet default; document it in the entry and in `docs/guests/hpm477.md` (the Iris brief warns against copying this stanza without a reason — this is the reason) | a job from a guest prints with no viewer on `hpm477` |
| H5 | Bring-up on a rig, off the retronet | First make the picture come through the real daemon: our QEMU under `streamhost` on a rig (`smoke-rig.sh` / `rig-clone.sh`), using the emulator's own userspace network segment, which needs no tap and touches nothing of the fleet's. This is where §9's unknowns get answered | the home screen through the daemon (rule 9); a touch through H2 changes it |
| H6 | Retronet onboarding | `rn-onboard.sh hpm477` → tap `hpm477rn0`, chain `HPM477RN-IN`, DHCP reservation; proposed address `10.99.0.50` (unused in the registry at 6b6b2eb1 — claim it with `kh-claim`, do not assume). The fleet MAC goes into the unit's EEPROM and `RN_HPM477_MAC` into `registry/local.env`; the repo keeps a placeholder. **Rule 15: commit `rn-tapnet.sh` only once the station is proven.** Needs E1 | `rn-verify.sh`; containment checks as for `winxp` |
| H7 | Guests print | `ubuntu` first: run `hive-printer.sh` with the retronet address in a clone, prove it, then recapture the scene with `checkpoint-guard recapture ubuntu` (the session is in RAM, so the queue is part of the snapshot; device set unchanged). Then `winxp`: Standard TCP/IP port, RAW 9100, by address, an in-box colour PostScript driver; recipe in `S7-PLAN.md` §2.5; no firewall change needed | a page printed from each guest, seen in the bin on `hpm477` |
| H8 | Paper and scanner beside the drawing | **Viewer done 2026-12-20** (sheet viewer on the bin + "Printed pages" list in the service panel; sender line "Sent by <station> (proto, user@host, job)" and pages grouped by job done 2026-12-20 with E6; document library, glass and feeder pickers and scan-to-browser with its own viewer done 2026-12-20 with E4). A viewer for taken sheets (`api/take` returns records, `/pages/<file>` the images) with the sending station's name from its retronet address; later the document library and "scan to this browser" (E4). Opt-in by registry data, like the `typeIn` block | a visitor reads a page they printed |
| H9 | Reset | **Done 2026-12-20 (station-4):** `restart`, and every launch resumes a box-local checkpoint made at `responsive` (`qemu-streamhost.sh checkpoint`); a cold boot only when it is unusable. `relaunch` stays unused: the daemon does not follow a new QEMU | Restore from the gallery returns a reconfigured unit to its seed |
| H10 | Soak, then the public face | 24 h on `vmbr-rn` with the fleet running: jobs from guests, scans, a jam an hour. Then `docs/guests/hpm477.md`, the poster and blurb (the museum's voice is the operator's or an Opus/Fable job, rule 12), and only then `listing: listed` | soak log; the operator's go |

## 6. Emulator-side work (requests; not done in this repo)

Ask the operator to pass these to the emulator project's session. H1, H2, H4, H5
and H8's viewer need none of them.

| # | Request | Needed by |
|---|---|---|
| E1 | **Delivered 2026-12-20 (station-1), live.** Live mode on a tap: `--net tap --tap IFNAME`, a foreground mode for a launcher, the QMP socket and pid file where a station expects them. Today `--net` is `gateway`, `user` or `none`; `--pidfile` and `--mac` exist | H6, H7 |
| E2 | A station package for labhost: the QEMU binary proven to run there (it is built on Ubuntu 24.04 in CT950; labhost is Debian 13), the harness, a seed unit, under a box-local path, run as a dedicated unprivileged user | H5 |
| E3 | **Delivered 2026-12-20 (station-2: abs-input, dirty-rows; the soft-key strip was not part of it), live.** Panel input for the stream: an absolute-pointer handler bound to the LCD console, the three soft keys as a strip in the console, damage only for rows that changed. Off by default so the project's deterministic suites do not move | stream-speed touch |
| E4 | **Delivered 2026-12-20 (station-5: patch 0140 + harness overlay), live.** Scanner originals at run time: change the document on the glass, one image per feeder sheet, a small library of generated originals, a scan-to-browser endpoint | checklist item 6 |
| E5 | **Delivered 2026-12-20 (station-4), live.** Instant reset: a checkpoint of a live unit (`live.py checkpoint`, `start --from-checkpoint`, Ready ~6 s), plus `--no-respawn` and `frontend.py --exit-on-down` so a dead unit ends the station. The `relaunch` line protocol was not needed | H9 |
| E6 | **Delivered (station-6) and live 2026-12-20.** Front end: pages grouped into jobs with the sender's address (`/api/jobs`, from a filter-dump of the unit's port), a retention limit (`--keep-pages 50`), host times on events (`/api/events`, routed to visitors with `wait` ≤ 25 and bounded waiters). The tap watcher is retired; the print notice and the sheet viewer read the jobs. Station-7 followed in the same run: `firmware.error` (the halt watchdog) and engine/scanner activity events (the printer sounds). The visitor/admin split stays the route's (`mfp_route.py`); no non-loopback bind was needed | H8 |
| E7 | **Dropped by the operator (2026-12-20).** The seed unit stays as close to the factory configuration as possible, documenting the real state of the era printer it represents: no admin password, SNMP, web services and update checks as HP shipped them. Only the network identity is the station's own (the unit's synthetic MAC, reserved in `retronet-dhcp`) | — |

## 7. Rules that bite here

- **Rule 1**: no real address, MAC, serial or host in anything you commit. The
  retronet's `10.99.0.x` addresses are already in the registry; the printer's
  MAC is not to be.
- **No firmware, flash image or EEPROM in this repo, ever.** The launcher reads
  them from a box-local path. Say in `docs/guests/hpm477.md` how the operator
  sourced them, as other stations do for media.
- **Treat the firmware as untrusted guest code**, and the project's own device
  models as an escape surface: a dedicated unprivileged user, `-sandbox on`, a
  cgroup CPU and memory cap, no writable root-owned files. Any retronet guest
  can send it anything, and it can reach every bridged guest — the risk every
  retronet station already carries.
- **Never experiment on a live station** (rule 4). `ubuntu` and `winxp` are
  touched only through clones and `checkpoint-guard`.
- **The framebuffer is the only proof** (rule 9). The front end's JSON says what
  the emulator did; only the picture through the daemon says what a visitor saw.
- **Do not poll the printer's status over SNMP from the UI.** Read the LCD
  instead (`--snmp-s 0` above is that switch on the front end; the reason is in
  `S7-PLAN.md` §4.1).
- **CT950 has no `/dev/net/tun`** and must not join the retronet. It is where
  you read, build and try things on loopback; the station runs on labhost.

## 8. Questions for the operator, each with a default

Take the default and go on unless the operator has said otherwise.

1. **Where the process runs**: on labhost beside the other stations, as its own
   unprivileged user (default), or in its own unprivileged container on
   `vmbr-rn`.
2. **Listing**: `experiment` and `hidden` until the soak passes (default).
3. **Who sees the paper**: every invited visitor sees every sheet; keep the
   last 50, purge on reset (default).
4. **Visitor controls** (decided by the operator, 2026-12-20: "All features of
   the emulated printer should be accessible to all invited visitors"): every
   printer feature, with no admin tier — doors, trays, paper, pulling a jammed
   sheet, taking sheets, feeder, lid, phone cord, power, jam injection,
   supplies, ring and fax tone, print (canned documents in the drawing's
   "Printer service" panel), scan. Walk-in and anonymous visitors still get
   nothing. Two controls stay unrouted because they are the emulator's, not
   the printer's: `api/shutdown` (ends the unit for everyone) and `api/pace`
   (retimes the emulator, and with it every other station's printing).
5. **Uploads** to the scanner: a curated library only (default).
6. **Scan destinations**: copy and scan-to-browser first. Mail on the gateway
   (SMTP + POP3, read in Outlook Express) is a separate retronet decision; not
   in the first version (default).
7. **Reset time**: accept a cold boot of about a minute, and hold the station
   as "starting" until the guest has passed its slow window, until E5 exists
   (default).
8. **Era**: an honest anachronism — "the museum's office printer", `era_year`
   2015 (default).
9. **Firmware**: the stock 20201022 image, because that is the model the
   operator named (default).
10. **Name and address**: `hpm477`, `10.99.0.50` (default).
11. **Guests in the first wave**: `ubuntu`, then `winxp` (default).

## 9. Not verified

- That the main25 binary **runs on labhost** at all (libraries), and what the
  model costs there next to the fleet.
- That `streamhost` captures this machine's console over dbus, and at what
  rate; whether the fleet's fast-poll QEMU patch matters at 480×272.
- That the staging origin can reach a front end listening on CT950's loopback.
  If it cannot, H2 is developed against a front end on labhost, or E6's bind
  option.
- Whether patch 0002 already sends clicks on the drawn screen to `api/touch`.
- That the unit's EEPROM holds no serial number taken from the real printer.
  It is built from a synthetic image, but I did not dump it. Check before any
  picture of a configuration page is published.
- The proposal patches' gates on today's toolchain: they were green on
  2026-12-07 (`tsc -b`, `eslint`, `knip`, `vitest`); I only checked that they
  still apply.
- Windows XP printing. Only the Ubuntu clone has printed.
- Anything on the retronet proper: the firmware under the bridge's broadcast
  traffic, the lease from `retronet-dhcp`, name lookups against `retronet-dns`.
- The scanner and copy paths on main25 through the front end (they were proven
  on earlier builds).

## 10. Order

1. `here.sh`; `wt.sh new hpm477`; bring this file in; read
   `proposals/device-drawing/README.md` and `S7-PLAN.md` §0, §3, §4.
2. H1 against `mock.py`, then H2 — a staged page where the drawing's parts work.
3. E2 with the operator, then H5 — the picture through the daemon, touch
   through the route. **At this point checklist items 1–5 are done on a rig.**
4. H3, H4, H9 (`restart`) — a hidden experiment station.
5. E1, then H6, H7 — other stations print to it.
6. H8, E4, E3, E5 — the rest of the checklist at full speed.
7. H10.
