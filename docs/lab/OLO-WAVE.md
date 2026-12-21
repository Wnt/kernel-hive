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
