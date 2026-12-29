# Nokia 9300 Communicator — Series 80 v2 — gallery station notes

Status: **LIVE and LISTED on the full ROM stack** (baked 2026-09-25 by agent
D2, switched to the ROM stack by agent S1 per operator decision 28, listed per
operator decision 29; **golden v4 with period software and media** since
2026-09-28, agent CB3 per decision 32; **golden v5, printing to hpm477, and
File manager opening every document the device saves** since 2026-12-20) —
host-native EKA2L1 in a
systemd-nspawn sandbox, the firmware's own window server, font and bitmap
server and Eikon painting the screen, the daemon capturing a pinned 1280x400
Xvfb whose root is the 640x200 inner screen at exactly 2x. Measured facts only;
the museum's prose is on the poster (`registry/posters/nokia9300.md`). Research
record: `docs/lab/research/candidate-symbian-s80.md` (branch
`worktree-symbian-s80-research`).

**Guest:** an emulated **Nokia 9300 Communicator** (type RAE-6; TI OMAP1510,
ARM925T at 150 MHz, 64 MiB RAM, 640x200 inner display in 65,536 colours, full
QWERTY keyboard, clamshell) running its **own firmware 5.22 of 2005-11-16** —
Symbian OS 7.0s (EKA1 kernel) with the Series 80 v2 interface. The station
opens at **Desk**, the Series 80 shell: date header, the Personal / Office /
Media / Tools groups, Clock and Nokia.com, and the status pane at the lower
left (skin, clock, no-network and battery indicators). No pointer and no touchscreen: Series
80 is driven by four command buttons beside the screen, eight application
buttons below it, a joystick and the keyboard.

## Identity

- Public ID / station dir: `nokia9300` (registry id == `stationDir` == `SH_STATION`)
- Slot / UDP port / VMID: `219` / `54219` / `219`; Xvfb display `:119`;
  container uid base `2621440` (40 x 65536) — all `kh-claim`ed by session `nokia9300`
- SPA: archetype `putty-lcd` (early-2000s flat LCD; `touch-phone` would put a
  keyboard-only exhibit on the touch recognizer), ui kind `mobile`, keyboard
  family `nokia9300`. Scene tuple `modernMini,lcdA,keyboardH,none` is
  PROVISIONAL — the hall has no clamshell Communicator mesh.

## Emulator

**EKA2L1**, the Symbian emulator, from our fork `github.com/Wnt/EKA2L1`,
branch **`s80-integration` @ `5f91da86c`** (GPL-3; pinned in
`tiles/nokia9300.sh`), run on the **full ROM stack**. It is `0dd7cab29` (agent
I10) plus the content wave of 2026-09-28, `s80-open-doc` of 2026-12-20, the connection
work of 2026-12-23 and the fax work of 2026-12-29:

- **`s80-content` @ `93df7a8fb`** (CB1; ekatests 358/358): `--install-drive
  <c|d|e>` for headless SIS installs (default C: on Series 80; the install no
  longer crashes on the first icon outside ROM), installed apps' own masked
  icons on Desk instead of the puzzle piece, file listing in Music player,
  RealPlayer and Images (AppForDocument MIME types, the folder scan, file
  dates), Music player playback through the bundled ffmpeg (silent: no audio
  device), and the EKA1 7.0s `MessageConstructFromPtr` exec call (0x8000E8)
  behind RMRReverse's "Program closed".
- **`s80-opl-desk` @ `0c22e86bb`** (CB3): Desk's StartApp names an application
  by its `.app` path and the server loaded that file as code; a translated OPL
  program (UID2 `0x100055C1`: RMRSol, RMRGolf, RMRReverse, Atomic) is a file
  store, so Desk logged `StartApp: cannot load` and nothing opened. It is now
  handed to the OPL launcher (`0x10005D2E`), as a launch by UID already was.
