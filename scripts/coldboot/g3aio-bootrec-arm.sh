#!/bin/bash
# Draft case arm for scripts/coldboot/bootrec-tiles.conf.
# The station has no snapshot: a restore is a cold start, and the emulator stays black until the Finder is up.
bootrec_scaffold_g3aio() {
  BR_BOOT_KIND="restart"
  BR_CANVAS_W=832
  BR_CANVAS_H=624
  BR_FPS=30
  BR_HAS_AUDIO=0
  BR_DISKS="" # the disk is mapped copy-on-write and never written
  BR_DETECT_TIER=1
  BR_CF_THRESHOLD="0.005"
  BR_SETTLE_MS=3000
  BR_MAX_MS=180000
}
