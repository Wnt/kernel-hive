# Driving a Win9x guest by name: `w9x-ui.py` and the AutoIt agent

A Win9x guest can be driven blind, with a framebuffer and a keyboard: screenshot,
guess a coordinate, click, wait, screenshot again. Every step of that costs a
round trip and an image, and a wrong guess costs both again. `scripts/dev/w9x-ui.py`
replaces it with a guest-side agent that can **name** what is on the screen
(windows, controls, menus, list items, Office command bars, desktop icons) and act
on a control by id. The win95 station carries the agent in its golden; any other
Win9x guest gets it in one command.

| piece | where |
|---|---|
| host client, QMP and agent verbs | `scripts/dev/w9x-ui.py` (`--help` lists every verb) |
| agent (TCP :7789) and its library | `streamhost/guest-agents/win9x/khui.au3`, `khlib.au3` |
| install bootstrap | `scripts/lib/w9x_install.py` |
| win95 recipes built on it | `scripts/dev/win95-kit.sh` |

The interpreter is AutoIt v3.2.12.1, the last release that runs on Win9x: one
517 KiB file (`AutoIt3A.exe`, the ANSI build) taken out of the hash-pinned
installer with `7z`. Nothing is installed in the guest beyond `C:\KHUI` (three
files) and one `HKLM\...\Run` value. The agent answers only labhost, the retronet
gateway and loopback.

## Install

```sh
scripts/dev/w9x-ui.py --rig /data/vms/sandbox/<x>/rig install     # or --station win95
```

14 s on a fresh golden clone. It builds a three-file CD, starts the agent FROM the
CD with one Start > Run line, and the agent copies itself to `C:\KHUI`, registers
for autostart and restarts from there. It needs the desktop and an empty CD drive:
no exec channel and no batch file, because under the old VBEMP display driver any
DOS box, hidden or visible, could wedge the display into stripes. A checkpoint
captured afterwards restores with the agent listening.

### A clone to work on

The station's device set, slirp in place of the retronet tap, in its own network
namespace so the agents' ports (7777, 7788, 7789 on the clone's loopback) collide
with nothing. `--rig DIR` finds the namespace through `DIR/qemu.pid`:

```sh
# DIR/launch.sh, after: cp --sparse=always <station>/win95-golden.qcow2 DIR/disk.qcow2
cd DIR && exec unshare -n bash -c "ip link set lo up; exec qemu-system-x86_64 \
  -name sandbox-win95-x -enable-kvm -m 256 -smp 1 \
  -machine pc,acpi=off,usb=off,kernel-irqchip=off,accel=kvm -cpu pentium,-apic \
  -rtc base=localtime -boot c -vga std -display none \
  -audiodev none,id=snd0 -device sb16,audiodev=snd0 \
  -drive file=disk.qcow2,format=qcow2,if=ide \
  -netdev user,id=n0,net=10.99.0.0/24,host=10.99.0.2,dhcpstart=10.99.0.13,hostfwd=tcp:127.0.0.1:7777-10.99.0.13:7777,hostfwd=tcp:127.0.0.1:7788-10.99.0.13:7788,hostfwd=tcp:127.0.0.1:7789-10.99.0.13:7789 \
  -device pcnet,netdev=n0,mac=52:54:00:52:4e:0d \
  -loadvm golden -qmp unix:qmp.sock,server=on,wait=off -pidfile qemu.pid -daemonize"
```

`clone-guard check-launcher` it before the first start and stop it with
`clone-guard kill-pidfile DIR/qemu.pid`. `hmp 'loadvm golden'` puts a clone back
in two seconds, which makes a serial test of several theories cheap. For a cold
boot (a device or driver change) drop `-loadvm` and first run
`qemu-img snapshot -a golden disk.qcow2`: the copy of a running station's disk
has an active layer the snapshot does not describe. ICQ in a clone has no
gateway; `kill ICQ.EXE` first.

## How to work with it: text first, a picture for the proof

Rule 9 stands: the framebuffer is the only proof a guest reacted. What changes
is what a picture is FOR. Finding the next button is a text question; the proof at
the end is a picture.

| question | ask |
|---|---|
| what is on the screen | `wins` (top-level windows, with class, rect, process) |
| what is in this dialog | `tree WIN` (every control: ClassNN, id, rect, text) |
| what does this list / combo hold | `items WIN CTRL` |
| what is under this point | `at X Y` |
| where is this Office toolbar button | `bars Excel`, or `eval '_BarPoint("Excel","Chart Wizard")'` |
| did the mode change | `ping` (prints `screen=WxHxBPP`), or `shot` (prints `mode=WxH`) |
| is the scene still | `win95-kit.sh still` (frames are byte-comparable) |

