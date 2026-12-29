#!/bin/bash
# The checkpoint is a finished desktop; no boot clip is recorded for this station yet.
bootrec_scaffold_xserve2008() {
  BR_BOOT_KIND="vmstate"
  BR_CANVAS_W=1680
  BR_CANVAS_H=1050
  BR_FPS=30
  BR_HAS_AUDIO=0
  BR_DISKS="disk.qcow2"
  BR_DETECT_TIER=1
  BR_CF_THRESHOLD="0.005"
  BR_SETTLE_MS=3000
  BR_MAX_MS=600000
}
