#!/usr/bin/env bash
# bake.sh <step>: make the rhapsody station's start state again. Runs on labhost as root.
#
#   install      put pay/ into a copy of the clean disks in src/ and halt it; the copy becomes src/
#   boot         cold boot of src/ with the station's own launcher, and the pointer's address
#   view         the login's folder window shut, ProjectBuilder with timeline.m on the left, HiveCut on the right
#   save         golden, the walk-in seed, the printer, golden again; result in fin/ and seed/
#   try          run fin/ as a copy in try/ (stopped: `hmp try cont`), for the checks
#   swap <name>  fin/ to the station, when nobody is there; the old files keep the ending .pre-<name>
#   seed <name>  seed/ to the walk-ins, whose old seed keeps the same ending
#   hmp <clone> <command>..., sh <clone> <command>, shot <clone> <png>, kill <clone>
#
# $W/src holds the four disks after a clean halt (golden, media, projects, jaz) and $W/pay what
# goes in: hivecut-src.tar.gz, hivecut-films.tar.gz, hiveoffice-src.tar.gz, moviekeys/, ps2fix.pl, clockfix.pl,
# ../desktop/Default.WSShelf. All are optional.
# docs/guests/rhapsody.md, "A new golden", has the whole round with its checks.
set -euo pipefail
W=${W:-/data/vms/sandbox/rhapsody-golden}
S=/data/vms/streamhost/stations/rhapsody
SEEDS=/data/vms/walkin/seeds/rhapsody
HERE=$(cd "$(dirname "$0")" && pwd)
SERIAL=${SERIAL:-$HERE/../../../../scripts/labctl.d/serialsh.py}
DISKS="golden media projects jaz"
ADDR=0x81f1ac
calm() { nice -n 19 taskset -c 14,15 "$@"; }

hmp() { # hmp <clone> <command>...
  python3 - "$W/$1/qmp.sock" "${@:2}" <<'PY'
import json, socket, sys
s = socket.socket(socket.AF_UNIX)
s.connect(sys.argv[1])
f = s.makefile("rw")
f.readline()
for c in [None, *sys.argv[2:]]:
    q = {"execute": "human-monitor-command", "arguments": {"command-line": c}} if c else {"execute": "qmp_capabilities"}
    f.write(json.dumps(q) + "\n")
    f.flush()
    while True:
        r = f.readline()
        if not r or "event" not in json.loads(r):
            break
    if c and r:
        print(json.loads(r).get("return", r))
PY
}
guest() { timeout "${T:-25}" python3 "$SERIAL" --timeout $((${T:-25} - 3)) "$W/$1" "$2"; }
shot() { # shot <clone> <png>: prints the size of the picture
  hmp "$1" "screendump $W/$1/s.ppm" >/dev/null
  python3 -c "from PIL import Image; im = Image.open('$W/$1/s.ppm'); print(*im.size); im.save('$2')"
}
end() { # end <clone>: our own process only, by its pid file
  local p
  p=$(cat "$W/$1/qemu.pid" 2>/dev/null) || return 0
  grep -qsF "$W/$1/" "/proc/$p/cmdline" || return 0
  kill "$p"
  while kill -0 "$p" 2>/dev/null; do sleep .3; done
}
# The station's launcher for a clone: own directory, no tap (hubport, never user: "slirp" would
# land in the saved state), not in the station's cgroup. EXTRA is one more -device or -drive.
launch() {
  sed -e "s|^D=.*|D=$W/$1|" -e '/rn-tapnet.sh" up/d' -e 's|kh-emu-run rhapsody --|nice -n 19 taskset -c 14,15|' \
    -e 's|tap,id=n0,ifname=rhaprn0,script=no,downscript=no|hubport,id=n0,hubid=0|' \
    -e "s|-pidfile |${EXTRA:-} -pidfile |" "$S/qemu-streamhost.sh" >"$W/$1/launch.sh"
  bash "$W/$1/launch.sh"
}
desktop() { # until guest is logged in and the Jaz is mounted
  for _ in $(seq 60); do
    sleep 2
    [ "$(shot "$1" "$W/$1/s.png")" = "1600 1200" ] && T=8 guest "$1" mount 2>/dev/null | grep -q /Movies && return 0
  done
  echo "no desktop: see $W/$1/s.png" >&2
  return 1
}
still() { # until the picture has not changed for 20 s: the halt is over
  local a b="" n=0
  while [ $n -lt 10 ]; do
    sleep 2
    shot "$1" "$W/$1/halted.png" >/dev/null
    a=$(cksum <"$W/$1/s.ppm")
    if [ "$a" = "$b" ]; then n=$((n + 1)); else n=0; fi
    b=$a
  done
}
fresh() { # fresh <from> <to> <prefix of the source files>
  end "$2"
  rm -rf "${W:?}/$2"
  mkdir -m 700 "$W/$2"
  for x in $DISKS; do
    calm qemu-img convert -O qcow2 "$W/$1/$3$x.qcow2" "$W/$2/rhapsody-$x.qcow2" &
  done
  wait
}

