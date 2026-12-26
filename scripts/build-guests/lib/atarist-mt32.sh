#!/usr/bin/env bash
# atarist-mt32.sh — put the Roland MT-32 and Master Tracks Pro into the running
# `atarist` kiosk (docs/guests/atarist.md, "The MT-32 on the MIDI port").
#
# Usage: atarist-mt32.sh <asset-dir> <ssh-port>      (on labhost, as root)
#        atarist-mt32.sh --fetch <asset-dir>         get the program and the songs
#
# <asset-dir> holds what is never committed:
#   hatari-mt32                    from emulators/build-hatari-mt32.sh
#   mt32_ctrl.rom, mt32_pcm.rom    the ROMs of an MT-32, control version 1.07
#   mtpro36.zip                    Master Tracks Pro 3.6
#   underworldmidi.zip, underworld2midi.zip     the songs
#   *.MTS                          the songs as Master Tracks Pro saved them
# The kiosk's own launch.sh and EMUDESK.INF are written by tiles/atarist.sh, or by
# this script when it finds them without the MT-32. Safe to run twice.
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
KEY="${BRIDGE_KEY:-/data/vms/bridge/bridge_key}"
MEDIA=/opt/bridge/media/atarist-apps
CTRL_SHA=a73a06c23ed38370e58a11fb1b86f7ea4c547061a60d7aa62bae446235fd2dff
PCM_SHA=d9164063f293410cf33f2f64cdcea6893b44723fe41938e07ec9aef58b406238
MTPRO_SHA=f6e08f4339399c6d7e79b3c14c4b8dae34e2c8c6063d0901187ad0f40f7f3b01
UW1_SHA=b39c29da390cfe73b1bcf8429d9acf4e567b733da85e2bd0067866e6bba97e5d
UW2_SHA=c73402208fd0b1b2d2931b6b242431bcad5dffb9302f1652ec01805c6bbabe70
MTPRO_URL=https://www.exxosforum.co.uk/atari/mirror/tamw/mtpro36.zip
SONGS_URL=https://www.oocities.org/ukcave/files

check() { # file sha256
  printf '%s  %s\n' "$2" "$1" | sha256sum -c - >/dev/null || {
    echo "atarist-mt32: $1 is missing or not the expected file" >&2
    exit 1
  }
}
fetch() { # url file sha256
  if [ ! -f "$assets/$2" ]; then
    curl -fsSL --retry 3 "$1" -o "$assets/$2.part"
    mv "$assets/$2.part" "$assets/$2"
  fi
  check "$assets/$2" "$3"
}

if [ "${1:-}" = --fetch ]; then
  assets="${2:?asset dir}"
  mkdir -p "$assets"
  fetch "$MTPRO_URL" mtpro36.zip "$MTPRO_SHA"
  fetch "$SONGS_URL/underworldmidi.zip" underworldmidi.zip "$UW1_SHA"
  fetch "$SONGS_URL/underworld2midi.zip" underworld2midi.zip "$UW2_SHA"
  exit 0
fi

assets="${1:?asset dir}"
port="${2:?ssh port}"
check "$assets/mt32_ctrl.rom" "$CTRL_SHA"
check "$assets/mt32_pcm.rom" "$PCM_SHA"
check "$assets/mtpro36.zip" "$MTPRO_SHA"
check "$assets/underworldmidi.zip" "$UW1_SHA"
check "$assets/underworld2midi.zip" "$UW2_SHA"
[ -x "$assets/hatari-mt32" ] || {
  echo "atarist-mt32: no $assets/hatari-mt32 (emulators/build-hatari-mt32.sh)" >&2
  exit 1
}

work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
music="$work/root$MEDIA/APPS/MTPRO"
mt32="$work/root/opt/bridge/mt32"
mkdir -p "$work/zip" "$music" "$work/root$MEDIA/ORIGINAL" "$mt32" "$work/root/etc/udev/rules.d"
for name in mtpro36 underworldmidi underworld2midi; do
  unzip -q "$assets/$name.zip" -d "$work/zip/$name"
