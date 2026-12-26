# win9x guest agents — absolute pointer for Windows 95 / 98 SE

`warpnet.c` is the in-guest absolute-cursor agent used by the **win95** tile
(win98se solved absolute pointing differently — usb-tablet, see below). It
positions the Win32 system cursor with `SetCursorPos(x,y)` and injects
clicks/wheel with `mouse_event()`, listening on Winsock TCP `:7777` and speaking
the same newline `M/P/R/B` warpd protocol as the Solaris agent — the streamhost
daemon (`InputBackend::Warpd`, `warpd.rs`) drives it unchanged over a QEMU hostfwd.

Why an agent at all (win95): the tile runs `usb=off` (part of the validated
anti-protection-error KVM combo, see `docs/guests/win9x.md`), so the only
pointing hardware is the PS/2 *relative* mouse, and Win9x pointer acceleration
makes the daemon's abs→rel homing bridge drift. A usb-tablet would require a
machine-string change = full golden re-bake and risks the fragile
`acpi=off,kernel-irqchip=off` recipe. (win98se escaped this: its golden is an
ACPI-HAL install, so `acpi=on` enumerates the full PCI/USB bus and a usb-tablet
works — that tile needs no agent at all.)

## Build (cross, on the lab box)

```
i686-w64-mingw32-gcc -O2 -s -mwindows -Wl,--no-insert-timestamp -o warpnet.exe warpnet.c -lwsock32
```

`-mwindows` = GUI subsystem (no DOS box in the guest).
`-Wl,--no-insert-timestamp` removes the PE link timestamp so repeated builds are
byte-identical. Winsock 1.1 only, so the same binary runs on base Win95 and 98SE
(98SE ships Winsock2, a superset).

