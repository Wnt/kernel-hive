# Nokia 9300 shell: the ROM's own servers, application keys, the SDK emulator

> Research record of 24–25 September 2026, condensed on 30 December 2026. The station is live;
> what runs today, with its pins and its golden, is in [`docs/guests/nokia9300.md`](../../guests/nokia9300.md),
> which wins wherever the two differ. Commit ids and branch names belong to the fork
> `github.com/Wnt/EKA2L1` unless the text says otherwise. Short names such as N5 or B1 are the workers of that wave.

Overview: [`candidate-symbian-s80.md`](candidate-symbian-s80.md).

## Who owns the application buttons

Who owns the buttons on the real device: the Eikon server's UI library
`EikSrvUi.dll` ("EikAppKey" active object) captures the application buttons'
key ups and downs (`RWindowGroup::CaptureKeyUpAndDowns` is in its import
list) and launches or foregrounds the bound app; `SysAp.app` holds Desk and
"My own" the same way. EKA2L1 replaced the Eikon server
with the HLE `eikappui_server` ("EikAppUiServer"), which owned no keys, and
`SysAp` never ran under `--run` — so nobody on the emulator received the
buttons at all.

Captured keys were never delivered: `io.cpp` looked requests up by the raw event's key code, which is always 0.
A `CaptureKey` request (by translated code) now wins the key event and `CaptureKeyUpAndDowns` (by scan code)
the up and down events, highest priority first, newest on a tie.

## The ROM stack: how it now boots, draws and is controlled 

This is a different, later attempt from the B5/B7 "ROM's own Eikon server"
above: instead of running only `eiksrvs.exe` against HLE's window server,
this track runs the ROM's real `ewsrv.exe` (window server), `bitgdi.dll` /
`scdv.dll` (ARM rasterizer) and, in its final form, the ROM's real
`fbserv.exe` (font/bitmap server) — all as ARM code on EKA2L1's existing HLE
kernel, IPC and VFS. This is what the station
runs.

### Controlled startup, via the SysState helper

The real phone boots through `Starter.exe`, which chains through the ISI
modem link and a phone-side service set this project does not implement (see
"The ROM's own boot chain" above for the SpeDe `-15` / Starter `USER 83`
walls that chain hits). The ROM stack sidesteps that chain rather than
reimplementing it: the guest's `wsini.ini` `SHELL`/`SHELLCMD` entry — normally
`STARTUP`, which launches the phone Starter — is overridden at boot to launch
a small resident helper, `C:\System\Programs\SysState.exe`
(`src/tools/s80-sysstate` in the fork), instead. Editing the *extracted*
`wsini.ini` does nothing — the file is ROM-backed and the VFS serves the
original ROM bytes regardless of what sits on disk — so the override is a
runtime read-only overlay of that one config value, not a data-file edit.
`SysState` becomes the window server's owning shell process; it publishes
`SharedData` `state.val` (its liveness signal) and hosts the kiosk bridge
described below. No ROM bytes or wsini bytes are modified; nothing is baked
into the golden except the rebuilt helper binary itself.

Two executive contracts had to be implemented for real, not stubbed, to get
a stable ROM Desk under real timers: `RTimer::Lock` (status/phase/handle
semantics) and `User::FullName` (SVC `0x80005B`, UTF-16 + owner). A missing
SVC `0xC0000C` blocked `VideoDriver`'s async request completion and was
added to the 7.0s executive table. Without these, an early controlled boot
reached Desk only with the timer parked — not stable under real timers, and
a separate uninitialized-process-handle panic (`Wserv USER 83`) appeared once
`STARTUP` was omitted without properly redirecting `SHELL`.

### Raw input: a real kernel-owned event hook

The ROM's own keyboard driver opens LDD `"EKeyb"` (exact-name lookup); an
earlier factory registered `"EKeyB"` and silently failed to satisfy it
(`exec 0xA` returns `-1`, no keyboard channel ever opens). Once the factory
name matched, a kernel-level raw-event hook feeds `TRawEvent` (16 bytes:
type, ticks, an 8-byte union) into the ROM's own `RequestEvent`/`AddEvent`
executive path, gated on `EKA2L1_ROM_WSERV`, and default HLE input is
untouched. **`EKeyboardIndex` (HAL attribute 69) routes to `EKeyb` device
control opcode 2**, not opcode 6 as first guessed — opcode 2 returns the
keyboard-layout index (6, for the Nordic tables this station uses); opcode 0
is the case state and 5/6 are mouse speed/acceleration. Getting this opcode
wrong loaded the wrong `EKDATA` table variant and broke the Nordic burst
test on the first pass.

