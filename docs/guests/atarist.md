# Atari ST + EmuTOS GEM desktop — gallery station notes (:8116)

**Guest:** a captured **Debian 13 (trixie) x86_64 kiosk** running **Hatari** (WINDOWED),
emulating an **Atari ST** that boots **EmuTOS** straight to the **GEM desktop**.
A **kiosk** (see **`streamhost/docs/BRIDGE.md`**, ref impl = the c64
station) — streamhost captures the Linux framebuffer + AC97 audio (the ST **YM2149**
routed through ALSA) exactly like every other station.

**Shared base:** `/data/vms/bridge/bridge-base.qcow2` (read-only backing; built by
`scripts/build-guests/lib/bridge-base.sh`). Contains VICE(x64sc)+**hatari**+cap32 + the
bare-X kiosk + `/opt/bridge/media/etos1024k.img`.
**Build script (station):** `scripts/build-guests/tiles/atarist.sh` (thin overlay + kiosk
`launch.sh` + checkpoint capture + audio verify).
**Station dir (host):** `/data/vms/streamhost/stations/atarist/` — `overlay.qcow2` (thin,
on the base; holds the INTERNAL `golden` snapshot), `qemu-streamhost.sh`, `station.env`.
**Mounted application disk:** guest folder `/opt/bridge/media/atarist-apps`, exposed
by Hatari as writable GEMDOS drive **C:** (`--harddrive ... --gemdos-drive C
--protect-hd off`). Root `EMUDESK.INF` creates four GEM desktop launchers and F1-F4
shortcuts.
**Proof:** clone `/data/vms/sandbox/atarist-apps-codex-0715/apps-top.png` and
`pacman-launch-final.png`; live `/data/vms/streamhost/stations/atarist/proof/` contains
`apps-desktop-final-cold-restart.png`, `pacman-final-golden.png`, and
`apps-desktop-final-loadvm.png`. All are real QMP framebuffer screendumps. Clone
desktop/app SHA-256 values are
`d565ba45570181e8a67ab423931eae6499585e8ec09d9843b7bf1e87be840caf` and
`df64a9b783c05fb36c4c8e07f0e61ee447e994942229a39b4a4252490659384b`;
the final live app framebuffer is
`ee9ae8e8d7bed716aa02c8c4575ec3036c8114802371502155bbbc8d62590dd9`.

## License
- **Hatari** (GPLv2) — emulator only; bundles no Atari ROMs.
- **EmuTOS** (`etos1024k.img`) — a **GPLv2 free-software** TOS replacement (the
  EmuTOS project). Freely redistributable; no Atari copyright material. Provenance
  recorded in `/opt/bridge/media/LICENSES`. (Using EmuTOS avoids the Atari TOS ROM
  redistribution question entirely — it is the clean, legal GEM desktop.)
- **AIM 3.1 (Another Image Manager)** — public-domain image-management/paint
  package, Floppyshop archive `ART-3488.zip`. SHA-256
  `a5b245ae886aaeedc7d98a0d7ae774c75c214faa567f5b3f88321c89a210e147`.
  Package description: <https://www.atariuptodate.de/en/3859/aim>; archive:
  <https://www.exxosforum.co.uk/atari/PDL/FLOPPYSHOP/dl.php?file=ART-3488.zip>
  (the builder first obtains the Floppyshop download cookie).
- **Ballerburg (original Atari ST edition)** — explicitly released as **public
  domain** by author Eckhard Kruse: <https://www.eckhardkruse.net/atari_st/baller.html>.
  Binary archive <https://www.eckhardkruse.net/atari_st/download/baller.zip>, SHA-256
  `8bcb4214cc6a30c02413f73923cabcf65437b9294f6148f3018f01bac9115d45`;
  source archive <https://www.eckhardkruse.net/atari_st/download/baller_sources.zip>,
  SHA-256 `63fb6c5aa14f4f912e4d5cff61f42fa35951932d0635b185e14da434212ed593`.
- **Pacman for GEM 0.2.5** — freeware; its included readme permits the unmodified
  archive to be distributed anywhere. Page:
  <https://www.atarimania.com/game-atari-st-pacman-for-gem_31902.html>; archive:
  <https://www.atarimania.com/pgedump.awp?id=31902>, SHA-256
  `6f33a9e7371f9fb6bd635dd6d67250e1c5adc6c0b44b609e726e0fed84f5fe3e`.
