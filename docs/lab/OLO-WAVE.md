# olo wave — ledger (2026-12-21)

Station `olo`: **Olo 2026.12.20** (commit `7e5956e6`), a Rust/Wayland desktop "in
the spirit of BeOS" (<https://olo-desktop.com/>, source
<https://github.com/benmyles/olo>, MIT), on its supported base **Fedora 45**
(x86_64). Tier 1, host-native QEMU/dbus. Sibling scaffold: `ravynos`.

## Allocation (`wave.sh alloc olo --retronet`)

| Station | Session | Slot / UDP / VMID | X-warp | retronet (addr / tap / chain / UIN) |
|---|---|---|---|---|
| olo | olo | 228 / 54228 / 228 | — | 10.99.0.51 / `olorn0` / `OLORN-IN` / — (web plane only) |

Guest sshd hostfwd (exec channel): `127.0.0.1:5928` (claimed `port/5928`).
Hardware tuple: `modernMini|lcdC|keyboardG|paramMouseE`.

## Media (measured on the box, `/data/assets-staging/olo`)

| File | Bytes | SHA-256 | Upstream |
|---|---|---|---|
| `Fedora-Cloud-Base-Generic-45-1.4.x86_64.qcow2` | 606732288 | `50bdc5e70f6a24f540932d15411c1c6ae9fcfa40fb990d876d83c5cc823b2ad0` (matches `Fedora-Cloud-45-1.4-x86_64-CHECKSUM`) | `https://dl.fedoraproject.org/pub/fedora/linux/releases/45/Cloud/x86_64/images/` |
| `olo-installer-x86_64` | 50692944 | `23babaf416831569cd74a703b45b62c5a6671f21ee78c10e89cfb516682d889f` (matches upstream `.sha256`) | `https://github.com/benmyles/olo/releases/download/v2026.12.20/` |
| `olo-2026.12.20-7e5956e6-x86_64.tar.zst` | 711444640 | `a4f77390166a61736ee3a883907ebabd5859e3827ea920f7ede1794b27bb0339` (matches upstream `.sha256`) | same release |

## Install recipe (proven 2026-12-21, 2 min 22 s for the installer step)

1. `qemu-img convert` the Fedora Cloud image to `olo.qcow2`, `qemu-img resize 24G`.
2. First boot with a NoCloud seed ISO (`cidata`): user `olo` / password `olo`,
   wheel + NOPASSWD sudo, the lab's guest ssh key. One unrestricted slirp NIC.