- **`s80-open-doc` @ `d9bd13ac9`** (2026-12-20; ekatests 361/361):
  - File manager's Open sends `RApaLsSession::StartDocument` (7.0s op 12). The
    7.0s table answered it with KErrNotSupported ("System: Operation is not
    supported"). It now answers ops 9–13 and 19–22, with the argument layouts
    read from the S80 DP2.0 SDK's `APGRFX.DLL`: RecognizeData,
    RecognizeSpecificData, AppForDataType, StartDocument by name and by type,
    confidence and buffer size.
  - A native document (a store whose UID2 is `KUidAppDllDoc`) is typed
    `x-epoc/x-app<UID3>` and opens in its own app. Plain text is recognised by
    its content. The office, calendar and contact types carry the ROM
    recognisers' own names (`application/msexcel`, not `vnd.ms-excel`: the
    ROM's Excel converter accepts only that name).
  - `RFs::NotifyChange` waiters were never completed, so File manager showed a
    folder as it was when it opened. Creating, replacing, renaming or deleting
    an entry now completes them. `TNotifyType`: ENotifyEntry is 0 and
    ENotifyAll is 1.
  - Printing (see Printing to hpm477):
    - RSocket::Close is an orderly shutdown, not a reset.
    - Write data is copied when the request arrives.
    - An empty Write completes at once: HP Mobile Printing starts every job
      with one.
    - `RComm::Open` fails, so Infrared reports an error instead of swallowing
      the job.
- **Connection monitoring and web links @ `ddc13d3ab`** (2026-12-23; ekatests
  366/366):
  - The ROM's connection monitor server, which Tools › Conn. manager starts,
    long-polls `RConnection::AllInterfaceNotification`. That opcode (`0x55`)
    completed at once with an empty buffer, so the server took it for an
    interface going up, failed to attach and asked again without end, and the
    phone stood still. Opcodes `0x4A`, `0x55`–`0x56` and `0x5B`–`0x66` are now
    answered as the ROM's `esocksvr.dll` and `nifman.dll` answer them
    (`services/src/socket/monitor.cpp`): a notification stays outstanding until
    an interface or its sub-connection opens or closes, a data threshold is
    passed or the connection turns idle or active. A socket opened on an
    `RConnection` counts its bytes there. The Connection manager lists Web's
    connection as "Host network" with its data and duration; Disconnect ends it.
  - `AppForDocument` and `RecognizeData` type a URL by its scheme
    (`X-Epoc-Url/http`, `https`, `mailto`, `fax`, `sms`), as the ROM's
    `weburlrec.mdl` and `msgurlrec.mdl` do. The application whose AIF registers
    the type opens it, so Desk › Nokia.com opens Web on its address.
- **Summer time @ `cad16c8cb`** (2026-12-23; ekatests 368/368): see Golden ›
  Time zone.
- **Faxes @ `5f91da86c`** (2026-12-29; ekatests 369/369): see Fax. In the same build:
  - `EKA2L1_ROM_MSV` leaves the message server to the ROM (`MsvServer`). The
    emulator's own one gave the fax program a wrong service, and Documents ›
    Send › Via fax closed the program with `Fax MTMUI 2`.
  - `RApaLsSession::GetAppIcon(uid, 0|1|2)` asks for a size (24, 32 or 48
    pixels), not for a place in the application's icon list. The file dialogs
    and Insert object got the 64x50 Desk icon of Images. A list row is as high
    as its tallest icon, so Insert object opened scrolled past its rows.
  - `KDefaultDrive` is the drive of the session's own path. Saving a card in
    Contacts asked for it, and the emulator fell over.
  - The SMS socket's parameters, listing and sending, and the registration query
    3093, answer "not supported" at once. Messaging froze when a visitor had
    looked at the SIM card's numbers in the recipient list, and a text message
    stayed at "Sending". It now ends as Failed in the Outbox.

`0dd7cab29` itself is every Series 80 branch of the 2026-09-24/25 wave merged
onto upstream master `39858137e` by agents I2–I10:

- **The ROM track** (Z4, `s80-rom-full` @ `20ee52b11`, merged by I10): ROM boot
  (A: the ROM's own `ewsrv.exe`, a controlled startup through the resident
  SysState helper, `RTimer::Lock`, `FullName`, `ChangeLocale`, VideoDriver/HAL),
  ROM raw input (B: `EKeyb`, key/type socket verbs), the ROM window bridge (D:
  `ekactl list`/`focus`/`switch` answered from the ROM window server) and ROM
  `fbserv.exe` (E), plus the HLE FreeType design-size fix (F).
- **The HLE-era branches**, still in the tree and used by the parts the ROM does
  not replace: the 7.0s window-server tables (F1), application buttons (B1), the
  ROM's own keyboard tables (K1), the museum kiosk frontend and `ekactl/1`
  control socket (B2), Desk content (B6), the third-app fix (B4), an HLE DOS
  server (B5), Opera's home page (N7), icon masks (A1), clock faces (A2),
  Messaging folders (M1), the Telephone directory (T1: SecurityServer
  pre-started + a Phone Server stand-in), the status pane (S1), the key-event
  FIFO that no longer purges characters (K3), Exit and Desk icon fixes (E1), the
  locale file (L1), the Contacts New card (A5), Messaging without the storage
  note (M2), repaint remnants and volume names (C2), system notes and the SMS
  editor (M3), Documents Save as with the TrueType glyph atlas and caret (G3),
  draw modes and masked blits (G1), the Sheet cursor and formula bar (G2),
  text-field fixes (C3) and the sub-byte bitmap expander (G4).

The ROM switches are set by the fixture (`NOKIA_EMU_ENV`, one `--setenv` per
word): **`EKA2L1_ROM_WSERV=1`** (the ROM's `ewsrv.exe`; it also selects ROM
Eikon), **`EKA2L1_ROM_FBS=1`** (the ROM's `fbserv.exe`,
`Z:\System\Libs\fbserv.exe` in the log) and **`EKA2L1_ROM_MSV=1`** (the ROM's
message server). `EKA2L1_FAX_SOCKET=/work/run/fax.sock` is the fax line. The switches are presence-tested:
remove one to disable it, never assign 0. Never set `EKA2L1_ROM_STARTER` or
`EKA2L1_PRESTART` — the fork's runtime `wsini.ini` overlay starts SysState
through the ROM window-server shell and the default prestart starts
SecurityServer. With `NOKIA_EMU_ENV` empty the same binary runs the HLE window
server and FBS (the pre-switch station).

Built on labhost by `scripts/build-guests/emulators/build-eka2l1.sh` (pinned
fork commit, trixie build root under nspawn, shared ccache, mold; the configure
stamp is gated, so the binary logs `EKA2L1 v0.0.1 (s80-integration-5f91da86c)`),
sha256 `98aabafe…da25`. The configure stamp carries the branch as well as the
pin: `version.h` bakes `<branch>-<sha>`, so a pin built first under a test
branch reconfigures when it is built again as `s80-integration`. The station runs the whole installed tree (`compat/
patch/ resources/ scripts/ tools/` beside `eka2l1_qt`), not the binary alone.

Run protocol: `eka2l1_qt --device RAE-6 --run 0x101f8e4f` (Desk) with
`XDG_DATA_HOME` on a private data dir — EKA2L1 copies `compat/ patch/
resources/ scripts/` from its binary directory into `$XDG_DATA_HOME/EKA2L1` at
every start, so two instances must never share one — plus B2's kiosk flags
(`NOKIA_EMU_ARGS` in the fixture): `--kiosk --kiosk-scale 2 --kiosk-geometry
1280x400+0+0 --kiosk-home 0x101f8e4f --control-socket /work/run/ekactl.sock
--log-file /work/eka2l1.log --log-filter *:warn --no-console-log`. `--device`
must precede `--run`; `--run` swallows the next token unless it starts with
`--`. EKA2L1 ignores SIGTERM. It needs an X server with GLX; Xvfb + Mesa
llvmpipe works.

## Golden (never in git — Nokia firmware, SDK fonts, third-party SIS contents)

An EKA2L1 XDG data root: `EKA2L1/config.yml` and
`EKA2L1/data/{devices.yml, roms/rae-6/SYM.ROM, drives/{c,d,e,z}}`.
**Golden v6** (2026-12-29) = golden v4 (2026-09-28, agent CB3: golden v3.1 +
the content wave's 172-file delta) + three print-settings files (v5, see Print
settings) + the fax files (v6, see Contacts and language), with the SysState
overlay laid over it at install.

### Base (v3.1)

- Agent I2's proof golden — agent F1's working data dir `xdg-9300` of
  2026-09-24 (agent S's registration of the 9300 dump staged under
  `/data/assets-staging/symbian-s80/eka2l1-dumps/`) plus
  `C:\System\SharedData\10000865.ini`: the ROM's own default (UTF-16LE with
  BOM, CR-separated) with `LanguageSelectionDone=1`, so Startup's first-boot
  language wizard (which captures the application keys and Menu) never runs.