- **GEMBench 4.03** — unregistered redistributable **shareware** GEM benchmark,
  preserved in the Floppyshop PD-library archive `UTL-3762.zip`:
  <https://www.exxosforum.co.uk/atari/PDL/FLOPPYSHOP/dl.php?file=UTL-3762.zip>,
  SHA-256 `74bce9ec2c7ec4d0da144887e0a5848bde3feff165e4cdabde52c3a395824567`.

The five downloaded ZIP files are retained byte-for-byte under
`C:\ORIGINAL\`; the SHA-256 values above are verified both before extraction and
after assembly. NEOchrome and DEGAS were deliberately not bundled: the readily
available releases lack a sufficiently clear redistributable PD/freeware grant.

## Curated metadata (for the UI placard)
- **Year:** Atari ST (520ST) = **1985**; TOS/GEM desktop = 1985. EmuTOS = 2001+
  (an open reimplementation of the ST's TOS + GEM).
- **Lineage:** the Atari ST ("Jackintosh") — Motorola **68000**, **GEM** WIMP
  desktop (Digital Research), the **YM2149** PSG, built-in MIDI. Rival to the
  Amiga and the Mac; a staple of 1980s music studios and bedroom coding.
- **One line:** *"The 16-bit 'Jackintosh' — a 68000 with the GEM windows-icons-
  menus desktop and built-in MIDI, shown here on the open-source EmuTOS."*
- **Iconic era software:** the GEM desktop (DISK A/B, TRASH), NEODESK, Cubase/
  Notator (MIDI), Degas Elite, First Word.
- **archetypeHint:** **wedge-beige** — the low beige ST wedge with the chunky
  keyboard and a monochrome SM124 monitor; a mid-1980s 16-bit desktop.

## LIVE STATION STATUS (2026-07-16) — LIVE at udp/54116, four apps + UI CONFIRMED, YM2149 non-silent
- **streamhost@atarist is active** and serving udp/54116. The daemon attached to
  the QMP socket, captured the framebuffer (`first frame 640x400`), registered the
  **dbus AudioOutListener (Opus @96k)**, spawned its **ffmpeg/libx264** child, and
  `LISTENING udp/54116`.
- **Framebuffer CONFIRMED (real screendump, not inference):** the EmuTOS GEM desktop
  renders four top-row application shortcuts — **AIM 3.1**, **BALLERBURG**,
  **PACMAN GEM**, and **GEMBENCH** — plus DISK A/B, APPS C, TRASH, and PRINTER.
  Pressing F3 launches Pacman for GEM to its graphical welcome/game window. The
  accepted clone and live proof files are listed above.
- **YM2149 audio CONFIRMED non-silent:** a verify run routed the guest ALSA default
  to a real-time-paced WAV tee (slave `hw:0,0`) and injected ST keyclicks via QMP
  send-key — **PEAK=18170** (pure silence = 0), RMS_overall **1426**, loudest-1s-window
  RMS **2127** on a 48 kHz / 16-bit stereo wav; ~22% of frames non-silent. The live
  path is **YM2149 → SDL/ALSA default (hw:0,0) → AC97 → QEMU dbus audiodev → streamhost Opus**.
- **Checkpoint scene:** boots straight to the application-populated GEM desktop via
  `-loadvm golden` (INTERNAL snapshot in `overlay.qcow2`, VM_SIZE **583 MiB**, captured
  2026-07-16). Verified after an explicit `loadvm golden`, after launching Pacman
  and resetting, and after a full `streamhost@atarist` restart. The three desktop
  PNGs are byte-identical, SHA-256
  `106006ef99488c0a8983631094f74b24ac559ca83b736ff06e124cf6db6c2297`.

## THE HARD-WON RECIPE (all non-obvious, all baked into the scripts)

### Kiosk / Hatari launch (atarist.sh → /etc/bridge/launch.sh)
The verified launcher (WHY each flag — Hatari 2.5.0):
```
export XDG_RUNTIME_DIR=/run/user/$(id -u)
export SDL_RENDER_DRIVER=software    # GPU-less host: software SDL renderer, no GL
export SDL_VIDEODRIVER=x11
export SDL_VIDEO_CENTERED=1
exec hatari --tos /opt/bridge/media/etos1024k.img --machine st --monitor mono \
  --harddrive /opt/bridge/media/atarist-apps --gemdos-drive C --protect-hd off \
  --window --zoom 1 --statusbar 0 --drive-led 0 --borders 0 \
  --sound 48000 --ym-mixing model --sound-sync off --frameskips 0