`make win9x-exec` builds the same source as the exec agent on `:7788`
(`warpnet7788.exe`); win98se, nt4 and win2000 run only that one. `make win9x-swap`
builds `wswap.exe` (`wswap.c`), the in-guest helper that replaces a running agent
with a new build: `scripts/dev/w9x-agent-swap.sh`,
[`docs/lab/retronet/EXEC-CHANNEL.md`](../../../docs/lab/retronet/EXEC-CHANNEL.md#upgrading-an-agent-that-is-already-running-scriptsdevw9x-agent-swapsh).

## Listener takeover — one client at a time, and the newest wins

`serve()` watches the LISTENING socket alongside the current client. A new
inbound connection is taken as proof that the current peer is dead: the agent
closes the old socket and serves the new one.

This is not a nicety. Before 2026-08-31 the loop was strictly serial
(`accept` → `recv` until close → `accept`), and that is a **permanent pointer
outage**: the daemon reconnects on any write error, but when the host end
disappears mid-flight across the retronet tap no FIN or RST reaches the guest,
so Winsock keeps the dead socket ESTABLISHED, the agent blocks in `recv()` on it
forever, and the daemon's new connection sits unaccepted in the backlog with
every `M x y` read by nobody. Motion dies **alone** — buttons are on the QEMU
PS/2 device and keys are on QMP — so the station still types while the cursor
never moves. Diagnose it by comparing `ss -tanp | grep :7777` on the host with
`netstat -an` in the guest: a guest ESTAB with no host counterpart is the orphan.

Consequence to respect: hand-dialling `:7777` on a live station now **evicts the
daemon** rather than queueing behind it. Use the `:7788` exec build instead.

The agent lives in the golden's RAM image, so a new build ships as an offline
inject + **cold** boot + `checkpoint-guard recapture <station>` — a `loadvm`
would restore the old agent out of pre-inject RAM.

## Deployed wiring (live tiles)

| tile    | pointer | transport                            | station.env                                           |
|---------|---------|--------------------------------------|----------------------------------------------------|
| win95   | warpd   | hostfwd `127.0.0.1:57791` → `:7777`  | `SH_POINTER=warpd` `SH_WARPD_ADDR=127.0.0.1:57791`  |
| win98se | abs     | usb-tablet (no agent; `acpi=on`)     | `SH_POINTER=abs`                                    |
| palmpc  | warpd   | COM2 socket (`warpcom.c`)            | `SH_WARPD_ADDR=unix:…/com2.sock`                    |

On win95 the hostfwd is appended to the tile's EXISTING `-netdev user,id=n0` — a
netdev backend property, NOT a `-device`, so the golden snapshot's device set still
matches (`loadvm golden` keeps working).

### win98se: no agent — usb-tablet BAKED + LIVE (2026-07-12)

win98se gets a true absolute pointer from a **usb-tablet** under `acpi=on`
(golden re-baked 2026-07-12, 1:1 tracking verified on the restored golden; see
`docs/guests/win9x.md` and the `win98se` entry in `streamhost/stations-manifest.sh`).

<details><summary>superseded finding (2026-07-12): "warpnet-TCP BLOCKED, serial is the path" — kept for history</summary>

Same binary as win95, builds/injects fine, but Win98SE under the then-assumed
machine combo (`pc,acpi=off,usb=off,kernel-irqchip=off`, `-cpu pentium3,-apic`) boots
on the **fail-safe PnP BIOS** (Device Manager Code 28) and never enumerates the PCI
bus → the PCnet NIC never starts → no IP (`winipcfg`: "Cannot read IP configuration")
→ the SLIRP hostfwd has no in-guest listener. The `M/P/R/B` commands moved no cursor
across two clones, while the identical driver tracks 1:1 on the live win95 tile.

**Superseded**: the dead PCI bus was caused by `acpi=off` alone (a HAL mismatch —
the golden is an ACPI-HAL install), NOT by the whole combo. With `acpi=on` the
full PCI/USB bus enumerates, so the live tile now runs `SH_POINTER=abs` with a
usb-tablet and neither warpnet-TCP nor the once-planned serial transport is
needed. Full correction record: `docs/guests/win9x.md`.

</details>

## Bake recipe (TCP path — proven on win95; win98se does not use warpnet, see above)

1. Stop the tile service + QEMU (pidfile only), back up the system qcow2.
2. Offline inject: `qemu-nbd -c /dev/nbdX <sys.qcow2>` → mount vfat p1 →
   copy `warpnet.exe` to `C:\WARPNET.EXE` → add `load=C:\WARPNET.EXE` under
   `[windows]` in `C:\WINDOWS\WIN.INI` (CRLF line endings!) → umount, detach.
3. Add the hostfwd to the launcher's `-netdev user` string.
4. COLD boot (never `loadvm` — it would resurrect pre-inject RAM), let the
   fixture settle, verify the agent moves the cursor (framebuffer screendumps).
5. `delvm golden` + `savevm golden` via QMP, flip `station.env` to warpd, update
   `streamhost/stations-manifest.sh`, run `labctl gen`, restart `streamhost@<tile>`.

98SE gotcha: after an unclean power-off the next cold boot may pop the
"Display adapter is not configured properly" wizard and/or run scandisk before
the shell loads — dismiss and re-verify from screendumps before `savevm golden`.

`warpcom.c` (`make win9x-serial`) is the same pointer agent on a serial port, for a
PC with no network card: station palmpc, `SH_WARPD_ADDR=unix:<its com2.sock>`.

## The UI agent (`khui.au3`, `khlib.au3`)

A second, independent agent: AutoIt v3.2.12.1 scripts that list and drive
windows, controls, menus and Office command bars by name over TCP `:7789`. It is
installed and used through `scripts/dev/w9x-ui.py`; the how and the traps are in
[`docs/lab/W9X-UI.md`](../../../docs/lab/W9X-UI.md). `icq-server.au3` and
`win95-desktop-icons.txt` are inputs of `scripts/dev/win95-kit.sh`. `eggs.au3` lives
in the win95 guest (`C:\KHUI\EGGS.AU3`, `win95-kit.sh eggs-install`) and performs
the two Office 97 easter eggs when the station menu types `flight` or `pinball`
into Start > Run ([`docs/guests/win9x.md`](../../../docs/guests/win9x.md)). No AutoIt
binary is committed: `install` takes the interpreter out of the hash-pinned
upstream installer.