- The four Series 80 UI TrueType fonts in `Z:\system\fonts`
  (`swabiu/swabru/swariu/swarru.ttf`, 136 716 / 117 256 / 117 012 / 117 140 B,
  sha256 prefixes `d736f2ff` / `84f22b39` / `d2ae12fa` / `85a65da2`) from the
  S80 DP2.0 SDK's Z: drive: both dumps lack them (the ROM's own `missing.txt`
  names them) and the UI otherwise falls back to a serif.
- `devices.yml` `machine-uid: 270503387` = 0x101F8DDB, the 9300's own value.
- `config.yml`: `keyboard-layout-index: 6` (Nordic), `enable-upnp: false`.
- Agent L1's Helsinki files in `C:\System\Data`: `Wldsvr.dat` (177 B, home
  city Helsinki), `LOCALE.D00` (280 B, Finland TLocale: EDateEuropean, 24 h,
  EU summer time) and `nitzlookup.db` (99 956 B).
- Agent B6's Desk first-boot state (`apply-desk-state.sh`): `desk.ini` in
  `C:\System\Apps\desk\` (unchanged in v4); v4 replaces the other two files.
- `C:\cword` (478 B) is removed: a leftover of an old Create launch (C2).

### Content (v4, CB1's delta, operator decision 32)

Installed at bake time with `eka2l1_qt --device RAE-6 --install-drive c
--install <sis>…` on a private copy, then booted once so Desk wrote its own
link database. Everything lands on C:; no memory card is needed.

| On Desk | Package | Notes |
|---|---|---|
| RMRSol, RMRGolf, RMRReverse | RMR Software (rmrsoft.com), OPL | need the OPL V156 / OPX V157 runtime (`C:\System\Apps\Opl`, `C:\System\OPX`; no Desk icon); a pre-set `RMRReverse.ini` (3D board), because a fresh install saves an invalid board type and divides by zero |
| Atomic | Atomic 3.6, Steve Litchfield, OPL | Wayback copy of stevelitchfield.com; its start-up reminder ends the first game early; Exit = Cancel, OK, Ctrl+E |
| MMC Apps › ProTourGolf | ProTour Golf (allaboutsymbian.com, Wayback) | its ten WAVs re-encoded from unsigned 8-bit to 16-bit PCM: the bundled ffmpeg cannot decode u8 and the game crashed on its first swing |
| PuTTY | PuTTY 1.5.2 for S80 v2 (s2putty, SourceForge) | first-run random-seed and microphone prompts |
| iSilo | iSilo 6.10 S80 (isilo.com, 2013) | manual + display sample in `C:\Documents\iSilo` |
| Word To Go, Sheet To Go | Documents To Go for Series 80 2.000 (DataViz, Wayback 2005) | trial dialog, then "Make default? → No" |
| WorldMate | WorldMate for Series 80 (MobiMate, Wayback 2005) | stays in the background after Exit |

No trial or first-run state is baked, so every visitor starts on day 1 of each
trial. `C:\System\Data\Shortcuts.dat` and `C:\System\SharedData\101f8e4f.ini`
are Desk's own bytes after the installs (a boot with them baked rewrites
neither). Everything needed to rebake is kept on labhost in
`/data/assets-staging/symbian-s80/nokia9300-content-v4/`: `pkgs/` (the SIS and
zip files, `MANIFEST.md` with each source URL and sha256), `golden-v4-delta/`
+ `golden-v4-delta.sha256`, `media-out/` (CB2's conversions, `README.md`,
`ATTRIBUTION.md`), `DESK-STATE.md` and `MEDIA-PATHS.md`.

**Media** (agent CB2's conversions; none of the apps looks in subfolders, so
the files sit in each app's default "Communicator" folder, the `C:` root):

- Images: `bluemarb.jpg` (The Blue Marble, NASA / Apollo 17, 1972),
  `pillars.jpg` (Pillars of Creation, NASA / Hester and Scowen, Hubble, 1995),
  plus the 640x200 wallpaper crops `bluemwp.jpg` and `pillwp.jpg`.
- Music player: `dungeon.mp3` (Kevin MacLeod, "8bit Dungeon Boss", **CC BY
  3.0 — the credit is a licence condition and is on the poster**),
  `lvpod08.mp3` (LibriVox New Releases Podcast, May 2008, PD), and Mutopia PD
  MIDI `furelise.mid`, `bachmin.mid` (BWV Anh. 114), `minwaltz.mid`.
- Playback is **silent**: the Music player counts through a track (proven
  00:00 → 00:05 → 00:09 for the MP3 and the MIDI) but the station has no
  audio device. Accepted.
- **Video is excluded.** RealPlayer answers every tried format (3GP, MP4,
  nine variants, CB1-P) with "Format not supported": the 9300's video decoders
  are programs for the OMAP1510's DSP, and the emulator's own video component
  only serves later Symbian versions. Playing video needs a Series 80 video
  component of our own. CB2's `.3gp/.mp4` files are not in the golden.

### Print settings (v5)

The three files below are the device's own bytes. The delta and its sha256
list are kept in `/data/assets-staging/symbian-s80/nokia9300-content-v5/`.

- `C:\System\SharedData\101f8ece.ini`: the network print ports' settings,
  written in the ROM's own format (UTF-16LE, no BOM, CRLF):
  `JetDirectPrinter=10.99.0.50`, `JetDirectPort=9100`,
  `LPRPrinter=10.99.0.50`, `LPRQueueName=raw`, `LPRUserName=visitor`.
- `C:\System\Printers\apdksymbian.properties`: Control panel › Extras ›
  HP printer selection = **Monochrome LaserJet Printers** (Normal, Plain).
  HP Mobile Printing reads this file at print time and fails without it.
- `C:\System\System.ini` (350 B): the print setup the apps share, set once on
  a rig through Documents › Print › Options. It holds Connection type
  **Network (Raw)** and Printer **HP Mobile Printing**. Sheet, Presentations
  and Calendar opened with the same choice. The connection and printer are
  stored in `System.ini`, not in each app's own `.ini`.

### Contacts and language (v6)

The delta and its sha256 list are kept in
`/data/assets-staging/symbian-s80/nokia9300-content-v6/`.

- `C:\System\Data\Contacts.cdb` (17 824 B): the museum's 19 fax numbers, one
  card each with Company and Fax, and the phone's own card, "Nokia 9300" with
  555-0193, which the cover sheet prints as the sender. Typed into Contacts on
  a rig, so it is the device's own file. A new number in the exchange needs a
  new card here.
- `config.yml` `language: 10` and `Z:\system\bootdata\languages.txt` (UTF-16LE
  with BOM: `10,d`, 51, 83, 76). The dump's language is American English, 10,
  and the ROM looks for its fax cover sheets in `Documents\Templates\Fax\10`;
  with the emulator's default, 1, it says "Fax cover page template is missing".
  Without the list, or with one in ASCII, the emulator goes back to 1 or does
  not start.

### Ledger and install

- Golden v6: **3432 files, 89 967 959 B**, tree manifest sha256
  `1d99220abcf12644d1408610f4e0833759a069aab8f7981673a59906f5eb58d5` (sha256 of
  `find . -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum` inside the
  root). `SYM.ROM` 17 825 792 B, sha256
  `ca4b0bc929519b046994c8501b0135b688d8d7910d6669f4791805e3ab373596`.
- Staged on labhost at `/data/assets-staging/symbian-s80/nokia9300-golden/xdg`
  (+ `MANIFEST.sha256`); the previous goldens are kept beside it as
  `xdg.v4` (+ `MANIFEST.sha256.v4`), `xdg.v3.1` (+ `MANIFEST.sha256.v3.1`),
  `xdg.v3`, `xdg.v2`, `xdg.v1`.
  `tiles/nokia9300.sh --golden` hash-gates it, lays the overlay over it and
  installs `$STATION/golden`, keeping the previous as `golden.prev`.
- A new content bake: build the tree on a private copy, lay the delta over
  it, check the delta manifest, regenerate `GOLDEN_FILES` / `GOLDEN_BYTES` /
  `GOLDEN_TREE_SHA` in `tiles/nokia9300.sh` from the real tree (never by hand),
  stage, `--golden`, restart.
- Time zone: Helsinki. The container runs `TZ=Europe/Helsinki` (`NOKIA_TZ`)
  and EKA2L1 seeds the kernel's UTC offset from it, but the guest's world
  server follows its HOME CITY (ROM default "New York, NY"; Telephone used to
  write a New York `Wldsvr.dat`). The golden carries L1's Helsinki
  `Wldsvr.dat`, so the pane clock is Helsinki time.
- Summer time: `LOCALE.D00` keeps the summer-time bit (`iDaylightSaving`, offset
  0x54) of the day it was saved, and the golden's is a September one. The ROM's
  window server reads the file raw at boot and sets what it finds. On the phone
  the Startup application then works the bit out again from the date; it does not
  run here. So the emulator, before the guest starts, puts today's state for
  `NOKIA_TZ` into the kernel's locale and into the working copy of the file. The
  golden needs no change, in March or in October. This happens at every start and
  reset: a phone that keeps running over the change-over shows the old hour until
  its next reset.
- Date and time FORMAT: "Monday 28th September 2026" (European) and a 24 h
  clock. The fork (L1) loads `C:\System\Data\LOCALE.D00` at boot, as
  `BaflUtils::InitialiseLocale` would.
- `hosts:` map empty on purpose: the retronet's wildcard DNS names everything (see Network).
- **Overlay: `C:\System\Programs\SysState.exe`**, the resident state
  publisher that the ROM window server's `STARTUP` directive launches; it also
  publishes the window-group snapshots behind the ROM window bridge. Built from
  the pinned tree's `tools/s80-sysstate` (`build.sh` with the N-Gage SDK
  toolchain; unchanged from `0dd7cab29` to `0c22e86bb`), 2 800 B, sha256
  `6062e081…faf2`. An older helper boots but cannot serve
  `list`/`focus`/`switch`. It publishes SharedData `state.val` itself: never
  bake a `state.val` or edit ROM `wsini` bytes. Staged at
  `/data/assets-staging/symbian-s80/nokia9300-overlay` with its own
  `MANIFEST.sha256`; `tiles/nokia9300.sh --golden` checks it and lays it over
  the gated ledger golden (`GOLDEN_OVERLAY`, empty = the bare ledger).

## Sandbox

`streamhost/stations/nokia9300/x11-runtime.sh` starts `systemd-nspawn`
(`--as-pid2`, private PID/mount/net/user namespaces, host uids 2621440+, the
rootfs `--volatile=overlay`, the shared privilege set of
`scripts/lib/nspawn-unix-export.sh`, started inside the retronet netns `rn-nokia9300` — see Network):
the EKA2L1 build dir bound read-only at its
own host path, the golden read-only at `/golden`, `work/` and the X socket dir
the only writable binds; `/tmp/.X11-unix/X119` on the host is a symlink to the
sandbox's socket. The runtime root is D1's trixie tree (Qt 6.8.2 + Mesa +
Xvfb, version-matched to the build root), shifted to 2621440.

- Reaper: scoped by DESCENT from this launch's nspawn pid (perq measured a rig
  and the live station reaping each other by exe path alone). It SIGKILLs the
  container's init (nspawn's direct child) and lets nspawn exit and clean up:
  measured, a SIGTERM to nspawn never reached the inner script, and SIGKILLing
  nspawn itself orphaned the container and left
  `/run/systemd/nspawn/unix-export/<machine>` ("Mount point … exists already").
  That init-kill, and the wait/force-clear of the mount, are now the shared
  helper `scripts/lib/nspawn-unix-export.sh` (`nspawn_stop_container`,
  `nspawn_export_clear`), used by every nspawn launcher; see
  [VISION-WAVE.md §2](../lab/VISION-WAVE.md).
- `nokia9300-inner.sh` is PID 2: Xvfb, then EKA2L1 in a supervised loop — a
  fresh golden copy per launch, relaunch whenever it exits (with
  `--kiosk-home` EKA2L1 itself restarts Desk when the last app exits, so this
  catches crashes), three exits inside 20 s back off 60 s. The launcher keeps
  `mame.pid` on the current emulator for the daemon's idle freezer.
- Control socket: `ekactl/1` at `$BASE/work/run/ekactl.sock` on the host.

## Geometry

- With B2's kiosk frontend the window IS the 1280x400 root (`--kiosk-scale 2`,
  nearest filtering): the guest's 640x200 at exactly 2x, 0 of 128 000 2x2
  blocks non-uniform in a captured Desk frame. The inner script only waits for
  the window at `0 0 1280 400` and pins X focus to it.
- Without `--kiosk` (a plain `eka2l1_qt`), the inner script falls back to
  placing the Qt window itself: it finds the display widget (the parent of the
  unnamed GL child), resizes the top-level by the difference and moves it so
  the widget sits at (0,0) — offsets measured, never assumed (menubar 22 px on
  CT950, 19 px in the trixie root) — and a keeper re-places it after EKA2L1's
  own Ctrl+F fullscreen toggle. The GL surface resizes lazily, so placement
  must happen before the first guest frame.

## Input — keys only, over XTEST (keymap contract v3, agent K1)

Keys reach the ROM window server through ROM raw input (Z4 B) and the ROM's own
`EKDATA.DLL` tables, so Shift, Ctrl, Chr and Caps behave as on the device
(layout 6, Nordic); printable characters are injected as their own keysyms and
the fork types the 9300 key that produces them.

| Key | Keysym | Key | Keysym |
|---|---|---|---|
| command buttons 1–4 (top to bottom) | `F1`–`F4` | Menu | `Menu` |
| Desk, Telephone, Messaging, Web | `F5`–`F8` | Chr | `ISO_Level3_Shift` (Alt_L/Alt_R aliases) |
| Contacts, Documents, Calendar, My own | `F9`–`F12` | joystick centre/up/down/left/right | `F13`–`F17` |

- SPA: family `nokia9300` (`spa/src/ui/keyboard/keyboardProfiles.data.handheld.ts`)
  — base rows = the eight application buttons, then the four command buttons,
  Menu, Esc, Enter, Backspace, the Chr (sends `Alt_R`), Ctrl and Shift latches
  and the arrows (agent D3's QA: landscape hides `moreRows`); more rows = Tab,
  Space and the joystick. `KEYSYM_TO_SCANCODE` gained F13–F17 = set1
  `0x64`–`0x68`.
- Daemon: `SH_X11TEST_KEYMAP=x11test.keysyms` — the fleet's US table plus
  F13–F17 and `0xe038` → `ISO_Level3_Shift`; all 108 scancodes resolve.
- Xvfb: a runtime remap does NOT stick on Xvfb 21.1 (measured on trixie 21.1.16
  and Ubuntu 21.1.12: `xmodmap` and an `xkbcomp` upload exit 0 and change
  nothing, even for a plain letter), so K1's `station-xmodmap.txt` is realised
  at server start instead: Xvfb runs `-xkbdir` on a copy of the XKB data whose
  `symbols/inet` binds F13–F17 and the contract's `EuroSign`, `sterling`,
  `adiaeresis`, `odiaeresis`, `aring`, `ae`, `oslash` (only the keysyms matter;
  the daemon and xdotool resolve keycodes from the live map). `-ardelay 65000`
  is the `xset r off` (no xset in the root); EKA2L1 makes the Series 80 repeats
  itself.
- Pacing 0/0 (agent K3): the daemon's x11test pacer then ordered edges per
  keycode only, so any nonzero hold/gap reordered Shift edges and garbled text
  ("HElol WOrld", "=A1+a2" at 40/40 and 150/150). All keys are now one FIFO
  (`x11_keys.rs`, 2026-10-04), so nonzero pacing keeps order, but this station
  keeps 0/0: edges go out in arrival order and the fork's fixed event FIFO
  takes 30 ms/key exactly.
- PROVEN through the real SPA (Chrome on the shared desktop → `/os/nokia9300` →
  streamhost x11test → XTEST), frames read out of the SPA's own `<video>`: F7
  opened Messaging (Inbox/Outbox/Drafts/Sent; a one-time "Cannot find message
  storage" note closes with Enter), F6 the Telephone directory, F10 Documents
  with `Nokia 9300 test 123` typed in correct case, F8 Web on the Nokia home
  page ("Complete"), F5 Desk — five apps alive at once.

## Boot and reset

`resetMode: relaunch`, **in-process**. The gallery's Restore button
(`POST /restore/nokia9300` → `reset-tile.sh`) sends `quit` on EKA2L1's ekactl/1
socket (`SH_RESET_CTL_SOCK=work/run/ekactl.sock`, `SH_RESET_CTL_VERB=quit`).
EKA2L1 exits 0 and the container's inner loop copies the golden data dir fresh
and cold-starts Desk: ~2 s to the relaunched socket, Desk painted a second or two
later. The daemon and the X display never stop, so the visitor's stream does not
reconnect. An exit with rc 0 is never counted toward the inner loop's crash
back-off. A restart of `streamhost@nokia9300` (kill the container, 6 s
launcher-to-Desk) is only the fallback when the socket does not answer.

Right after a relaunch the live C: equals the golden except what the ROM writes
in its first second (ECom plugin cache, `sms_settings.dat`). B2's in-process
`reset` verb does not restore C:, so the station never uses it. EKA2L1 has no
save state on this path, and the sandbox's seccomp filter blocks the nspawn CRIU
route. `bootrec-tiles.conf` is not armed.

**Auto-reset** (streamhost `auto_reset.rs`). The daemon runs the same
`reset-tile.sh` 30 s after the last visitor leaves, or after 10 min with no
input (`SH_AUTO_RESET_*`), but only if the guest saw input since the last reset.
State rots quickly otherwise. Agent U1 measured one 23-minute session:

- twelve apps piled up;
- RSS grew from 309 to 565 MB;
- focus drifted away from the painted screen;
- a dozen app switches later, EKA2L1 segfaulted.

A dark-launched rig reaches the same path through
`darklaunch-station.py publish nokia9300 --rig DIR --entry FILE --reset`, which
overlays a golden-manifest row pointing `reset-tile.sh` at the rig.

## Period software

- Web = **Opera 6.0 for Symbian OS, build 543**: the about page inside
  `Z:\System\Libs\oprmodel.dll` (2 170 140 B, sha256
  `73b75dacc41b8ccb6290f4aa60dc35609aa359e23cb4af5437a2e1885e16f0f7`) reads
  "Opera 6.0 for Symbian OS - Alpha (543)", © 1995-2003 Opera Software ASA.
  It opens on the ROM's own local home page (the Nokia page), so it has a first
  screen without any network.
- Apps proven on s80-integration by agent I2: Desk, Documents, Web, File
  manager, Contacts, Clock (both faces), Sync, Write note, three at once.
  Since 3f8b52782 Messaging shows its folders and Telephone its directory.
- Installed content (golden v4, see Golden › Content), proven on the live
  station by CB3 on 2026-09-28: RMRSol, Atomic and iSilo launched from their
  Desk icons, keys moved the card cursor / the falling piece / the manual,
  Exit returned to Desk; RMRReverse and RMRGolf open from Desk (RMRGolf through
  the real `/os/nokia9300` page); Music player plays `dungeon.mp3` and
  `furelise.mid` (silent); Images opens the Blue Marble.

### Opening documents from File manager

Proven on a rig on 2026-12-20, framebuffer only. Every type below was made in
its own app, or written into `C:\My files` for the last two, and then opened
from File manager:

| Type | Made by | Opens in |
|---|---|---|
| Native document (`Document`, UID 0x10003A64) | Documents | Documents |
| Word `.doc` | Documents › Save as › Word | Documents |
| Text `.txt` | Documents › Save as › Text | Documents |
| Native workbook | Sheet | Sheet |
| Excel `.xls` | Sheet › Save as › Microsoft Excel 2000 | Sheet |
| PowerPoint `.ppt` | Presentations (it saves only `.ppt`, to the C: root) | Presentations |
| `.jpg` | the golden's images | Images |
| `.mid` / `.mp3` | the golden's music | Music player |
| `.html` | written into My files | Web (Opera), `file://localhost/C:/My files/…` |
| vCalendar `.vcs` | written into My files | Meeting request viewer |