```
- **`--window` (NOT `--fullscreen`)** — the SAME trap as VICE's `-VICIIfull`: real
  SDL fullscreen mode-switch renders **BLACK** in the captured std-VGA framebuffer.
  A window on the bare-X root captures correctly.
- **`--monitor mono`** — ST-high 640x400 mono, the crisp classic black-on-grey GEM
  desktop. (rgb/tv give chunky ST-low/med colour; mono is the iconic ST look.)
- **`--zoom 1` on a 640x400 X screen** (the launcher adds the `st-high` xrandr mode).
  One host pixel is one ST pixel and there are no black bands. This is what keeps the
  ST arrow under the visitor's mouse, see "Pointer" under Deviations.
- **`--sound 48000 --ym-mixing model`** — YM2149 → SDL → ALSA default → AC97. The
  AC97 card (station device set) MUST be present + `/etc/asound.conf` routes default →
  hw:0,0 (already true in the base).
- Kiosk = getty autologin `bridge` on tty1 → `startx` → `~/.xinitrc` (xset s off,
  1024×768) → `exec /etc/bridge/launch.sh` (= `exec hatari`). Because `.xinitrc`
  `exec`s the launcher, **hatari IS the X session leader**: killing hatari tears X
  down, and `systemctl stop getty@tty1` (no respawn) is the clean way to end it.

### GEMDOS application drive and launchers

- Hatari maps `/opt/bridge/media/atarist-apps` as writable drive **C:**. This is a
  normal host folder stored inside the Debian bridge overlay, not a floppy image;
  it avoids floppy-size limits and keeps the original archives with their apps.
- `C:\EMUDESK.INF` is CRLF-encoded. Its `#X` records place the four shortcuts on
  the top row; its app records select each program's working directory and bind
  **F1 AIM**, **F2 Ballerburg**, **F3 Pacman**, and **F4 GEMBench**. This also makes
  launching reliable when absolute-pointer calibration differs between clients.
- Payload layout is `C:\APPS\{AIM,BALLER,PACMAN,GEMBNCH}` and
  `C:\ORIGINAL\*.zip`. The builder downloads and SHA-verifies each original,
  extracts only these four app trees, writes `EMUDESK.INF`, transfers the folder,
  and then launches Hatari with the GEMDOS flags.

### AUDIO VERIFY — the two traps
1. **Never use a `null` slave for the WAV tee.** A `type file` default with a
   `slave { type null }` has **NO clock** — Hatari's SDL callback drains it at max
   speed and wrote a **3.16 GB** wav in seconds, filling the guest `/` and inflating
   the overlay. Use a **real-time-clocked slave = `hw:0,0`** (QEMU's AC97 free-runs
   at 48 kHz), which paces the capture to real time (~192 KB/s stereo).
2. **The streamed ALSA wav header is not backpatched** — its frame-count field stays
   0/placeholder, so Python's `wave` module reports 0 frames. Measure by reading the
   **raw PCM after the `data` chunk** as int16-LE and computing PEAK/RMS with numpy.
   Sound source = EmuTOS's **YM2149 keyclick** (one click per ST key) driven by QMP
   `send-key` (`/root/cdrv.py <qmp> key a`). See the AUDIO VERIFY block in atarist.sh.

## The MT-32 on the MIDI port

The ST was the first home computer with MIDI sockets, and a Roland MT-32 (1987) was what many had
on them. Here one is on MIDI OUT, and its sound comes out of the station's own.

**A visitor:** double-click MASTERTRACKS on the desktop (or F5), File > Open, a song, OK, then Play
(or the space bar). The first click on a window at the back only brings it to the front, so the Play button
may need a second one. Stop ends it. The songs are from *Ultima Underworld* I and II (Origin, 1992 and
1993): written for the MT-32 and its factory sounds. A General MIDI song has the wrong sounds on it,
which is why the program's own SKY.MTS is left out.

