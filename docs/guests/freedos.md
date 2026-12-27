# FreeDOS 1.3 retro-games station

The station boots a 512 MiB qcow2 directly to `MENU.BAT`, with seven DOS games, Microsoft Word 5.5,
Deluxe Paint II and Arachne 1.99 GPL. Wolfenstein 3D stays on the disk but is not in the menu: v1.4
shareware gives a black screen under QEMU, also with `noal`, `nosb` and `nojoys`.
`[A]` opens Arachne's local desktop page (`ARACHNE.BAT file:home.htm`), not a web
address, so it does not start with a network error. Golden recaptured 2026-12-27
with this menu. The authoritative launcher is the `freedos` stanza in
`streamhost/stations-manifest.sh`:
`pc-i440fx-11.0,acpi=off,pcspk-audiodev=snd0`, host CPU under KVM, 64 MiB, two
vCPUs, the std VGA, SB16, AdLib, an NE2000 PCI NIC, and a PS/2 relative mouse. The
machine's existing PC speaker is routed to the same `snd0` backend; this is
required by Commander Keen 1 and Cosmo's digital effects.

## Display card and frame rate

The station uses `-vga std`, not Cirrus. QEMU's Cirrus model sends every write in
VGA mode 13h out of KVM. On it, Duke Nukem 3D refreshed only the top quarter of its
picture (about 20 changes per second there, 3-4 in the rest), and its VESA mode
showed the pages at a wrong offset. The std VGA maps mode 13h straight to memory.
Measured on a clone 2026-12-24: Duke 28-33, Doom 35, Freedoom 31 and Quake 40
changes per second over the whole picture (40 was the sampling limit).

The menu runs `FDOOM13H.EXE`. `FDOOM.EXE` draws in the planar mode Y, which leaves
KVM on every write on any card and gave 3-7 frames per second. `FDOOMVBD.EXE` is as
fast as 13H, but its display surface is 320x200 instead of 640x400, so the stream
loses colour detail.

## Game audio configuration

QEMU's SB16 plays digital effects but has no FM chip, so the launcher adds
`-device adlib` on the same audio backend. FastDoom's `FDOOM.CFG` sends effects to
the Sound Blaster (3) and music to AdLib (2); Duke3D uses Sound Blaster (0) for
effects and AdLib (3) for music. With 0 for music Duke turns the card's mixer, which
QEMU's sb16 lacks, so its volume does nothing. Its effects volume still does nothing,
and Duke clips loud effects in its own mixing: they alone reach +3.5 dB after Opus.
Doom's `music_volume` is 15, the maximum: at the default the FM music was more than 30 dB below the effects.
Without the adlib device either title stops during sound initialization.
Quake, Cosmo and Jill use their own configs. Keen 1 is PC-speaker-only; Cosmo's
effects also use the PC speaker. The adlib device is part of the golden's device set.

The audiodev carries `nsamples=960,timer-period=2500`. QEMU's adlib model writes
only up to the end of its own ring per callback, so with the dbus default (480
samples, 10 ms tick) it delivers half of real time, and the mixer holds the SB16
back with it: the stream had a hole in every 40 ms. Measured on a clone, seconds of
sound per second: default 0.49, 960 samples 0.98, 960 samples with a 2.5 ms tick 1.00.

## Rebuild

Run `scripts/build-guests/tiles/freedos.sh` as root on the QEMU build host. `OUT_DIR`
and `WORK_DIR` select non-canonical artifact and cache directories; their
defaults remain `/data/gallery-guests/FreeDOS` and its `.build-work` directory.
The host needs the tools checked by the script plus `id-shr-extract` (Debian
package `dynamite`) for the Wolfenstein 3D shareware installer stream.

Important pinned inputs found during the 2026-07-14 trial:

- Wolfenstein 3D v1.4 shareware is `1wolf14.zip`, sha256
  `cb2a2ef7ecef14152c65ff93cc3b84fbd3e8eb0c5c1de41a6fc8cdef559451a8`.
  The builder accepts the freely distributable `*.WL1` episode only and refuses
  registered `*.WL6` data.
- Quake is the 18,079,976-byte `QUAKE_SW.zip`, sha256
  `b8e3e9c9f875dc6dda5ebdb9c2434bdfb3ece86c516089ebfe5c12106fffe7c1`.
- Arachne is `a199gpl.zip`, sha256
  `ecc820ddc33c2ecbe64113d773b05e8eaac8eedd32f1ac7768bf3091de1b5ac8`.

### Cosmo + Jill (not bundled in the repo)

`scripts/build-guests/assets/freedos/cosmo.zip` and `.../jill.zip` are **not
shipped in this repo**. Cosmo's outer archive.org zip also bundles the
registered (paid) episodes 2-3 alongside the freely-distributable episode 1
that the builder actually stages; keeping that zip out of a public repo
avoids redistributing the registered data even though only ep.1 is used.

