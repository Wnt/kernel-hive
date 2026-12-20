#!/bin/sh
# hive-printer.sh - set up the retronet printer in the Ubuntu 4.10 "Warty" live-CD station (hw-emu S7 M1, track EL).
#
# Run it once in the station's live session, as the desktop user, before the station's snapshot is captured again:
#     sh hive-printer.sh [PRINTER_ADDRESS [PATH]]
#   PRINTER_ADDRESS  10.99.0.50 on the retronet (the default); 10.47.7.77 in the hw-emu test rig. Nothing else differs.
#   PATH             socket (default: raw port 9100), ipp (ipp://ADDRESS/ipp/print) or lpd (lpd://ADDRESS/raw).
#                    All three printed with this CUPS in the rig; raw 9100 is the simplest and the default.
# The station has no exec channel and cannot reach labhost, so the script is TYPED into a gnome-terminal over QMP:
# the file holds no tab and no backslash on purpose (readline would complete a tab; qmp-type.py would eat a
# backslash), and comment lines are stripped before typing. Procedure: docs/guests/ubuntu.md "Printing to hpm477".
# Origin: the hw-emu S7 M1 proof (proofs/hive/m1-ubuntu/hive-printer.sh), proven there against the rig printer.
#
# What it does, and why:
# 1. As shipped, this live CD cannot print at all: every job to a queue with a driver ends with "Unable to convert
#    file 0 to printable format". cupsd 1.1.20 reads the directory /etc/cups twice (opendir, read *.types, rewinddir,
#    read *.convs), and on the CD's overlay root (mini_fo over the compressed image) the pass after rewinddir() returns
#    nothing, so no conversion rule is loaded. The script copies /etc/cups to the session's RAM disk (tmpfs, where
#    rewinddir works), mounts the copy over /etc/cups and restarts cupsd. (The init script cannot stop this cupsd,
#    so it is stopped by its process id.)
#    It also turns cupsd's log rotation off (MaxLogSize 0): this cupsd runs as user cupsys and cannot rotate
#    error_log in root's /var/log/cups, so at the size limit (1 MB) it silently stops logging (reproduced in the rig
#    with a 20 kB limit). Once, with a log past 1 MB after debug logging, the next cupsd that was started hung for
#    good in uninterruptible sleep and /var/log/cups could not be listed any more (seen once, not reproduced).
#    Without rotation the log simply grows in RAM, about 1.5 kB per job.
# 2. It adds one queue, "M477", with a PostScript driver that is on the CD (HP Color LaserJet 4600,
#    Foomatic/Postscript: colour, PJL job header the M477 accepts), paper A4, and makes it the default, so GNOME
#    applications (gedit), Firefox (lpr) and the command line print to it without further choices.
# The session lives in RAM: the mount, the running cupsd and the queue are all part of the snapshot taken afterwards.
# Running the script again is harmless (step 1 is skipped when already done; the queue is rewritten).
#
# By hand afterwards (optional): Firefox prints on Letter until File > Print > Properties > Paper Size is set to A4
# once; check with System > Printing > M477 > Properties > "Print a Test Page" or
#     lp /usr/share/cups/data/testprint.ps

P=${1:-10.99.0.50}
WAY=${2:-socket}
Q=M477
PPD=foomatic-ppds/HP/HP-Color_LaserJet_4600-Postscript.ppd.gz
case $WAY in
  socket) URI=socket://$P:9100 ;;
  ipp) URI=ipp://$P/ipp/print ;;
  lpd) URI=lpd://$P/raw ;;
  *)
    echo "hive-printer: unknown path '$WAY' (socket, ipp or lpd)"
    exit 2
    ;;
esac

rewind_ok() { # true when a second pass over directory $1 after rewinddir() sees its entries
  perl -e 'opendir(D, $ARGV[0]) or exit 1; my @a = readdir(D); rewinddir(D); my @b = readdir(D); exit(@a && @a == @b ? 0 : 1)' "$1"
}
cupsd_pids() { ps ax -o pid= -o comm= | awk '$2 == "cupsd" { print $1 }'; }

echo "hive-printer: printer $P, path $WAY ($URI)"

# 1. conversion rules: /etc/cups from a file system where rewinddir works
if rewind_ok /etc/cups; then
  echo "hive-printer: /etc/cups reads twice (nothing to repair)"
else
  done_=
  for T in /home/cups-etc /dev/shm/cups-etc /tmp/cups-etc; do
    sudo rm -rf "$T" && sudo mkdir -p "$T" || continue
    (cd /etc/cups && sudo tar cf - .) | (cd "$T" && sudo tar xpf -) || continue
    if rewind_ok "$T"; then
      sudo mount --bind "$T" /etc/cups && rewind_ok /etc/cups && {
        done_=$T
        break
      }
      sudo umount /etc/cups 2>/dev/null
    fi
    sudo rm -rf "$T"
  done
  [ -n "$done_" ] || {
    echo "hive-printer: FAILED: no RAM disk directory where rewinddir works"
    exit 1
  }
  echo "hive-printer: /etc/cups now comes from $done_ (tmpfs)"
fi

sudo grep -q '^MaxLogSize' /etc/cups/cupsd.conf || sudo sh -c 'echo "MaxLogSize 0" >> /etc/cups/cupsd.conf'

# cupsd must load its rules again: stop it by pid (bounded wait), start it, wait for it (bounded)
for p in $(cupsd_pids); do sudo kill "$p"; done
i=0
while [ -n "$(cupsd_pids)" ] && [ $i -lt 20 ]; do
  sleep 1
  i=$((i + 1))
done
[ -z "$(cupsd_pids)" ] || {
  echo "hive-printer: FAILED: cupsd does not stop"
  exit 1
}
sudo /etc/init.d/cupsys start >/dev/null 2>&1
i=0
while ! lpstat -r 2>/dev/null | grep -q 'is running' && [ $i -lt 30 ]; do
  sleep 1
  i=$((i + 1))
done
lpstat -r 2>/dev/null | grep -q 'is running' || {
  echo "hive-printer: FAILED: cupsd does not start"
  exit 1
}

# 2. the queue
sudo lpadmin -p $Q -E -v "$URI" -m $PPD -o PageSize=A4 -D "HP Color LaserJet MFP M477fdw" -L "retronet $P" || {
  echo "hive-printer: FAILED: lpadmin"
  exit 1
}
sudo lpadmin -d $Q || {
  echo "hive-printer: FAILED: lpadmin -d"
  exit 1
}
lpstat -t
echo "hive-printer: OK - queue $Q on $URI is the default printer"
