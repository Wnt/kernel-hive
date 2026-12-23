# shellcheck shell=bash
# macos753-print/phase.sh — the museum's printer in Mac OS 7.5.3 (sourced by
# ../macos753.sh, which supplies launch/pointer/shot/guest_shutdown/log/die).
#
# Apple LaserWriter 8.5.1 brings Desktop Printer Utility, which makes an LPR
# desktop printer by IP address. It is happy with MacTCP (no Open Transport).
# Every step was done on a clone on 2026-12-23 with these coordinates; like the
# rest of this builder, the phase has not been run end to end in one pass.
# docs/guests/macos753.md "Printing to hpm477" has the reasoning.
#
# PRECONDITION: MacTCP is configured (10.99.0.23, docs/lab/retronet/
# WEB-STATION-macos753.md). The printer can be created without it; it prints with it.

PRINT_DIR="$HERE/macos753-print"
LW_SHA=240293d1b40f7e8ba0764bacdd1627325e217cab2b959840cde494afbb5ff7d9
LW_URL="https://discmaster.textfiles.com/file/11959/2014.06.ftp.ulg.ac.be.tar/ftp.ulg.ac.be/local/mac/_LaserWriter/8.5.1/LaserWriter_8.5.1.hqx"
PRINTER_NAME="HP Color LaserJet MFP M477fdw"
EXT=":System Folder:Extensions"

# hfs_edit <function> — run <function> with the guest's HFS volume mounted.
# hfsutils writes only raw images, so the qcow2 makes a round trip.
hfs_edit() {
  local raw="$WORK/disk.raw"
  export HOME="$WORK" # hfsutils keeps its current volume in ~/.hcwd
  qemu-img convert -f qcow2 -O raw "$WORK/disk.qcow2" "$raw"
  hmount "$raw" >/dev/null || die "the disk has no HFS volume"
  "$1"
  humount
  qemu-img convert -f raw -O qcow2 "$raw" "$WORK/disk.qcow2"
  rm -f "$raw"
}

print_stage_files() {
  local f
  hmkdir ":LW install"
  for f in "$WORK"/lw851/*.bin; do hcopy -m "$f" ":LW install:"; done
  # Ours, not HP's: the current HP PPD is far newer than this driver.
  hcopy -t "$PRINT_DIR/hpm477.ppd" "$EXT:Printer Descriptions:HP Color LaserJet M477"
  hattrib -t TEXT -c vgrd "$EXT:Printer Descriptions:HP Color LaserJet M477"
}

print_fix_files() {
  hcopy -m "$EXT:PrintingLib" "$WORK/PrintingLib.bin"
  python3 -I "$PRINT_DIR/mac_files.py" fix "$WORK/PrintingLib.bin" "$WORK/PrintingLib-fixed.bin" ||
    die "PrintingLib is not the 8.5.1 this fix knows"
  hdel "$EXT:PrintingLib"
  hcopy -m "$WORK/PrintingLib-fixed.bin" "$EXT:PrintingLib"
  hdel ":LW install:*"
  hrmdir ":LW install"
  hrename ":Apple LaserWriter Software" ":Apple Extras:Apple LaserWriter Software"
}

phase_print() {
  local tool
  for tool in hmount hcopy unar lsar; do
    command -v "$tool" >/dev/null || die "$tool missing (apt install hfsutils unar)"
  done
  media_cache_require "sha256:$LW_SHA" "$WORK/LaserWriter_8.5.1.hqx" "laserwriter-8.5.1" "$LW_URL" ||
    die "LaserWriter 8.5.1 unavailable"
  python3 -I "$PRINT_DIR/mac_files.py" pack "$WORK/LaserWriter_8.5.1.hqx" "$WORK/lw851"
  hfs_edit print_stage_files

  launch 6
  sleep 80
  log "Disk Copy: mount the six LaserWriter disks"
  pointer open 1110 52 >/dev/null
  sleep 3
  pointer key l w >/dev/null
  pointer chord o >/dev/null
  sleep 3
  pointer key d i s k >/dev/null
  pointer chord o >/dev/null
  sleep 8
  pointer click 765 585 >/dev/null # Agree
  sleep 4
  pointer click 350 200 >/dev/null # back to the Finder window
  pointer chord a >/dev/null
  pointer chord o >/dev/null
  sleep 45
  shot p0-disks
  pointer chord q >/dev/null
  log "LaserWriter 8.5.1 Installer (Easy Install, ~60 s)"
  pointer open 231 190 >/dev/null
  sleep 10
  pointer key ret >/dev/null # Continue
  sleep 6
  pointer click 765 585 >/dev/null # Agree
  sleep 6
  pointer key ret >/dev/null # Install
  sleep 60
  pointer key ret >/dev/null # the ColorSync note
  sleep 25
  shot p1-installed
  pointer key ret >/dev/null # Restart
  sleep 90

  log "Desktop Printer Utility: an LPR printer at 10.99.0.50, queue raw"
  pointer chord w >/dev/null
  pointer open 1110 52 >/dev/null
  sleep 3
  pointer open 234 195 >/dev/null # Apple LaserWriter Software
  sleep 3
  pointer key d e s k >/dev/null
  pointer chord o >/dev/null
  sleep 8
  pointer click 520 407 >/dev/null # Printer (LPR)
  pointer key ret >/dev/null
  sleep 6
  pointer click 328 119 >/dev/null # PPD: Change...
  sleep 4
  pointer key h p >/dev/null
  pointer key ret >/dev/null
  sleep 4
  pointer click 328 219 >/dev/null # Internet Printer: Change...
  sleep 4
  pointer key 1 0 dot 9 9 dot 0 dot 5 0 tab r a w >/dev/null
  shot p2-address
  pointer key ret >/dev/null
  sleep 4
  pointer chord s >/dev/null
  sleep 4
  # adb_pointer.py has no shifted text, so qmp-type.py types the name.
  python3 "$REPO/scripts/dev/qmp-type.py" --qmp "$QMP" "$PRINTER_NAME"
  shot p3-name
  pointer key ret >/dev/null
  sleep 10
  pointer chord q >/dev/null
  sleep 4
  # The icon lands with its label cut by the screen edge.
  pointer drag 1112 92 1064 104 >/dev/null

  shot p4-desktop
  log "BY HAND before --checkpoint: Sharing Setup owner 'Visitor', Macintosh 'Quadra 800'"
  log "BY HAND before --checkpoint: Memory, cache 7680K, 32-bit addressing on, restart"
  guest_shutdown
  hfs_edit print_fix_files
}