| part | where |
|---|---|
| Hatari 2.5.0 with the synth in it (Munt's libmt32emu 2.7.2, LGPL 2.1+) | `emulators/build-hatari-mt32.sh`, `emulators/hatari-mt32/` |
| ROMs (control 1.07, PCM), program, songs; never committed | `/data/vms/streamhost/assets/atarist/`, checked by `lib/atarist-mt32.sh` |
| in the kiosk | `/opt/bridge/mt32/`, `C:\APPS\MTPRO`; the launcher before it is `/etc/bridge/launch.sh.no-mt32` |

**Why inside Hatari.** Debian's Hatari can only write MIDI bytes to a file (`--midi-out`). A synth
beside it would need the sound card shared (one more buffer) and would get a whole picture's worth of
notes at once, because Hatari computes a frame and then sleeps. In the emulator the synth is rendered
for the same samples as the YM2149, up to the CPU cycle of each byte. It is also part of the same
process, so a checkpoint holds it whole: a restore brings back the quiet synth of the desktop, and a
paused station is silent in the middle of a note and goes on with it. A reset of the ST sends the synth
"all notes off". From the byte to the first sample of a snare is 0.4 ms; what the visitor waits for is
Hatari's own buffer (2048 samples, 43 ms) and the stream, as for the YM2149.

**The program is patched.** As published it crashed in 4 of 60 starts, with this Hatari and with
Debian's: "Panic: Illegal Instruction, pc=00000030". It puts handlers behind four VDI vectors and stores the
old vectors only after each call, so a timer tick in between jumps to address 0. `lib/mtpro_patch.py` sets
the four variables to an `RTS` first. The archive in `C:\ORIGINAL` is unchanged.

**Cost and dropouts.** Eight parts of chords take about 16 % of one labhost core, a synth with nothing
left to sound 0.1 %. In a clone with the station's priority and cores a song had two gaps in 71 s (2 and
10 ms). They are Hatari's: when it is late, `Audio_CallBack` fills up with silence. A clone in the idle
class, short of CPU, has hundreds, so do not judge the sound there. `--sound-sync on` was not
clearly better in that state and has not been tried at the station's priority.

**Sound after an underrun.** SDL 2 gives up the sound card for good when it finds an underrun while waiting
for it, and a kiosk was then silent until its next restart. `0002-sound-again-after-an-underrun.patch` opens
it again. Debian's Hatari has this fault.

**The display.** `mt32.lcd` in the station's directory: bytes 0-19 are the 20 characters, a newline, the
MIDI MESSAGE lamp as `0` or `1`, a newline; the rest of the 1 MB is empty. Character 1 is the full block
that marks a part that sounds; all others are ASCII. Hatari writes it when it changes. The file is the
memory of an `ivshmem-plain` device of the kiosk's machine, which the checkpoint includes, so after a
reset it shows the synth's display of that moment and not the last visitor's. It is all zero from a start
until the restore, and keeps its last text while the station is stopped.

What it shows is Munt's model of the first MT-32: `1 2 3 4 5 R |vol:100` with blocks for the parts that
sound, a part's new sound for 1.3 s (`2|Strings|Str Sect 1`), a song's own message, or the error message
of a damaged system exclusive message.

**In the 3D hall** the music is heard in the whole room, whoever plays it: from where the machine stands, quieter
further away, and on without a gap when one gets up (`spa/src/museum/useRoomSound.ts`, `hall/roomSound.ts`). It is
a second, watching session (`?watch=1`), and a session keeps the station awake, which takes 0.9 of a core (measured
2026-12-27, an empty desktop). So the hall first asks `GET /sounding/atarist` (`scripts/serve/station_sounds.py`), which
reads `mt32.lcd` and wakes nothing: there is music while the display has blocks and changes. 20 s after the last of it
the hall lets go, and the station pauses as ever. The YM2149 alone does not call the hall. Whoever may use the station
hears it, but not a browser without WebTransport or WebCodecs.

**Sources.** *MT-32 Owner's Manual* (Roland, 1987) for the display, the parts (MIDI channels 2-9, rhythm
on 10) and the 128 factory sounds; Munt's `Display.cpp` for the timing.
Master Tracks Pro 3.6 (Passport Designs, 1990) was released to Atari users by its owner GVOX through
Tim's Atari MIDI World, `https://www.exxosforum.co.uk/atari/mirror/tamw/mtpro.htm`. The songs:
`https://www.oocities.org/ukcave/ultimamidi.html`; `lib/mt32_song.py` gives them a track a channel.