A document saved while File manager is open appears in its list without a
restart (the "My files" folder too, the first time).

Desk notes are not files in File manager. They live in
`C:\System\Apps\NOTE\notes` and open from Desk › Note list.

## Network

**Retronet web plane, LIVE 2026-09-25.** Opera browses the archived 1998 web:
Web → Open Web address → `www.altavista.com` → Go to. EKA2L1's HLE ESock uses
host sockets and `getaddrinfo()`, so the launcher (`NOKIA_NET=retronet`) runs
the whole container inside netns `rn-nokia9300` — one veth on `vmbr-rn`,
static `10.99.0.43`, no default route, the gateway's wildcard DNS bound over
`/etc/resolv.conf`, guard `NOKIA9300RN-IN`. No proxy, no CommDB entry and no
golden change. nspawn is started under `nsenter --net`, because its own
`--network-namespace-path` is refused under `--private-users`. The full
design, containment proof and frames are in
[`WEB-STATION-nokia9300.md`](../lab/retronet/WEB-STATION-nokia9300.md).
`NOKIA_NET=off` is the rollback.

## Printing to hpm477

**LIVE 2026-12-20.** The 9300 prints to the lab's emulated HP LaserJet Pro
M477 (station `hpm477`, `10.99.0.50`) through the ROM's own **Network (Raw)**
port, TCP 9100 over the retronet cage. Nothing is emulated beyond the HLE
ESock: no IrDA, no Bluetooth and no bridge.