Then act by name: `click WIN '#1210'`, `settext WIN Edit1 'C:\VMDISP'`,
`cmd WIN ListBox1 SelectString Connections`, `send '!of'`, `menusel`.
A sequence that needs no decision between its steps belongs in ONE `script`
(a whole `.au3`, `khlib.au3` included, `Out()` returns text): one round trip.

Measured on the live win95 station, same task both ways (read ICQ 2000b's
Server tab, four levels deep in a custom-drawn UI):

| way | round trips | images read | wall time |
|---|---|---|---|
| screenshot, pick a coordinate, `mclick`, repeat | 6 | 5 | about a minute of tool calls |
| `script streamhost/guest-agents/win9x/icq-server.au3` | 1 | 0 | 1.4 s |

The display-driver swap (`win95-kit.sh`, six steps, two reboots, a five-dialog
Have Disk chain) and both Office easter eggs run with no image read at all; the
eggs report `mode=640x480` when they are up.

**When a coordinate is still right.** An owner-drawn popup menu has no item ids
the agent can read on Win95 (`MN_GETHMENU` came with Windows 2000). Open it by
its control and walk it with the keyboard (`ControlClick` then
`Send("{DOWN 3}{ENTER}")`); do not screenshot it. A hardware-level click is
`mmove X Y` + `ps2 left`, with the point computed (`_BarPoint`, a window rect
from `wins`), not read off a picture. `mclick X Y` at a hand-read coordinate is
the last resort, and a sign the step wants a `tree` first.

## Things that will mislead you

- **Ctrl+Alt+Del freezes the agent.** While Close Program is up Windows suspends
  every other process: the agent (and the `:7777` pointer agent) answer nothing
  until the dialog closes. Only QMP verbs work (`key esc`, `shot`).
- **A full-screen DirectDraw or DOS program** leaves the agent running but owns
  the screen: use `shot`, `key`, `ps2`. `ping` still reports the desktop mode from
  a DOS box, the egg's own mode from DirectDraw.
- **A station idle-pauses 60 s after its last visitor**, and a paused guest acks
  input it never sees. With `--station` every command holds the wake lease and
  proves the guest runs; `awake [SECS]` in the background covers the gaps of a
  longer sequence (`win95-kit.sh` does this for its waiting steps).
- **`WinList()` and `WinGetTitle()` can freeze the agent.** On Win9x they send
  `WM_GETTEXT` and block for as long as the target's thread does not pump messages;
  a full-screen game in its start-up loop did exactly that. The library enumerates
  with a timeout instead (`_Wins`, `_Tree`, `_W`): in a script that runs while a
  program is starting, use those, not the built-ins.
- **`eval` of an array prints one element per line.** Take a rect from `wins`
  (tab-separated) when a shell needs it on one line.
- **A PIF or a document starts with `ShellExecute`,** not `run`:
  `eval 'ShellExecute("C:\WINDOWS\Desktop\GTA.pif")'`.
- **Word 97's pinball arms only on real keystrokes** through the Font dialog. A
  document formatted through COM looks identical and does nothing.
- **A secret is never an argument.** `settext WIN CTRL @localenv:NAME` reads the
  value from the box's gitignored `registry/local.env` after the hop.
- **A program started with `Run()` inside a `script` holds the call open** until
  that program exits: it inherits the script's output handle, the same trap the
  exec agent had. Start it with the `run` verb, or with `eval 'Run("EXE", "DIR")'`
  when it needs a working directory, and keep `script` for what happens next.
- **An agent that stops answering leaves callers hanging on the box.** A guest
  wedged by a full-screen program accepts the connection and never replies; a
  caller killed here leaves its other half running on labhost, and enough of them
  use up the shared ssh connection's sessions (`Session open refused by peer`).
  Wrap a probe of a doubtful guest in `timeout`, and after a wedge stop the
  leftovers on the box by pid.
- **Do not edit a kit script while it runs.** Bash reads a script as it goes; an
  edit mid-run made a passing chain die on a syntax error it did not have.

## The exec channel next to it

`exec CMD` runs `COMMAND.COM /c` through the `:7788` agent and returns stdout.
It is the right tool for `dir`, `copy`, `type`; the UI agent is the right tool
for anything with a window. Its failure mode and fix are in
[`retronet/EXEC-CHANNEL.md`](retronet/EXEC-CHANNEL.md#a-child-that-outlives-the-call-held-the-output-file).