## Ports (assigned — CONFIRMED live 2026-07-08)
- streamhost UDP (WebTransport): **54116**.
- ssh hostfwd (host→guest :22, for `labctl exec` later): **127.0.0.1:5816**
  (guest user `bridge`, key `/data/vms/bridge/bridge_key`).
- UI web port (reserved for integration): **8116**. VMID **216**.

## Proven raw QEMU profile (the exact station device set — MUST match checkpoint capture)
```
qemu-system-x86_64 -name streamhost-atarist -enable-kvm -m 1536 -smp 2 -cpu host -rtc base=localtime \
  -drive file=overlay.qcow2,if=ide,format=qcow2 -boot c \
  -vga std \
  -display dbus,p2p=on,audiodev=snd0 \
  -audiodev dbus,id=snd0,out.frequency=48000,out.channels=2,out.format=s16 -device AC97,audiodev=snd0 \
  -usb -device usb-tablet \
  -netdev user,id=n0,hostfwd=tcp:127.0.0.1:5816-:22 -device e1000,netdev=n0 \
  -loadvm golden   # when the snapshot is present
  -qmp unix:qmp.sock,server=on,wait=off -pidfile qemu.pid
```
Recapture the checkpoint only with the guard. It must see the screen change, and F5 opens Master Tracks Pro:
```
CPG_DIRTY_CMD="labctl key atarist f5; sleep 9" checkpoint-guard recapture atarist
```
With a golden present the launcher boots into it, so something installed and followed by a power-off is
lost. Recapture before the restart, or start once without `-loadvm golden`.

## Deviations / caveats
- **Overlay is larger than the c64 station's (~4.1 GB apparent vs 790 MB).** The
  aborted `null`-slave audio-verify balloon (see trap #1) left ~3 GB of allocated
  qcow2 clusters even after the guest deleted the file + `fstrim`. Harmless on the
  **ZFS-compressed `/data`** (the zeroed clusters compress away — `df /data` is
  healthy), and functionally irrelevant. To compact it you'd `qemu-img convert`,
  which would DESTROY the checkpoint — so it is left as-is.
- **Pointer:** `SH_POINTER=abs` via usb-tablet -> guest X -> SDL -> Hatari's emulated
  ST mouse. The last hop is RELATIVE: Hatari adds SDL's `xrel/yrel` to the IKBD, and
  in a window it does not divide them by `--zoom` (`Main_HandleMouseMotion`; only
  fullscreen sets an SDL logical size). Until 2026-12-23 the kiosk ran `--zoom 1.6` on
  a 1024x768 screen, so the arrow moved 1.6 times too far, was clamped at the ST's
  edge, came back by a different amount, and lost all motion made over the black bands:
  it stood 14-34 % of the picture away from the mouse, or out of sight. With the X screen,
  the window and the ST screen all 640x400 the gain is 1 and both sides clamp at the
  same edges, so an offset cannot build up. Measured over five long moves with edge
  pushes: the arrow's tip within 1 px of the commanded point every time.
  F1-F4 also launch the four programs.
- **QEMU user-network after an in-process restore:** `labctl reset atarist`
  (`loadvm golden`) restores the correct app desktop, but the existing QEMU
  process can subsequently accept hostfwd TCP/5816 without completing the guest
  SSH banner. A `systemctl restart streamhost@atarist` starts fresh QEMU slirp,
  loads the same checkpoint, preserves the identical framebuffer, and restores SSH.
  The live station was left in this cold-restart/SSH-healthy state.
- **Windowed, not true-fullscreen:** real SDL fullscreen renders black in capture. The
  window covers the whole 640x400 X screen, so nothing is lost.
- **Rollback for the 2026-07-16 app recapture:** pre-change overlay copy
  `/data/vms/streamhost/backups/atarist-apps-20260715T234437Z/overlay.qcow2`,
  SHA-256 `144888cdb7e3cef500e5d6765e8b840036c56f63d0092aa86d8e5f9728c787bf`.
  Stop `streamhost@atarist` (its ExecStop kills only the pidfile-owned QEMU), copy
  that file over the station overlay with `nice -n15 cp --reflink=auto`, then start
  the service. The backup contains the prior internal `golden` (543 MiB, dated
  2026-07-15 10:57:58).
