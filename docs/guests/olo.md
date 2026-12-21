# olo guest — Olo 2026.12.20 on Fedora 45 (x86_64, installed)

Status: **proven in the wave sandbox on the final device set, 2026-12-21;
landing pending** (Tier 1, direct QEMU). The golden is baked and restore-proven
byte-exact, the absolute pointer is proven, the web plane renders. Open items
are listed at the end.

Olo is a Rust/Wayland desktop "in the spirit of BeOS" (Deskbar, Tracker, yellow
window tabs; <https://olo-desktop.com/>, source <https://github.com/benmyles/olo>,
MIT). The station runs it on its supported base, **Fedora 45**, as an
*installed* system (not a live image). The wave ledger with the full
measurements is [`../lab/OLO-WAVE.md`](../lab/OLO-WAVE.md); the retronet side is
[`../lab/retronet/STATION-olo.md`](../lab/retronet/STATION-olo.md).

## Identity and source

- Public ID / `stationDir` / `SH_STATION`: `olo`. Display name: Olo 2026.12.20.
- Slot / UDP port / VMID: `228` / `54228` / `228`. Archetype `apple-studio`,
  era year 2026, `ui: desktop`, pointer `abs` (`qemu-usb-tablet`), 30 fps,
  audio declared on.
- Guest: Fedora 45, kernel `7.2.11-300.fc45.x86_64`, mesa `26.3.2`, Olo
  `2026.12.20-7e5956e6`. License class: free/open (Fedora; Olo is MIT). The
  media is not committed; it is staged on the box.
- Guest account `olo` (password = account name; NOPASSWD sudo). Credentials
  reference only: `guest/olo`.

### Media

Staged in `/data/assets-staging/olo` (see `docs/lab/ASSETS-MANIFEST.md`).