- The visitor does Ctrl+P (or Menu › File › Printing › Print…) › Print, then
  Done on "Print via network (Raw)" (`10.99.0.50`, `9100`, from golden v5).
- The driver is **HP Mobile Printing** (HP APDK 3.0.7) with **Monochrome
  LaserJet Printers**. It sends PJL, then **PCL 5 raster at 600 dpi**, a
  WYSIWYG page in the app's own fonts. A one-line page is about 6.8–7.7 KB. The
  job ends with the UEL and an orderly FIN.
  - Never use Colour LaserJet or the DeskJet models: they emit PCL3GUI, which
    the M477 does not speak.
  - **General** (the plain-text driver) also works over Raw, and stays in the
    Printer list.
- Print is offered by Documents, Sheet, Presentations, Calendar, Calculator,
  Images, Web (Opera), Help and Messaging. They share one print setup
  (`System.ini`, golden v5).
- The other connection types:
  - **Infrared**, the factory default, has no port to open. It ends in
    "Problem detected, printing discontinued"; it used to swallow the job
    silently.
  - **Network (LPR)** binds source port 721, which the live netns (owned by the
    init userns) refuses, so it is not set up.
  - **File** writes the driver's output under My files.
  - Bluetooth finds no printer.
- Proven on the live station on 2026-12-20, each page image looked at.
  hpm477's `/api/jobs` showed sender `10.99.0.43`, proto raw, end `closed`:
  - Documents, one line: 5 498 B, one page reading "Dog says hello".
  - Documents, two pages: 13 283 B, both pages. The second page carries the
    last line, so the tail is not lost.
  - Sheet: 6 688 B. The page shows `42` (`=6*7`) and the text of the cell
    below it.
  - Opera, its home page: 13 690 B. The page shows the Nokia logo and
    "Connecting People". The page's photograph is not printed.