done
chmod -R u+rwX "$work/zip"
# SKY and DEFAULT are for a General MIDI synth: on an MT-32 their sounds are wrong.
for name in MTPRO.RSC MTPREFS.MTP MTPRO.TXT ABOUTMTP.TXT; do
  cp "$work/zip/mtpro36/MT_PRO/$name" "$music/"
done
# The program as published often crashes while it starts; ORIGINAL keeps it as it was.
python3 -I "$here/mtpro_patch.py" "$work/zip/mtpro36/MT_PRO/MTPRO36.PRG" "$music/MTPRO36.PRG"
cp "$assets/mtpro36.zip" "$work/root$MEDIA/ORIGINAL/"
python3 -I "$here/mt32_song.py" split "$work/zip/underworldmidi/01 Introduction.mid" "$music/UNDERWLD.MID" "UNDERWORLD"
python3 -I "$here/mt32_song.py" split "$work/zip/underworldmidi/08 Combat.mid" "$music/COMBAT.MID" "COMBAT"
python3 -I "$here/mt32_song.py" split "$work/zip/underworld2midi/01 Theme.mid" "$music/UNDERWL2.MID" "UNDERWORLD II"
for song in "$assets"/*.MTS; do
  [ -f "$song" ] && cp "$song" "$music/"
done
cp "$assets/hatari-mt32" "$assets/mt32_ctrl.rom" "$assets/mt32_pcm.rom" "$mt32/"
# The display: the memory of the ivshmem device (qemu-streamhost.sh), for the kiosk's user.
cat >"$work/root/etc/udev/rules.d/60-mt32-lcd.rules" <<'EOF'
SUBSYSTEM=="pci", ATTR{vendor}=="0x1af4", ATTR{device}=="0x1110", RUN+="/bin/sh -c 'echo 1 > /sys%p/enable; chmod 666 /sys%p/resource2; ln -sfn /sys%p/resource2 /dev/mt32-lcd'"
EOF

nice -n15 tar -C "$work/root" --owner=0 --group=0 -cf - . |
  ssh -i "$KEY" -o BatchMode=yes -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
    -o LogLevel=ERROR -p "$port" root@127.0.0.1 "set -e
      tar -C / --no-overwrite-dir --keep-directory-symlink -xf -
      chown -R bridge:bridge $MEDIA
      chmod 755 /opt/bridge/mt32/hatari-mt32
      cp -n /etc/bridge/launch.sh /etc/bridge/launch.sh.no-mt32
      grep -q hatari-mt32 /etc/bridge/launch.sh || sed -i \
        's|^exec hatari |export HATARI_MT32_ROMS=/opt/bridge/mt32 HATARI_MT32_LCD=/dev/mt32-lcd\nexec /opt/bridge/mt32/hatari-mt32 |' \
        /etc/bridge/launch.sh
      grep -q MTPRO36 $MEDIA/EMUDESK.INF || sed -i \
        -e '/^#G .*GEMBENCH.PRG/a #G 06 FF C:\\\\APPS\\\\MTPRO\\\\MTPRO36.PRG@ *.MTS@ 105 @\r' \
        -e '/^#X .*GEMBENCH.PRG/a #X 06 02 06 FF   C:\\\\APPS\\\\MTPRO\\\\MTPRO36.PRG@ MASTERTRACKS@\r' \
        $MEDIA/EMUDESK.INF
      udevadm control --reload
      udevadm trigger --action=add --subsystem-match=pci --attr-match=device=0x1110
      udevadm settle
      ls -lL /dev/mt32-lcd || echo 'atarist-mt32: no display device in this QEMU'
      grep -q MTPRO36 $MEDIA/EMUDESK.INF"
echo "atarist-mt32: installed; restart the kiosk (systemctl restart getty@tty1)"