`freedos.sh` handles both automatically: at build time it downloads them from
archive.org and verifies the result against a pinned hash —

- `cosmo.zip`: `https://archive.org/download/msdos_Cosmos_Cosmic_Adventure_-_Forbidden_Planet_1992/Cosmos_Cosmic_Adventure_-_Forbidden_Planet_1992.zip`,
  sha256 `d7197b6b86170c808714e591faa29b028b7ad13bf45c34d66425934c0c5245f8` (1 406 899 bytes)
- `jill.zip`: `https://archive.org/download/msdos_Jill_of_the_Jungle_1992/Jill_of_the_Jungle_1992.zip`,
  sha256 `ab09c4674f7c43e3ea80b9e22b250da442f471c3877e5d5410c9ba6c1366f837` (271 977 bytes)

For an air-gapped rebuild, drop a local copy at
`scripts/build-guests/assets/freedos/{cosmo,jill}.zip` (gitignored) and the
builder uses it in place of the download — still hash-verified against the
same pins, so a stale or wrong file is refused loudly rather than silently
captured in.

The Arachne outer zip contains an old solid-RAR DOS self-extractor. Current 7z
can create the directory names but leaves zero-byte files and reports an
unsupported method. The builder therefore rejects trees unless both
`ARACHNE.BAT` and `CORE.EXE` are non-empty, boots only its private raw disk to
answer the self-extractor's two `y` prompts, validates those files, and removes
the spent self-extractor before making the final qcow2.

## One-time Arachne runtime click

On Arachne's first launch, inspect the 720×480 framebuffer and click the button
labelled **Try selected graphics mode**. In the 2026-07-14 acceptance run the
software cursor began near `(326,244)`. Two QMP relative moves, `(38,46)` then
`(19,18)`, placed its visible tip at approximately `(494,428)` inside that
button. The exact click was one QMP `input-send-event` left-button down event,
followed 200 ms later by the matching left-button up event. The next framebuffer
showed Arachne's installation/defaults page, proving the click registered.
`Alt+X` then returned to the normal games menu for the checkpoint scene.

## Fresh builder trial (2026-07-14)

The final empty-directory run was
`/data/vms/sandbox/repro-freedos-1784060537`. The builder took 262 seconds,
including the isolated Arachne extraction and a real QMP boot-menu screenshot.
It emitted a 320,654,848-byte qcow2 before snapshotting (512 MiB virtual).

Acceptance used a launcher equivalent to the manifest with private VNC/QMP
endpoints. QMP `send-key` `a` reached the Arachne video wizard; the click above
was visually checked; `Alt+X` returned to the expected menu. `savevm golden`
recorded a 2.4 MiB VM state. A fresh QEMU process with `-loadvm golden` reported
`running` and, after framebuffer refresh, showed the complete menu again. The
final qcow2 was 323,813,376 host bytes (306 MiB allocated); builder plus
acceptance took 808 seconds. The trial directory measured 1.5 GiB before
deletion.

## Word and Deluxe Paint (2026-12-27)

`W` in the menu starts Word 5.5 (`C:\WORD`), `P` starts Deluxe Paint II (`C:\DPAINT2`) with `DP.EXE F`,
320x200 in 256 colours (mode 13h, the fast one on this card, see above). The builder installs both:

- Word: archive.org item `wd-55-ben`, `Wd55_ben.exe`, the full copy Microsoft gave away as its year-2000
  update; sha256 `0bcc30dc4e7b48e714178e0e6c87d392c51d5b71079f7a7e319602b26f239113`. Its files are KWAJ-compressed
  (`lib/kwaj.py`). Leave `SCREEN.VID` out: Word calls it invalid at every start, and works without it.
- Deluxe Paint: archive.org item `dpii_20260707`, `Disk.zip`; sha256
  `ca0aadddf2482236e9b29fbe0ca6eedf816c692fb09c76e42ace4a7e309ea964`.

Leaving either brings the menu back. The menu keeps one core busy while it waits for a key
(FreeDOS's `CHOICE` polls); the old golden did the same, and the idle pause stops it.

The live disk was changed offline: the golden's content as a raw image, the two directories and the menu
added with mtools, a cold boot to the menu, then `checkpoint-guard recapture freedos`.

## Fax

(408) 555-0106 on the museum's telephone exchange ([`MUSEUM-PHONE.md`](../lab/MUSEUM-PHONE.md)), a modem on COM1. BGFAX 1.70 in
`C:\BGFAX`, behind F in the menu; `FAX.BAT` and the menu are in `scripts/phone/kit/freedos/`.
A letter is typed with `COPY CON` (F6 ends it) and `MAKEFAX` makes the page. The machine answers
only while it waits (1), so it is in no phone book.