- Registry: `retronet.planes` carries `print`, so the gallery shows the
  station as a client of the M477 and `print_senders.py` maps `10.99.0.43` to
  it.
- Research: the 2026-12-20 findings (user guide pages, the ROM's print stack,
  the measured jobs) are folded into this section.

## Fax

The phone faxes with its own programs, and the pages go out through the museum's
exchange ([MUSEUM-PHONE.md](../lab/MUSEUM-PHONE.md), "A line of whole pages").
Nobody can call it. Proven in a clone on 2026-12-29 from the frames and from the
decoded pages:

- Documents › File › Send › Via fax: the editor opens with a cover sheet;
  Recipient takes the number from Contacts, or one is typed; Send dials. Two
  pages arrive, the cover sheet and the document, and the message is in Sent.
- Messaging › Write message › Fax: the same, with a letter typed under the
  cover fields. This is the way the paper guide in the hall shows.
- The path: `msgfaxeditor.app` → Outbox → the ROM's `MsvServer` (`faxs.dll`,
  pages rendered by `FAXPRNT2.PDL`) → `faxcli.dll` → the ETel line "Fax"
  (`services/etel/fax.cpp` in the fork) → `/work/run/fax.sock` → `kh-phone`.
- The message server sends only when the system agent says there is a network.
  The emulator says so while `EKA2L1_FAX_SOCKET` is set; the status pane still
  draws its no-network picture.
