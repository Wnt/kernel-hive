# shellcheck shell=bash
# native.d/datarover.sh — General Magic DataRover 840 (1998), Magic Cap 3.1.
#
# THE EMULATOR IS A FORK. Mainline MAME has no Magic Cap machine; the driver
# (src/mame/skeleton/datarover.cpp) lives in github.com/ddanila/mame, branch
# `custom`, which forked from mainline 0.289 in August 2026, so the shared
# patch stack applies to it once mame-datarover-modules-order.patch has moved
# one line of modules.lua. The companion project, with the ROM's origin and the
# research behind the driver, is github.com/ddanila/magic-cap-emulator.
#
# ROM: magiccap-usa.image, 4 528 151 B, sha256 94785cb334f14eac00ed200af014c35972b4f25694103bc6a49b3afa280a6f1b
# (MagicCap-USA.zip from joshcarter.com/magic_cap/packages). Never committed.
#
# PEN: IPT_LIGHTGUN_X/Y, 0..0xffff, as on the Palm: MAME_CTL_ABS=1 writes the
# field from the surface pixel. The three-point calibration of the first start is done
# with the same map, so Magic Cap's own map is its inverse.
#
# PHONE: the machine's fax modem is software on its processor and its line is a
# sound stream, `-bitb domain./path`. mame-posix-socket-relisten.patch lets the
# museum's telephone exchange come and go (scripts/phone/soundmodem.py).
#
# USE_SLIRP=0: the driver can give a PC Card the host's network. Not here.

NATIVE_DRIVER=datarover840
NATIVE_SUBTARGET=datarover
NATIVE_SOURCES=src/mame/skeleton/datarover.cpp
NATIVE_MAME_GIT=https://github.com/ddanila/mame.git
NATIVE_MAME_TAG=349296feeed4f47d80652b5fd7be20dbe34fb7c5
NATIVE_MAME_BASE=349296feeed4f47d80652b5fd7be20dbe34fb7c5
NATIVE_GEOM=480x320
NATIVE_MAME_ARGS=(-view LCD)
NATIVE_MAKE_ARGS=(USE_SLIRP=0)
NATIVE_BASE_PATCHES=(mame-datarover-modules-order.patch mame-ctlsock.patch mame-drawshm.patch mame-kiosk-no-ui.patch)
NATIVE_EXTRA_PATCHES=(mame-ctlsock-ptr-tags.patch mame-ctlsock-abs-fields.patch mame-irix-skip-warnings.patch mame-posix-socket-relisten.patch mame-datarover-museum-settings.patch mame-datarover-sib-frames.patch mame-datarover-phone-wait.patch mame-r3900-fast-path.patch)
NATIVE_SKIP_WARNINGS=1

native_stage_roms() {
  local roms="$1"
  python3 "$HERE/../../debridge-convert/stage-romset.py" \
    "$OUT" datarover840 /data/assets-staging/datarover/roms "$roms" \
    datarover840
}

# A cold start shows the welcome picture after about 15 emulated seconds.
native_boot_gate() {
  native_gate_nonblack "$1" "$2" "$3" 20000 20
}