case "${1:-}" in
  install)
    fresh src in ""
    cp "$HERE/in.sh" "$W/pay/"
    truncate -s 64M "$W/in/pay.raw"
    tar --format=ustar --owner=0 --group=0 -C "$W/pay" -cf - . | dd of="$W/in/pay.raw" conv=notrunc bs=1M status=none
    # A tar straight on a second IDE disk: the serial line would take minutes.
    EXTRA="-drive file=$W/in/pay.raw,format=raw,if=ide,index=1" launch in
    desktop in
    T=120 guest in 'rm -rf /tmp/i; mkdir /tmp/i; cd /tmp/i; dd if=/dev/rhd1a bs=64k count=1024 2>/dev/null | gnutar xf - 2>/dev/null; sh in.sh' | tee "$W/in/install.log"
    grep -q '^== all in' "$W/in/install.log"
    # Nothing of the work stays: a visitor's machine starts tidy.
    guest in 'cd /; rm -rf /private/tmp/* ~guest/.OpenStep/*.log /.sh_history ~root/.sh_history; ls -a /private/tmp; df -k | tail -4; (sleep 1; sync; /sbin/halt -y) >/dev/null 2>&1 &'
    still in
    end in
    mkdir -p "$W/src.new"
    for x in $DISKS; do mv "$W/in/rhapsody-$x.qcow2" "$W/src.new/$x.qcow2"; done
    rm -rf "$W/src.old"
    mv "$W/src" "$W/src.old"
    mv "$W/src.new" "$W/src"
    echo "src/ is new, the one before is src.old/; look at in/halted.png"
    ;;
  boot)
    fresh src fin ""
    launch fin
    desktop fin
    sleep 8
    python3 "$HERE/../ptraddr.py" "$W/fin" | tail -4 | tee "$W/fin/addr"
    grep -q "^$ADDR " "$W/fin/addr" || echo "WARNING: the pointer is not at $ADDR: change addr= in the launcher"
    ;;
  view)
    # The login opens the guest folder as icons, and there a double click in the second row opens the icon
    # after it (HiveWrite.app opened Library). Close it: the guest icon opens a list, which is right.
    python3 "$HERE/click.py" "$W/fin" 100,678 s2
    guest fin 'gkill HiveCut; gkill ProjectBuilder; gopen /Local/Users/guest/HiveCut/PB.project'
    sleep 9
    python3 "$HERE/click.py" "$W/fin" 40,120 s1 163,120 s2
    guest fin 'gopen /Local/Users/guest/HiveCut.app'
    sleep 9
    python3 "$HERE/click.py" "$W/fin" m1250,1118
    shot fin "$W/view.png"
    ;;
  save)
    guest fin 'sync; sync; rm -f /private/tmp/*; ls -a /private/tmp'
    hmp fin "savevm golden" stop
    rm -rf "$W/seed"
    mkdir -m 700 "$W/seed"
    for x in $DISKS; do cp --reflink=auto "$W/fin/rhapsody-$x.qcow2" "$W/seed/"; done
    hmp fin cont
    guest fin "$(grep -v '^#' "$HERE/printer.sh")"
    hmp fin "delvm golden" "savevm golden" quit
    sleep 1
    for d in fin seed; do for x in $DISKS; do
      qemu-img check -q "$W/$d/rhapsody-$x.qcow2"
      qemu-img snapshot -l "$W/$d/rhapsody-$x.qcow2" | tail -1
    done; done
    ;;
  try)
    end try
    rm -rf "$W/try"
    mkdir -m 700 "$W/try"
    for x in $DISKS; do cp --reflink=auto "$W/fin/rhapsody-$x.qcow2" "$W/try/"; done
    EXTRA="-qmp unix:$W/try/lamps.sock,server=on,wait=off" launch try
    ;;
  swap)
    N=pre-${2:?swap needs a name, such as 20261230b}
    # "swap <name> anyway" is for a tab that was left open, when the operator has said so.
    free() { [ "${3:-}" = anyway ] || kh-viewers rhapsody | grep -qw free; }
    for x in $DISKS; do
      [ ! -e "$S/rhapsody-$x.qcow2.$N" ]
      install -m 600 /dev/null "$S/new-$x.qcow2"
      cp --reflink=auto "$W/fin/rhapsody-$x.qcow2" "$S/new-$x.qcow2"
      qemu-img snapshot -l "$S/new-$x.qcow2" | grep -qw golden
    done
    free "$@" || {
      kh-viewers rhapsody
      rm -f "$S"/new-*.qcow2
      exit 2
    }
    systemctl stop streamhost@rhapsody
    # The launcher ends the old QEMU, but only after the disks have changed under it.
    p=$(cat "$S/qemu.pid" 2>/dev/null || true)
    if [ -n "$p" ] && grep -qsF "$S/" "/proc/$p/cmdline"; then
      kill "$p"
      while kill -0 "$p" 2>/dev/null; do sleep .3; done
    fi
    for x in $DISKS; do
      mv "$S/rhapsody-$x.qcow2" "$S/rhapsody-$x.qcow2.$N"
      mv "$S/new-$x.qcow2" "$S/rhapsody-$x.qcow2"
    done
    for f in qemu-streamhost.sh station.env; do cp -p "$S/$f" "$S/$f.$N"; done
    systemctl start streamhost@rhapsody
    sleep 4
    systemctl is-active streamhost@rhapsody
    tail -5 "$S/daemon.log"
    ;;
  seed)
    N=pre-${2:?seed needs a name, such as 20261230b}
    [ ! -e "$SEEDS.$N" ]
    mkdir -p "$SEEDS.$N"
    for x in $DISKS; do
      cp --reflink=auto "$W/seed/rhapsody-$x.qcow2" "$SEEDS/new-$x.qcow2"
      chown --reference="$SEEDS/rhapsody-$x.qcow2" "$SEEDS/new-$x.qcow2"
      chmod --reference="$SEEDS/rhapsody-$x.qcow2" "$SEEDS/new-$x.qcow2"
      mv "$SEEDS/rhapsody-$x.qcow2" "$SEEDS.$N/"
      mv "$SEEDS/new-$x.qcow2" "$SEEDS/rhapsody-$x.qcow2"
    done
    echo "clones that run now still have the old seed: systemctl restart kh-gallery-ops when all are free"
    ;;
  hmp) hmp "${@:2}" ;;
  sh) guest "$2" "$3" ;;
  shot) shot "$2" "$3" ;;
  kill) end "$2" ;;
  *)
    sed -n '2,18p' "$0"
    exit 1
    ;;
esac