- Messaging needs about ten seconds on its first opening; keys typed before
  that are lost.

## Dark launch (before the branch lands)

`/os/nokia9300` is a sandbox rig published with
`scripts/dev/darklaunch-station.py publish nokia9300 --rig
/data/vms/sandbox/nokia9300/smoke --entry <entry.json>` (the entry rendered
from this registry row by `emit_gallery_manifest`, order 900, `listed: false`).
Not `smoke-rig.sh --like`: its stream.env step starts a daemon on the sibling's
LIVE display before it can be patched for an x11 rig.

- Launcher: this branch's `x11-runtime.sh`, unmodified, in a transient
  `kh-nokia9300-rig*.scope` with `NOKIA_BASE=/data/vms/sandbox/nokia9300/smoke`,
  the emulator and runtime root from `/data/vms/sandbox/s80-eka2l1/`
  (`out/eka2l1` = the s80-integration build, `out/eka2l1.prev` the previous),
  `NOKIA_MACHINE=kh-nokia9300-rig`, `NOKIA_X11_SOCKDIR=/run/streamhost/x11/nokia9300-rig`.
- Daemon: lisa's released binary, `<rig>/run-daemon.sh` + `<rig>/stream.env`
  (x11 capture of `:119`, x11test keys with the station keymap, 0/0 pacing,
  `SH_IDLE_PAUSE_SECS=0`). Restart it after every relaunch.
- Withdraw: `darklaunch-station.py withdraw nokia9300`, `systemctl stop` the
  rig scope, kill `<rig>/daemon.pid`.
- A host reboot takes the rig down and wipes `/run/kh-claims` (tmpfs): re-take
  the claims, relaunch, restart the daemon. The `darklaunch.d` declaration
  survives on `/data`.

## Rollback