A **paced socket `type` verb** was needed alongside the existing X11 path: a
fast character burst can overflow the ROM wserv's own client event queue,
so the socket control now injects one synthetic character edge per 30 ms,
matching the pacer the station already uses for X-path typing. **Desktop
Shift, deferred, not translated directly:** X sends a desktop Shift down/up
before an unshifted character whose *device* chord does not need Shift (the
Nordic `+` is unshifted on the physical layout); translating that bare tap
into a guest Shift down/up armed Eikon's own sticky-Shift latch and shifted
the *next* character (`+` became `?`). The fix defers a bare desktop Shift
translation until either a real character's device chord needs it, or a
non-character shortcut (e.g. `Ctrl+Shift+F`) needs the modifier — releasing a
translated character no longer restores an unrelated desktop Shift tap.

Pointer raw events do reach the ROM window server (verified with a minimal
ARM `RWindow` test client, `tools/s80-input-probe`), but Desk does not
change its selection on a delivered click — **this is not a routing defect**:
the same click is ignored by Desk under default HLE too, and the real 9300
has no touchscreen or pointing device. The station-level fix is on the SPA
side (the page does not forward clicks to this machine), not in the emulator.

### The kiosk bridge: `EKA2L1RomWindowBridge`

Under HLE wserv, the kiosk's `list`/`focus`/`switch` verbs and its
app-exit → home-app detection read the HLE window-group tree directly. Under
ROM wserv that tree is empty — the ARM window server owns its own windows,
invisible to host code. A private, ROM-only endpoint,
`EKA2L1RomWindowBridge`, is fed by validated snapshots from the resident
SysState helper, which queries the real `RWsSession::WindowGroupList` and
per-group name/thread/focus state and issues queued switches through
`SetWindowGroupOrdinalPosition` inside the guest. App IDs are read from
`apparc` window-group names (not substituted executable UIDs, preserving an
earlier rule about app identity). Queued switches report `OK queued`
immediately; the *next* bridge snapshot confirms the resulting focus — a
caller must poll, not assume synchronous completion. The endpoint validates
the accepted SysState UID and session, and snapshot size/version/count,
duplicate/invalid group IDs and name bounds, before replacing the previous
snapshot; an old (pre-bridge) helper produces an explicit "bridge not ready"
error rather than inventing window state; session teardown clears snapshots
before bridge storage is destroyed.

### Extension-ROM asset mapping (full ROM FBS)

Some of the golden's assets — Desk's own icon AIF among them — are
**extracted** files: they hold validated native ROM-format bitmap store
objects (UID `0x10000041` at a fixed header offset, followed by
`0x10000040` bitmap objects) but physically live on the guest's ordinary
filesystem, not inside the core ROM image. The ROM's own FBS loader
(FBSCLI ordinal 65, `InternalizeHeaderL`) treats any file it opens through
the *disk* path as a foreign-format store and demands a fixed disk header
length; fed a native ROM-format object instead, it reads the wrong fields
and fails `-20`. The real device never hits this path because the same
bytes are addressable ROM. The fix maps validated extracted stores as
globally addressable, guest-read-only backing and presents that mapping to
the guest as a genuine **extension ROM** — the same mechanism a real device
uses for a second ROM region beyond its core image. `User::IsRomAddress`
(the ARM check every `RFile::ESeekAddress`/`IsFileInRom` caller ultimately
depends on) walks the core ROM's address range and then, via the
`RomRootDirectory` executive call (SVC `0xB8`), an extension ROM's own
header (base at file offset `+0x0c`, size at `+0x10`) and its copied root
directory list — a plain read-only memory mapping without that header and
root-list contract is invisible to `IsRomAddress` and gets rejected the same
way. This same commit also stops APPARC's blanket rejection of ROM AIF v2
icon handles: it now returns native mapped bitmap addresses from the
extracted store's own embedded offset table (restoring Desk's title, Clock
and Nokia.com icons), while non-ROM disk-AIF icon handles still return
`KErrNotFound` — there is still no bridge for those.

### Host FBS private names and rendezvous ordering