3. In the guest, as `olo`:
   `./olo-installer-x86_64 --console --yes --login-screen --without-wallpapers --bundle ~/olo-2026.12.20-7e5956e6-x86_64.tar.zst`
   (the bundle's `.sha256` beside it). It installs Olo's dnf dependencies, the
   desktop into `~/.local`, and Olo's own login screen (`olo-login.service`);
   a Cloud image has no GDM, so Olo's is the only display manager.
4. **Software rendering.** Olo's compositor refuses a software EGL device
   ("no GPU it can render on"; `olo-login` exits 75 after three tries). Two
   environment variables put it on upstream's own test-seat path, which
   composes with llvmpipe on the plain virtio-gpu KMS node:
   `OLO_TEST_SEAT=seat0` and `ANVIL_DRM_DEVICE=/dev/dri/card0`, in
   `/etc/environment` (the person's session, through `pam_env`) AND in
   `/etc/systemd/system/olo-login.service.d/10-software-render.conf` (the
   greeter). Without the second variable the primary GPU is chosen as
   `renderD128` and never matches the software device registered on `card0`.
5. `touch /etc/cloud/cloud-init.disabled`; NetworkManager keyfiles `retronet`
   (match `driver=virtio_net`, `never-default`) and `slirp` (match
   `driver=e1000e`, `never-default`, `ignore-auto-dns`).
6. Exhibit settings in `~/.config/olo/app_server.json`, edited with the session
   stopped: `power.*_minutes = 0`, `power.lock_on_display_off = false`,
   `screen_saver.enabled = false`, `security.never_lock_by_itself = true`,
   `check_for_system_updates = false`.

## Device set (the launcher is the truth: `streamhost/stations/olo/qemu-streamhost.sh`)

`pc-q35-11.0`, SeaBIOS, KVM `-cpu host`, 4 cores, 4096 MB; virtio-blk
`olo.qcow2` (the only writable disk, carries the vmstate); `virtio-vga`
1280x800 (no virgl); xHCI + usb-kbd + usb-tablet; intel-hda; virtio-rng;
`virtio-net-pci` on tap `olorn0` (retronet); `e1000e` on slirp `restrict=on`
with the sshd hostfwd.

## Streams

| Stream | Owns |
|---|---|
| golden (coordinator) | launcher, `station.env.fixture`, registry `runtime`/`reset`/`operator`/`stream`/`retronet`, `docs/lab/retronet/STATION-olo.md`, bootrec arm |
| spa | `registry/posters/olo.md`, hero + frames, registry `museum`/`spa`/`demoProgram`/`title`, keyboard profile |
| build+docs (after golden) | `scripts/build-guests/tiles/olo.sh`, `docs/guests/olo.md`, `ASSETS-MANIFEST.md`, `check-assets.sh`, `os-media-catalog.md`, `GUEST-TIERS.md`, release-notes fact |

## Golden (baked 2026-12-21T16:15:53Z on the final launcher)

| | |
|---|---|
| Snapshot | `golden` in `olo.qcow2` — VM_SIZE **1.5 GiB**, VM_CLOCK `0000:10:37.316` |
| Disk | `olo.qcow2`, 24 GiB virtual, 9733210112 bytes apparent / 5.2 GiB allocated at bake |
| Scene | composed by `/usr/local/bin/kh-olo-scene` in the guest: Olo Browser on `http://search.retronet/` at frame (40,44) 830x520, Olo Terminal at (360,410) 650x350, activated; then one click at (700,600) and `clear` |
| Restore proof | QEMU killed by pidfile after typing `echo dirty-scene`; the production launcher started a FRESH process with `-loadvm golden -S`; `screendump` before `cont` is **byte-identical** (`cmp`) to the baseline taken at `stop` before `savevm` |
| After restore | `ssh olo@127.0.0.1 -p 5928` answers, `curl http://search.retronet/` → 200, `uname -sr` typed over QMP echoes `Linux 7.2.11-300.fc45.x86_64` in the Terminal (frame) |
| Pointer | usb-tablet absolute: a QMP abs move + left click at framebuffer (300,300) focused the Terminal — read back from Olo's own `list_windows` (`focused: true`), no calibration |

**vmstate size.** The first bake was 3.86 GiB: the guest had filled its page
cache (a 1.6 GB wallpaper pack had just been unpacked) and Linux does not zero
freed pages, so `savevm` stored all of them. The shipped bake boots with
`init_on_free=1` (grubby) and runs `echo 3 > /proc/sys/vm/drop_caches` just
before `stop; savevm` — freed pages are zero pages, which the vmstate skips.

**Wallpapers.** Upstream's installer normally downloads the wallpaper pack
(`olo-wallpapers-2026.12.20-7e5956e6.tar.zst`, 1668210023 bytes, sha256
`fa0f6e8757e678fc39dc963e023708f8df112a729c0ed2544b21f1dcd9927b09`, matches the
bundle's `.sha256`). It was installed here by unpacking it into `~/.local`
(`tar --strip-components=1`), which is what the installer does; the default
`pack:olo-dunes` then draws.

## Containment — measured in the guest on the final device set

| From the guest | Measured |
|---|---|
| addresses | `enp0s6` 10.99.0.51/24 (retronet, DHCP), `enp0s7` 10.0.2.15/24 (slirp) |
| default routes | **0** (`ip route`: the two on-link routes only) |
| DNS | 10.99.0.2 on `enp0s6` only (`resolvectl dns`) |
| `curl http://search.retronet/` | 200 |
| `ping 1.1.1.1` | `Network is unreachable` |
| connect `10.99.0.1:8443` (gallery) | timed out (dropped by `OLORN-IN`) |
| connect `10.99.0.1:22` (labhost sshd) | timed out |

## Landed 2026-12-21 (main `cb279a32`)

`station-land.sh olo`, with the golden pre-staged as
`/data/vms/streamhost/stations/olo/olo.qcow2` (the tool's `--golden` swap writes
`disk.qcow2`, which is not this launcher's disk name). The first run stopped at
station-up: the smoke rig's streaming daemon still held udp/54228 because its
QEMU had been quit by hand first, so step 8 found no rig socket and skipped
`smoke-rig.sh --down`. Taking the rig down and re-running finished the window.
**Take the smoke rig down with `smoke-rig.sh <id> --down` BEFORE stopping its
QEMU.**

Live proofs: `labctl reset olo` → frame equals the golden scene;
`labctl exec olo` → `search.retronet` 200 and Olo's `list_windows` shows the
Browser and the focused Terminal at the baked frames; `labctl type olo
'cat /etc/fedora-release'` + Return → `Fedora release 45 (Forty Five)` in the
Terminal (shot); `rn-verify.sh olo` OK.