The previous combination, `s80-integration` @ `cad16c8cb` (sha256
`f17234f8…02d5`) with golden v5, was deleted on 2026-12-29 after a real fax had
gone from the station to paper. To make it again:

1. Re-pin `tiles/nokia9300.sh` to `cad16c8cb` with the v5 ledger (3430 files,
   89 950 096 B, tree `26332955…7d06`).
2. In a copy of the staged `xdg`, delete the two files of
   `nokia9300-content-v6` that v5 does not have (`Contacts.cdb`,
   `languages.txt`) and set `language: 1` in `config.yml`. The ledger tells
   whether the result is v5. Stage it as `xdg`.
3. Run `tiles/nokia9300.sh --build --golden` and restart the station. The old
   build ignores the two new words in `NOKIA_EMU_ENV`, so the fixture can stay.

The builds `d9bd13ac9` and `0c22e86bb`, which ran on golden v5, are kept as
`eka2l1.d9bd13ac9` and `eka2l1.0c22e86bb`; neither has been tried on golden v6.
Older combinations stay on the box: the HLE-only
build `e7198fd8c` as `assets/nokia9300/eka2l1.hle-e7198fd8c` with
`stations/nokia9300/golden.hle-v3.1` (the golden without the SysState
overlay) and an empty `NOKIA_EMU_ENV`.

## Re-pin

Set `EKA2L1_FORK_PIN` in `scripts/build-guests/tiles/nokia9300.sh` (and the
builder default in `emulators/build-eka2l1.sh`) and `emulator.source` in the
registry row; land; `box-deploy --apply`; then build into the assets (the
previous tree becomes `eka2l1.prev`) and restart:

```bash
scripts/dev/labrun -c 'WORK=/data/vms/sandbox/s80-eka2l1/work BUILDROOT=/data/vms/sandbox/s80-eka2l1/buildroot bash /data/kernel-hive/scripts/build-guests/tiles/nokia9300.sh --build'
ssh lab 'systemctl restart streamhost@nokia9300'
```

`/data/vms/sandbox/s80-eka2l1/{work,buildroot}` is the warm build tree (the
fork clone, the ninja tree, the trixie build root). Without it, the builder
clones and debootstraps from scratch. Prove a new pin on a rig first: copy
the station's `x11-runtime.sh`, `nokia9300-inner.sh` and `x11test.keysyms`
into a sandbox, set `NOKIA_BASE`, `SH_X11_DISPLAY`, `NOKIA_MACHINE`,
`NOKIA_X11_SOCKDIR` and `NOKIA_EMU_DIR` to the sandbox's own values, keep
`NOKIA_NET=off`, and start it with `systemd-run`. For a print sink, run a TCP
listener in the container's netns (`nsenter -t <container init> -n`, never the
nspawn pid: that is the host's netns) and type `127.0.0.1` in the print
dialog.

A new helper: rebuild `tools/s80-sysstate` from the new pin, replace the file in
the overlay dir, regenerate its `MANIFEST.sha256`, run `tiles/nokia9300.sh --golden`.

## Known gaps / OPEN

- **Desk › Nokia.com ends on the museum's own 404** ("Not in the Museum's
  Internet"): `am.mobile.nokia.com` is not in the retronet corpus.
- **RConnection** `0x57`–`0x5A` (stopping and following a single
  sub-connection) are not implemented. The Connection manager's Details names no
  application, and a socket opened without an `RConnection` is not counted in
  its data.
- **Kiosk verbs.** `ekactl list`, `focus` and `switch` read the ROM window
  server through the ROM window bridge; it answers `ERR ROM window bridge not
  ready` until SysState publishes its first snapshot. `quit` does not depend on
  the bridge, so Restore and the auto-reset always work.
- Full phone-side Starter boot is not used; the controlled service set replaces it.
- Fonts are not device-identical (X2's rasteriser/metrics gap; the Sheet row
  pitch and Documents line pitch differ from the device).
- Contacts, Opera, Messaging and WorldMate stay in the background after Exit.
- **No video, no sound** (golden v4): RealPlayer plays nothing (the 9300's
  decoders run on its DSP) and the Music player is silent (no audio device).
- The content apps' own shareware reminders are part of the exhibit; Atomic's
  start-up reminder ends the first game early (a new game with Ctrl+P plays).
- An idle station is paused by the daemon (SIGSTOP on `mame.pid`): drive the
  live station under `scripts/lib/guest_wake.py`'s `WakeLease`, or keys queue
  up and frames go stale.
- File manager shows a generic icon for `.xls`, `.txt` and `.doc` files and a
  tiny one for a native workbook. Sheet's and Documents' Save as list names
  the native format "epoc/app".
- A file written into the golden or by the host does not wake File manager:
  change notification follows the guest's own file operations.
- Presentations saves only PowerPoint, to the C: root.

- The status pane (lower left) shows the skin, a minute clock and the
  no-network and battery indicators; the clock follows the guest's home city
  (Helsinki in golden v3) — see Golden › Time zone.
- Messaging opens straight to Inbox / Outbox / Drafts / Sent (the old
  "Cannot find message storage" note is gone in 17801342f, M2). Menu hold (task list): `CaptureLongKey` unhandled.
- Command-button acceptance per app (agent X1, the real platform): Desk = Open /
  Write note / Note list; Documents = Insert object / Font / Style / Exit; Web =
  Open Web address / Back / Bookmarks / Exit; Sheet = Edit / Insert function /
  Clear / Exit — I2 proved Desk F2 (Write note) and Web F1; the rest are not
  pressed on the station yet.
- `£` (Shift+3) cannot be typed from the on-screen keyboard (no sterling
  scancode on the SPA wire); `€` is Chr+4.
- Hall scene: no clamshell mesh (provisional tuple); poster prose is a
  placeholder.