Running a real ARM `fbserv.exe` alongside the host's own HLE FBS
implementation needs both to coexist without colliding on the public
`"Fontbitmapserver"` name the guest looks up, and without racing each other
at startup. The host FBS is renamed internally to a private
`EKA2L1HostFbs*` chunk/mutex namespace in ROM-FBS mode, so the public
endpoint name is free for the ARM `fbserv.exe` to claim; host-side FBS
consumers (AppList, the HLE status pane, icon/skin helpers) look the host
instance up explicitly rather than through the public name. A kernel-level
rendezvous observer holds the window server's start until FBS registers
(an early cold-boot race let `EikAppUiServerThread` connect to FBS
`-1` before `fbserv.exe` had registered, which Desk's own cold-launch
sequence needs to survive); an application launched before that rendezvous
is suspended, not failed, and resumed once FBS is ready.

### Whole-panel presentation

The host's framebuffer-to-texture presentation only composites the screen
rows a framebuffer *observer* actually saw written; an all-white guest
clear that happens to match the initial buffer state never marks those rows
dirty, so they stay black in the presented texture — the root cause of
horizontal black bands under both mixed mode and full ROM FBS. Because the
ROM window server owns the *entire* panel (unlike HLE's incremental,
per-region dirty tracking), ROM mode now presents the whole panel on any
observed change, unconditionally; HLE mode's existing dirty-region
presentation is unchanged.

### Defect-class table: which HLE fixes the ROM drawing path bypasses

