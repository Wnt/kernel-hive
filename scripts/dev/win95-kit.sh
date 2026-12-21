#!/usr/bin/env bash
# win95-kit.sh — the win95 station's scripted recipes, on top of scripts/dev/w9x-ui.py.
#
#   win95-kit.sh STEP [ARG] TARGET...      TARGET is w9x-ui.py's: --station win95 | --rig DIR
#
# Every step drives the guest by control id, menu key or agent script and prints TEXT
# (a mode, a field value, a window list). A screenshot is for the proof at the end
# (rule 9), not for finding the next button. docs/guests/win9x.md has the why of each.
#
# Display driver, VBEMP -> vmdisp9x on the unchanged -vga std device. In this order:
#   vmdisp-files   driver files to C:\VMDISP, the fixed exec agent, AutoScan=0
#   vmdisp-driver  Display Properties > Change > Have Disk, then a graceful Windows shutdown
#   boot1          reset; first boot is 640x480 16 colours and stops at two pre-shell dialogs
#   mode           1280x1024 High Color in the registry, graceful shutdown
#   boot2          reset; desktop in the final mode
#   icons          desktop icons back to streamhost/guest-agents/win9x/win95-desktop-icons.txt
#
# Scene, before `checkpoint-guard recapture win95`:
#   icq-pass       answer ICQ 2000b's password re-prompt (every cold start of ICQ asks once)
#   icq-server [set]   print the Server tab; `set` writes 10.99.0.2 + keep-alive and applies.
#                  The keep-alive timer arms on the NEXT sign-on: follow with icq-reconnect.
#   icq-reconnect  Offline/Disconnect, Available/Connect, in the running client
#   still [N]      N frames 3 s apart (default 4) must be identical: the guard's first question
#
# Easter eggs (each leaves the egg running; `mode=640x480` in the output means it is up):
#   egg-excel [OUT.png]    Excel 97 flight simulator   (OUT.png is written on labhost;
#   egg-word [OUT.png]     Word 97 pinball                under /data it is readable here too)
#
# Run it from a checkout under /data (a sandbox worktree or the box checkout): the tool
# hops to labhost by itself and reads these files there.
set -euo pipefail

REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
case "$REPO" in /data/*) ;; *)
  echo "win95-kit: run from a checkout under /data (this one is $REPO)" >&2
  exit 2
  ;;
esac
AG="$REPO/streamhost/guest-agents/win9x"
VMDISP_URL="https://github.com/JHRobotics/vmdisp9x/releases/download/v1.2025.0.119/vmdisp9x-1.2025.0.119b-driver-2d.zip"
VMDISP_SHA256="e0d698a6089347a6a619ed439c092f247392fbafac6b342f4651c1380911fb23"
VMDISP_CACHE="/var/cache/w9x-ui/vmdisp9x-1.2025.0.119b"
VMDISP_FILES="qemumini.drv qemumini.vxd vmhal9x.dll vmhal486.dll vmdisp9x.dll vmdisp9x.inf"
OFFICE='C:\PROGRA~1\MICROS~1\OFFICE'

[[ $# -ge 3 ]] || {
  sed -n '2,31p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'
  exit 2
}
STEP=$1
shift
ARG=""
[[ $1 == --* ]] || {
  ARG=$1
  shift
}
TARGET=("$@")
case "${TARGET[0]}" in
  --station) QMPSOCK="/data/vms/streamhost/stations/${TARGET[1]}/qmp.sock" ;;
  --rig) QMPSOCK="${TARGET[1]}/qmp.sock" ;;
  *)
    echo "win95-kit: target must be --station ID or --rig DIR" >&2
    exit 2
    ;;
esac

W() { "$REPO/scripts/dev/w9x-ui.py" "${TARGET[@]}" "$@"; }
box() { if [[ -x /usr/sbin/qm ]]; then bash -c "$1"; else ssh -n lab "$1"; fi; }
quiet() { W "$@" >/dev/null; }

# fb-wait holds no wake lease, and a station idle-pauses 60 s after its last visitor: hold
# one for the length of this step.
AWAKE_PID=""
keep_awake() {
  [[ ${TARGET[0]} == --station ]] || return 0
  W awake 1200 >/dev/null 2>&1 &
  AWAKE_PID=$!
  trap '[[ -n $AWAKE_PID ]] && kill "$AWAKE_PID" 2>/dev/null' EXIT
}
fbwait() { box "python3 $REPO/scripts/dev/fb-wait.py --qmp $QMPSOCK $*"; }
agent_wait() {
  local i
  for ((i = 1; i <= ${1:-60}; i++)); do
    if W ping >/dev/null 2>&1; then
      echo "agent up (poll $i)"
      return 0
    fi
    sleep 5
  done
  echo "win95-kit: the agent never answered; look at the framebuffer" >&2
  return 1
}
# First launch of an Office program after a reset: the Assistant's balloon owns the keyboard.
office_start() { # EXE CLASS
  if W wait "[CLASS:$2]" 1 >/dev/null 2>&1; then
    quiet kill "$1"
    sleep 2
  fi
  quiet run "$OFFICE\\$1"
  quiet wait "[CLASS:$2]" 40
  sleep 3
  if W wait '[CLASS:MSOBALLOON]' 2 >/dev/null 2>&1; then
    quiet act '[CLASS:MSOBALLOON]'
    quiet send '{ESC}'
  fi
  quiet act "[CLASS:$2]"
}
# The egg's trigger is Ctrl+Shift+click with the REAL button: held qcodes + a PS/2 click.
ctrl_shift_click() { # X Y
  quiet mmove "$1" "$2"
  W hold ctrl shift
  W ps2 left
  W release shift ctrl
}
egg_shots() {
  sleep 4
  W shot "${ARG:-/tmp/win95-egg.png}" | sed 's/.*mode=/mode=/'
}

case "$STEP" in
  vmdisp-files)
    W ping
    box "set -e; d=$VMDISP_CACHE; mkdir -p \$d; z=\$d/driver-2d.zip
    [ -s \$z ] || curl -fsSL -m 300 -o \$z '$VMDISP_URL'
    echo '$VMDISP_SHA256  '\$z | sha256sum -c --quiet -
    cd \$d && 7z e -y -bso0 \$z $VMDISP_FILES
    [ -s $AG/warpnet7788.exe ] || make -C $REPO/streamhost/guest-agents win9x-exec >/dev/null"
    for f in $VMDISP_FILES; do quiet put "$VMDISP_CACHE/$f" "C:\\VMDISP\\$f"; done
    # The exec agent with per-call output slots (docs/lab/retronet/EXEC-CHANNEL.md).
    W kill WARPX.EXE >/dev/null || true
    sleep 1
    quiet put "$AG/warpnet7788.exe" 'C:\WARPX.EXE'
    quiet run 'C:\WARPX.EXE'
    W script - <<'AU3'
; a cold boot after a reset must not stop in ScanDisk
FileSetAttrib("C:\MSDOS.SYS", "-RSH")
Local $t = FileRead("C:\MSDOS.SYS")
If Not StringInStr($t, "AutoScan") Then
	$t = StringReplace($t, "[Options]", "[Options]" & @CRLF & "AutoScan=0")
	Local $f = FileOpen("C:\MSDOS.SYS", 2)
	FileWrite($f, $t)
	FileClose($f)
EndIf
FileSetAttrib("C:\MSDOS.SYS", "+RSH")
Out("AutoScan=0 at " & StringInStr(FileRead("C:\MSDOS.SYS"), "AutoScan=0") & "; qemumini.drv " & FileGetSize("C:\VMDISP\qemumini.drv") & "; WARPX " & ProcessExists("WARPX.EXE"))
AU3
    ;;
  vmdisp-driver)
    keep_awake
    quiet run 'rundll32.exe shell32.dll,Control_RunDLL desk.cpl,,3'
    quiet wait 'Display Properties' 15
    sleep 1
    quiet click 'Display Properties' '#1210' # Advanced Properties
    quiet wait 'Advanced Display Properties' 10
    sleep 1
    quiet click 'Advanced Display Properties' '#1302' # Change...
    quiet wait 'Select Device' 15
    sleep 2
    quiet click 'Select Device' '#101' # Have Disk...
    quiet wait 'Install From Disk' 10
    sleep 1
    quiet settext 'Install From Disk' Edit1 'C:\VMDISP'
    quiet click 'Install From Disk' '#1'
    sleep 4
    sel=$(W focus | head -1 | cut -f2) # the second Select Device, listing the INF's models
    W items "$sel" ListBox2 | grep -q 'QEMU STD VGA PCI Adapter' || {
      echo "win95-kit: the INF did not offer 'QEMU STD VGA PCI Adapter'" >&2
      exit 1
    }
    quiet csend "$sel" ListBox2 '{HOME}'
    quiet click "$sel" '#1'
    sleep 6
    quiet click 'Advanced Display Properties' '#1'
    sleep 3
    quiet click 'Display Properties' '#1'
    quiet wait 'System Settings Change' 15
    quiet click 'System Settings Change' '#6' # Yes: Windows shuts down and ICQ exits with it
    fbwait --change --settle 25 --timeout 300
    echo "Windows has shut down (a Win95 restart always parks on a striped text screen). Next: boot1"
    ;;
  boot1)
    keep_awake
    W sysreset
    sleep 5
    fbwait --change --settle 15 --timeout 300
    # "New clock settings" (only when daylight saving changed since the last cold boot) and
    # Date/Time Properties (the hardware change) come up before the shell, on a plain teal
    # screen. Enter answers each; the agent starts with the shell, so Enter until it answers.
    for ((i = 1; i <= 30; i++)); do
      W ping >/dev/null 2>&1 && break
      W key ret
      sleep 8
    done
    W ping
    ;;
  mode)
    keep_awake
    # The driver install resets these to the INF's 640x480 fallback, so they are written
    # AFTER the first boot, never before it.
    W eval 'RegWrite("HKEY_LOCAL_MACHINE\Config\0001\Display\Settings","BitsPerPixel","REG_SZ","16") + RegWrite("HKEY_LOCAL_MACHINE\Config\0001\Display\Settings","Resolution","REG_SZ","1280,1024")'
    W eval 'Shutdown(1)' >/dev/null 2>&1 || true
    fbwait --change --settle 25 --timeout 300
    echo "Windows has shut down. Next: boot2"
    ;;
  boot2)
    keep_awake
    W sysreset
    sleep 5
    agent_wait 60
    W ping
    ;;
  icons)
    W iconset "$AG/win95-desktop-icons.txt"
    W icons | diff - "$AG/win95-desktop-icons.txt" && echo "icons match the saved layout"
    ;;
  icq-pass)
    quiet settext 'Password incorrect' Edit1 '@localenv:RETRONET_ICQ_WIN95_PASS'
    [[ $(W eval 'ControlCommand("Password incorrect","","Button1","IsChecked","")') == 1 ]] ||
      quiet click 'Password incorrect' Button1 # Save password
    quiet click 'Password incorrect' '[ID:1]'
    sleep 3
    W click 'No Email Addresses Found' '[ID:1]' >/dev/null 2>&1 || true
    for ((i = 1; i <= 10; i++)); do
      sleep 4
      if W click 'Multi Lingual Message Text Support' '[ID:1]' >/dev/null 2>&1; then
        echo "signed in: HiveBot's greeting arrived after $((i * 4)) s"
        exit 0
      fi
    done
    echo "win95-kit: no greeting notice; current windows:" >&2
    W wins | head -6
    exit 1
    ;;
  icq-server)
    if [[ $ARG == set ]]; then
      # shellcheck disable=SC2016  # AutoIt source, not a shell expansion
      { echo 'Global $SET = 1' && cat "$AG/icq-server.au3"; } | W script -
    else
      W script "$AG/icq-server.au3"
    fi
    ;;
  icq-reconnect)
    # The status button's popup is owner-drawn: opened by its control, walked by keyboard.
    W script - <<'AU3'
Local $m = WinGetHandle("[CLASS:#32770; REGEXPTITLE:^\d+$]")
WinActivate($m)
ControlClick($m, "", "[ID:1116]")
Sleep(600)
Send("{DOWN 3}{ENTER}")        ; Away, Available/Connect, Offline/Disconnect
Sleep(5000)
ControlClick($m, "", "[ID:1116]")
Sleep(600)
Send("{DOWN 2}{ENTER}")
Sleep(12000)
Out("status button: " & ControlGetText($m, "", "[ID:1116]"))
AU3
    ;;
  still)
    keep_awake
    n=${ARG:-4}
    d=/tmp/win95-still.$$ # on labhost: the tool writes its frames there
    for ((i = 1; i <= n; i++)); do
      quiet shot "$d.$i.png"
      sleep 3
    done
    box "bad=0; for i in \$(seq 2 $n); do cmp -s $d.1.png $d.\$i.png || bad=\$((bad+1)); done; rm -f $d.*.png
      echo \"\$bad of $((n - 1)) frames differ from the first\"; [ \$bad -eq 0 ]"
    ;;
  egg-excel)
    # Go To X97:L97, Tab (the selection ends on M97), Ctrl+Shift+click the Chart Wizard button.
    office_start EXCEL.EXE XLMAIN
    quiet send '{F5}'
    quiet wait 'Go To' 5
    quiet send 'X97:L97{ENTER}'
    sleep 0.5
    quiet send '{TAB}'
    read -r x y < <(W eval '_BarPoint("Excel", "Chart Wizard")' | tr ',' ' ')
    ctrl_shift_click "$x" "$y"
    egg_shots
    ;;
  egg-word)
    # Real keystrokes only: a document built through COM does not arm the egg. New document,
    # "Blue", select it, Format > Font: Bold + colour Blue, a space after it, Help > About,
    # Ctrl+Shift+click the Word icon (36,62 inside the About box).
    office_start WINWORD.EXE OpusApp
    quiet send '^n'
    sleep 1
    quiet send 'Blue'
    quiet send '+{HOME}'
    quiet send '!of'
    quiet wait 'Font' 5
    quiet send '!yBold'
    quiet send '!cbb'
    quiet send '{ENTER}'
    sleep 0.3
    quiet send '{ENTER}'
    sleep 1
    quiet send '{END} '
    quiet send '!ha'
    quiet wait 'About Microsoft Word' 5
    sleep 0.5
    read -r x y < <(W wins | awk -F'\t' '/About Microsoft Word/{split($4,r,","); print r[1]+36, r[2]+62}')
    ctrl_shift_click "$x" "$y"
    egg_shots
    ;;
  *)
    echo "win95-kit: unknown step '$STEP'" >&2
    exit 2
    ;;
esac