| File | Bytes | SHA-256 |
|---|---|---|
| `Fedora-Cloud-Base-Generic-45-1.4.x86_64.qcow2` | 606732288 | `50bdc5e70f6a24f540932d15411c1c6ae9fcfa40fb990d876d83c5cc823b2ad0` (matches Fedora's `-CHECKSUM`) |
| `olo-installer-x86_64` | 50692944 | `23babaf416831569cd74a703b45b62c5a6671f21ee78c10e89cfb516682d889f` (matches upstream `.sha256`) |
| `olo-2026.12.20-7e5956e6-x86_64.tar.zst` | 711444640 | `a4f77390166a61736ee3a883907ebabd5859e3827ea920f7ede1794b27bb0339` (matches upstream `.sha256`) |
| `olo-wallpapers-2026.12.20-7e5956e6.tar.zst` | 1668210023 | `fa0f6e8757e678fc39dc963e023708f8df112a729c0ed2544b21f1dcd9927b09` (matches the bundle's `.sha256`) |

Sources: Fedora `https://dl.fedoraproject.org/pub/fedora/linux/releases/45/Cloud/x86_64/images/`;
installer and bundles `https://github.com/benmyles/olo/releases/download/v2026.12.20/`.

## Install recipe

Builder: `scripts/build-guests/tiles/olo.sh` (it reproduces the hand-proven
steps below but has **not been run end to end**; see Open items).

1. `qemu-img convert` the Fedora Cloud image to `olo.qcow2`; `qemu-img resize 24G`.
2. First boot with a NoCloud seed ISO (`cidata`): user `olo`, password `olo`,
   wheel + NOPASSWD sudo, the lab's guest ssh key; one unrestricted slirp NIC.
3. In the guest, as `olo` (the bundle's `.sha256` beside it):
   `./olo-installer-x86_64 --console --yes --login-screen --without-wallpapers --bundle ~/olo-2026.12.20-7e5956e6-x86_64.tar.zst`.
   It installs Olo's dnf dependencies, the desktop into `~/.local` and Olo's own
   login screen (`olo-login.service`). A Cloud image has no GDM/SDDM, so Olo's
   login screen is the only display manager. The installer step took 2 min 22 s.
4. Wallpapers: unpack the wallpaper pack into `~/.local` (`tar --strip-components=1`),
   which is what the installer does when it downloads it; the default
   `pack:olo-dunes` then draws.
5. Software rendering (next section): `/etc/environment` and
   `/etc/systemd/system/olo-login.service.d/10-software-render.conf`.
6. `touch /etc/cloud/cloud-init.disabled`. NetworkManager keyfiles `retronet`
   (match `driver=virtio_net`, `never-default`, IPv6 off) and `slirp` (match
   `driver=e1000e`, `never-default`, `ignore-auto-dns`).
7. Boot args (grubby) include `init_on_free=1` (see Golden). Kernel args
   measured: `no_timer_check console=tty1 console=ttyS0,115200n8
   systemd.firstboot=off rootflags=subvol=root init_on_free=1`.
8. Exhibit settings in `~/.config/olo/app_server.json`, edited with the session
   stopped: `power.*_minutes = 0`, `power.lock_on_display_off = false`,
   `screen_saver.enabled = false`, `never_lock_by_itself = true`,
   `check_for_system_updates = false`.
9. Scene: `/usr/local/bin/kh-olo-scene` composes it (below).

The guest-side files are `kh-olo-ipc`, `kh-olo-run`, `kh-olo-scene`,
`retronet.nmconnection`, `slirp.nmconnection`, `10-software-render.conf`,
`environment`.

## Software rendering — why the guest sets two variables

Upstream says Olo needs a GPU. The host has none to lend (no render node), and a
`virtio-vga` with virgl blocks `savevm`, so the golden could not exist. The
guest's dmesg shows `features: -virgl +edid -resource_blob -host_visible`.

On that device, unmodified Olo fails:

- `app_server::udev: failed to initialize gpu err=NoRenderNode`, then
  `Nothing can render on renderD128: The graphics api has found no node matching DrmNode { dev: 57984, ty: Render }`;
- `olo-login: Olo's login screen didn't show 3 times in a row; the login screen was handed to another for this boot`
  (exit status 75). A Cloud image has no other display manager to hand over to,
  so the screen stays on the console.

The gate is in upstream `crates/app_server/src/udev.rs`: a software EGL device
is refused unless `OLO_TEST_SEAT` is set. With only that set, the primary GPU is
still chosen as the render node `renderD128` while the software device registers
under `card0`; hence `ANVIL_DRM_DEVICE=/dev/dri/card0`. With both set:
`Using card0 as primary gpu`, GL renderer `llvmpipe (LLVM 23.1.6, 256 bits)`.

```
OLO_TEST_SEAT=seat0
ANVIL_DRM_DEVICE=/dev/dri/card0
```

Both go in `/etc/environment` (the person's session, via `pam_env`) **and** the
greeter's drop-in `10-software-render.conf`. This is not a supported Olo
configuration; slowness here says nothing about Olo on a real GPU. Cost,
measured: the QEMU process sits near 7 % of one core with the scene idle, guest
load average 0.06–0.2; compositor frames while animating full screen are about
25 ms (`slow frame` warnings in the session journal).

## Device set

The launcher is the truth: `streamhost/stations/olo/qemu-streamhost.sh` (its
header explains every device). `pc-q35-11.0`, SeaBIOS, KVM `-cpu host`, 4 cores
(llvmpipe and lavapipe are the GPU; app_server keeps the last core for its
loop), 4096 MB; virtio-blk `olo.qcow2` (24 GiB virtual, the **only** writable
disk, carries the vmstate); `virtio-vga` 1280x800 via EDID, no virgl; xHCI +
`usb-kbd` + `usb-tablet`; `intel-hda`; virtio-rng; two NICs in this order (PCI
slots follow declaration order and `loadvm` matches by slot):

| NIC | Backend | Guest interface | Role |
|---|---|---|---|
| `virtio-net-pci` | tap `olorn0` on `vmbr-rn` | `enp0s6`, 10.99.0.51/24 by DHCP | retronet web plane |
| `e1000e` | slirp `restrict=on`, hostfwd `127.0.0.1:5928` → guest sshd | `enp0s7`, 10.0.2.15/24 | exec channel only |

The two models differ on purpose so the NetworkManager keyfiles can match by
driver. Audio is declared (`intel-hda`, PipeWire in the guest) but unproven by
ear.

## Ready scene

Logged in as `olo` on Olo's Dunes wallpaper, 1280x800: Deskbar top right
(Workspace 1; Browser, Terminal), Tracker's desktop icons (the disk `olo`,
Home, Trash), Olo Browser at (40,44) 830x520 on `http://search.retronet/` (the
AltaVista-styled retronet page), and in front and focused an Olo Terminal at
(650x350 at 360,410) on a bash prompt; pointer at (700,600). The Deskbar clock
ticks once a minute, so compare captures at a fixed machine instant
(`stop; loadvm golden; stop; screendump; cont`).

Olo has no autologin. A cold boot stops at Olo's login screen (password = the
account name `olo`); the golden is what makes the logged-in desktop an exhibit.
Do **not** send Ctrl+Super+Q: it locks the screen and leaves the next visitor at
a password prompt until the next reset. The keyboard profile is Olo's Mac one,
so Command is the Super key; the Terminal holds the keyboard after a reset.

Olo Doctor posts suggestions and two findings in the tray (realtime threads not
allowed for the account; the login screen failed once during bring-up). They are
left as found. "Allow Realtime" is deliberately **not** applied: it gives the
compositor realtime threads, which on a CPU-rendered guest is a risk, not a help.

## Golden / reset

Reset mode `loadvm`, snapshot `golden` inside `olo.qcow2`. Baked 2026-12-21
(16:15:53 UTC) on the final launcher; VM_SIZE **1.5 GiB**, VM_CLOCK
`0000:10:37.316`; disk 9733210112 bytes apparent, 5.2 GiB allocated at bake.
Recapture only through `ssh lab 'checkpoint-guard recapture olo'`; checkpoint,
launcher and device set are one combination.

- **Restore proof.** QEMU was killed by pidfile after typing `echo dirty-scene`;
  the production launcher started a fresh process with `-loadvm golden -S`; the
  `screendump` before `cont` is byte-identical (`cmp`) to the baseline taken at
  `stop` before `savevm`.
- **After restore:** `ssh olo@127.0.0.1 -p 5928` answers, `curl
  http://search.retronet/` returns 200, and `uname -sr` typed over QMP echoes
  `Linux 7.2.11-300.fc45.x86_64` in the Terminal.
- **vmstate size.** The first bake was 3.86 GiB: a just-unpacked 1.6 GB
  wallpaper pack had filled the page cache, and Linux does not zero freed pages,
  so `savevm` stored all of them. The shipped bake boots with `init_on_free=1`
  and runs `echo 3 > /proc/sys/vm/drop_caches` just before `stop; savevm`;
  freed pages are zero pages, which the vmstate skips.
- **Clock.** The guest clock is not disciplined (no NTP route) and resumes from
  the golden's instant after every reset.

## Pointer and input

`usb-tablet` absolute, libinput, no guest agent, no calibration. Proof: a QMP
absolute move + left click at framebuffer (300,300) focused the Terminal, read
back from Olo's own `list_windows` (`focused: true`). Keyboard: typing over QMP
reaches the focused Terminal (the `uname -sr` echo above).

## Driving the guest (text first)

`labctl exec olo "<cmd>"` runs over ssh (`olo@127.0.0.1:5928`, NOPASSWD sudo).
In the guest:

- `kh-olo-ipc '<json>'` — one request to Olo's app_server IPC (one JSON line on
  `$OLO_SOCKET`): `{"type":"list_windows"}`,
  `{"type":"place","id":N,"frame":{"x":..,"y":..,"width":..,"height":..}}`,
  `{"type":"activate","id":N}`, `{"type":"close","id":N}`.
- `kh-olo-run <program> [args]` — start a program inside the session
  (`olo-terminal`, `olo-browser <url>`, `olo-tracker <dir>`).
- `kh-olo-scene` — recompose the exhibit scene.
- `olo-session reload` restarts app_server in place; windows survive.

## Web plane

On the retronet web plane only: no route to the internet (see
`STATION-olo.md` for the containment table). Olo Browser (Ladybird engine)
renders the AltaVista-styled `http://search.retronet/`. There is no ICQ/IM plane
(no period client).

Evidence (2026-12-21 bring-up, sandbox paths removed at teardown):
`/data/vms/sandbox/olo/proof/login-screen.png`,
`/data/vms/sandbox/olo/proof/web-plane-search-retronet.png`,
`/data/vms/sandbox/olo/proof/golden-baseline.png`. The lasting frame is the
committed golden baseline, `spa/public/posters/olo/desktop.webp`.

## Open items

1. No ICQ/IM plane: no period client; web plane only.
2. `scripts/build-guests/tiles/olo.sh` reproduces hand-proven steps but has not
   been run end to end.
3. The guest clock is not disciplined and resumes from the golden's instant.
4. Audio is declared but unproven by ear.
5. The retronet DHCP reservation and `rn-verify.sh olo` on the live station are
   checked at landing.

## Rollback

The golden lives in `olo.qcow2`; a bad bake is replaced by recapturing through
`checkpoint-guard` (never retire a golden before its replacement is
restore-proven). Disabling the station is a registry change (`enabled`), not a
file removal.