| HLE defect class (fixed in HLE code, see the sections above) | Under ROM wserv (+ either FBS) | Boundary |
|---|---|---|
| Draw modes / XOR (`set_draw_mode` no-op) | Bypassed — ARM `bitgdi`/`scdv` implement these natively | Bounded test cases, not an exhaustive raster-op sweep |
| Masked blits / brush handling (black fields, black scroll bars) | Bypassed — ARM `BitBltMasked` honours the mask and brush | HLE's own EGray4 mask-conversion bug never existed on this path; bitmap *data* still comes from whichever FBS is active |
| Deferred texture uploads (scroll bars painting solid black) | Bypassed — the per-window HLE texture cache is not in this path | Final panel presentation is still a host responsibility (see whole-panel presentation, above) |
| Stored repaint remnants / segment aging | Bypassed — the HLE redraw-segment store is not consulted | No exhaustive segment-aging stress test |
| TrueType caret / atlas metrics | Bypassed under full ROM FBS (ROM's own glyph rasterizer); still HLE under mixed mode | Under full ROM FBS, ROM/device metric fidelity is the *remaining* open question (see fonts, in the main doc), not an atlas bug |
| DrawRect cursor edges | Bypassed — ARM rasterizer supplies rectangle-edge semantics directly | No exhaustive geometry/edge sweep |
| Formula bar sizing/selection | Window drawing is ROM; under mixed mode, font selection/metrics still depend on HLE FBS | Under full ROM FBS this class is fully bypassed |
| Font-object leak / cell font varying between runs | Not applicable under full ROM FBS (ROM's own FBS owns font-object lifetime) | Still an HLE-FBS-only concern under mixed mode or the fallback build |
| Black bars / borders under a window with no background | Bypassed in the tested app matrix (Contacts, Telephone, list controls) | Not a proof that every direct-screen presentation case is covered |

The Control panel wrench-icon failure was a **separate** bug even once ROM
wserv was selected: its AIF icon is byte-RLE `EColor256`, and the HLE-era
FBS bitmap loader was publishing compression enum `51` for it (an old `+50`
convention that belongs only to the pre-7.0s ABI) where the 7.0s ROM's own
FBSCLI scanline dispatcher accepts only `1`–`4` and rejects anything else
with `-5`. The version boundary now keeps the ordinary file-format enum for
Symbian 7.0s and reserves `+50` for the older ABI; this bug existed
independent of which window server was selected — it depended on which FBS
attached the golden's Control panel bitmap.

## Walls on the way to the ROM's Eikon server

`EKA2L1_ROM_EIKSRV=1` starts `eiksrvs.exe` from the ROM. In the order they fell:

1. Nobody starts SecurityServer (Starter does it on the device); EikSrvUi's
   connect got KErrNotFound, its error path double-freed (`USER 44`), and
   Desk's re-summoned `eiksrvs` died the same way. Fixed by a **pre-start
   mechanism for ROM executables at boot** (`EKA2L1_PRESTART`, defaulting
   to SecurityServer).
2. ETel CUSTOMAPI / op 14 — B5's fix (merged).
3. EikSrvUi summons `PhoneServer.exe`; it needed exec 0x8000E5 (B5's fix),
   and the ROM's own server then exits −5 (B5's open wall below), panicking
   EikSrv with "PhoneServer start 1". Stood in for meanwhile:
   `EKA2L1_STUB_SERVERS="Phone Server"` — EikSrvUi only sends it ops 0 and
   300.
4. AppList op 7 (StartApp) was unimplemented, so a button press parked
   EikSrv — B6's `s80-desk-content` table, merged.
5. The upper half of the app strip stayed black: a window-tree dump showed
   an app's collapsed left skin panel — a shaped window, now 32×0 — still
   claiming its old 32×100 shape over the status pane window. Fixed: a
   shaped window's visible region is now clipped to the window's own
   extent, not the shape alone — this also paints the narrow status strip
   inside application views.
6. "state.val" (SharedData temp category 0x10005943, set by Starter to 201
   then 203 on the device) was missing; the alarm alert server kept
   refusing AlarmServer with KErrNotFound, restarting it about twice a
   second. Fixed with `tools/s80-sysstate` (a small stand-in `SysState.exe`,
   prestarted by default): the restart rate drops to **zero**.
7. **The actual host SIGSEGV**, found under gdb after 255 spawned
   processes: the multiple memory model never freed a dead process's
   address space, so process 256 got ASID −1 and a null count pointer.
   Fixed: address spaces are released when a process dies — a general fix
   for any long session that starts many processes, not specific to this
   path. **Proven: 2,677 spawns without a crash** (the worst-case run was
   stopped only by a host reboot, not by a fault).

## The ROM's own boot chain, not used

**The DOS server's client contract is public.** Nokia released the server
under the EPL with Symbian^3 (`SymbianSource/oss.FCL.sf.os.devicesrv`):
the server and client sources, the plug-in interface headers, and the
phone-less `ExampleDSY` stub the S80 SDK itself ships. B5 verified the
2002-era opcode numbering (the 9300's DosServer.exe predates Symbian^3's
renumbering) against a live IPC trace of the SDK emulator's own cold boot. B5's **HLE DosServer** answers exactly that sequence — create
a Helper subsession, `GetStartupReason` → ENormal, `GetSWStartupReason` →
100 (Normal), close — the same three-call exchange the SDK emulator's own
successful phone-less boot makes, and nothing else touches the DOS server
before EikSrv is up, matching the SDK trace. (A second form — running the
ROM's own `DosServer.exe` against a real plug-in — was scoped but not
pursued: the ROM's `Nokia.dsy` immediately opens the unmodelled
`ISA_IF_DRIVER` logical channel and the process dies; the HLE server makes
this unnecessary.)

With the HLE DosServer in place, the chain now runs:

**Starter → SharedData → the HLE DOS server → splash → SecurityServer
(unblocked once ETel ops 11/14 are answered) → the Eikon server (unblocked
by completing the BAFL backup-server protocol, W2's fix, and a stub ETel
CUSTOMAPI subsession) → the phone server (unblocked by registering EKA1
executive 0x8000E5, `MessageGetDesMaxLength`, which PhoneServer.exe calls
and 7.0s's table never had) → …**

— materially further than either mechanism i on its own or mechanism i' as
it stood before this branch (dropped for lack of a DOS server). **The
phone server's own wall is now named and located, not fixed.**
`PhoneServer.exe` always exits with code **−5**, decided inside the ROM's
own 7.0s `customapi.dll`/PhoneServer, right after a successful `CUSTOMAPI`
extension open, from state the emulator does not see. This is not an HLE
refusal: an A/B that instead refuses the `GetPhoneInfo` call to
PhoneServer alone makes it exit **−1** right after that call, proving it
honours the emulator's ETel answers up to that point and decides −5 only
after the extension open succeeds. Fixing `TPhoneInfo::iExtensions` from 0
to the correct `KETelExtMultimodeV1` (3000) and giving the stub TSY four
phone lines (matching Nokia's own PhoneTsy, not one uninitialised line)
did not change the outcome — still −5. Candidates left, in order: a
version/extension check in the 7.0s custom-API client the public
S60-3.x `RMmCustomAPI::Open` no longer has; a `TPhoneInfo` field compared
for equality; FeatureManager. The station answers
for the phone server with a stand-in, `EKA2L1_STUB_SERVERS="Phone Server"`.

## The SDK emulator as a dynamic oracle

Nokia's own Series 80 DP2.0 SDK emulator (`epoc.exe` udeb, Symbian OS 7.0s
build 04423365) runs unmodified on Windows 11 in a `win11` rig clone, boots
the real Series 80 shell to Desk, and runs Documents and Opera. Under
x32dbg, every `RSessionBase::DoSendReceive` and `CreateSession` call is
logged with server name, opcode, the four IPC arguments and the calling DLL
— a dynamic oracle for exactly the facts static disassembly would otherwise
have to supply. Traces are saved as `a-boot.txt` (boot to Desk) and
`b-appkeys.txt` (the application-key press) ; they are IPC call logs, not disassembly.

**Rig.** A clone of the live `win11` station (`rig-clone.sh`), qemu-guest-agent
as the driver (a scheduled task with a `BUILTIN\Users` group principal runs
GUI programs in the interactive console session with no keyboard typing of
Win+R needed), the unshield-extracted SDK `Epoc32/` tree copied in as a zip
and untarred to the SDK's documented path (no installer run: `EUSER.DLL`
derives its root from its own path). `epoc.ini` carries the fascia geometry
(640×200 screen, `VirtualKey EstdKeyApplication0-7`/`EstdKeyDevice0-3` click
rects) — the same reference the team's key model already used. `x32dbg`'s
own quirks (a first-run dialog, `SetBreakpointFastResume` resuming before a
log line is written, a locked trace-log file) were worked around with a
pushed-in `.ini`, `guiupdatedisable`, and periodic VSS snapshots of the log
file (`esentutl /y … /vss`) since QGA holds the log open exclusively.

**Real boot creates roughly three dozen servers (X1 counted 36) in this
order:** FileServer, Loader, Fontbitmapserver, Windowserver,
SharedDataServer, DosServer, FLogger, EikAppUiServer, SkinServer,
EtelServer, Comsdbg, RootServer, SimuServer/SimuData, ViewServer,
BackupServer, AlarmAlertServer, ecomserver, `!Notifier`, SystemAgent,
ShutdownServer, LogServ, AppListServer 5.1.117, MsvServer, AlarmServer,
SocketServer, DBMS, DatabaseLockServer, WAPServer, ClkNitzMdlServer,
CommServer, BTManServer, Sdp. Starter's own start-list resource
(`STARTER.RSC`/`STARTER_SHELL.RSC`) gives the item *type* codes: 5 = splash,
1 = exe, 22 = Eikon server (`HandleStartEikon`), 7 = app. The startup
reason for a normal boot is `100`, with `SysState` `201`
(`ESWStateInitialising`) .

**How an application key is actually handled** (seen live): the Eikon server's own
thread calls the AppList server's op 5 with the pressed app's UID, then op 7;
the new app's thread then opens its own `EikAppUiServer` session. Frame
evidence: the Documents button paints Documents' editor in the SDK emulator
(CBA "Insert object / Font / Style / Exit"); the Desk button from inside
Documents returns to Desk in about a second (a "back-stepping chain reset");
holding a CBA key 1.5 s opens the task list ("Document / MessageRelayApp
application / PegAgent") — the long-press-Menu behaviour EKA2L1 still has to
implement (`CaptureLongKey`, above); Left Alt is the device's Chr key
(Alt+a/e/o/u → accented letters), and holding Chr alone for 1.5 s opens an
"Insert character" table.

**Why X1 could not get a post-`Start` Opera network trace.** The SDK
emulator's Ethernet needs Nokia's own 2004-era unsigned 32-bit NDIS driver
chain (not WinPcap), which cannot load on a Windows 11 x64 guest; Windows
Firewall prompts once for the emulator's own listening socket
(Starter/PegAgent or the WINS Ethernet ESock layer) and dismissing it changes
nothing. Opera's own connection attempt in the SDK emulator shows the real
device's dialog EKA2L1 never draws: "Network connection — Select an access
point" (Network / GSM Data / Easy WLAN), "Connecting…" for about 19 s, then a
silent failure and a re-prompt, with no error dialog — because the emulator
VM has no packet driver. A Windows XP rig, which can still load the old NDIS
chain, would be needed to get a real post-`Start` Opera trace from this
oracle. (This is the same "Connecting… → silent fail → re-prompt" cycle the
main document's network detail records as still untested on EKA2L1 itself.)
