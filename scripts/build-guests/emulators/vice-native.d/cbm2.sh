# shellcheck shell=bash
# vice-native.d/cbm2.sh — host-native conversion stanza for the Commodore
# CBM 710 (CBM-II / B-series, 6509). Sourced by build-vice-native.sh.
#
# Mechanical, with one thing worth carrying over from the bridged builder: its
# readiness gate was POSITION-based, not count-based, because the failure it
# had to catch was a window drawn at the wrong offset and silently clipped by
# the X root. There is no X root any more, but the check is still the only one
# that can tell a correctly framed banner from a misframed one, so it survives
# as VICE_GATE_BBOX below.
#
# NOT a near-duplicate of cbm8032 despite the same green 80-column banner —
# see the station's museum placard.

VICE_EMU=xcbm2
VICE_DATA_DIRS=(CBM-II)
# A 710 is the 128 KB model with its own screen. It loads these three images (the
# low 610, which this station ran until the 710, takes chargen-901237-01 through
# rom128l.vrs), plus the keymap the vicectl KEY verb resolves keysyms through.
VICE_ROM_REQUIRED=(
  CBM-II/basic-901242+3-04a.bin
  CBM-II/kernal-901244-04a.bin
  CBM-II/chargen-901232-01.bin
  CBM-II/rom128h.vrs
  CBM-II/gtk3_sym.vkm
)

# The bridged kiosk's flags minus `-sounddev alsa`. NO -CRTCdsize, and now for a
# better reason than the kiosk had: the kiosk dropped it because the doubled
# 1408x1056 window did not fit an 800x600 X root. Host-native there is no root
# at all, so the native surface simply IS the stream — same glyph size the
# visitor sees today, at a quarter of the encode cost of doubling.
VICE_GATE_ARGS=(-model 710 -pal -CRTCfilter 0 -CRTCcontrast 1000)
# MEASURED off the shm mapping 2026-12-29: 64 + 704*732*4. The 710 draws its
# letters 14 lines high, the 610 eight.
VICE_GEOM_EXPECT=704x732
# A DARK machine: green text on black, measured 1 952 pixels of ink on a
# 515 328-pixel surface in 2 colours. Both floors are therefore small, ~30 % of measured.
VICE_GATE_FLOOR=600
VICE_GATE_INK_FLOOR=600
VICE_GATE_CYCLES=20000000
# THE POSITION GATE, kept from the bridged builder. Measured ink bbox is
# rows 20..155, cols 32..295 (banner, "ready." and the cursor). Containment
# with slack, not equality: the cursor blinks, so the bottom edge moves.
VICE_GATE_BBOX=10:180:20:320
