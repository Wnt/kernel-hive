#!/bin/bash
# Case-arm values for recording the olo station on a clone (the live arm goes
# into bootrec-tiles.conf bootrec_load_tile; this file mirrors ravynos's).
# A cold boot stops at Olo's own login screen (olo-login has no autologin and
# waits for the password); the golden begins at the logged-in scene. A clip
# recorded by this arm therefore cannot satisfy the last-frame == first-live-frame
# invariant, so no boot video is recommended. Canvas, audio and disk values are
# from the production launcher; the TIER 3 TIMER AND MAX ARE NOT MEASURED (the
# ledger records no cold-boot-to-login-screen time) -- measure before use.
bootrec_scaffold_olo() {
  BR_BOOT_KIND="vmstate" # resetMode=loadvm; golden vmstate lives in olo.qcow2
  BR_CANVAS_W=1280       # virtio-vga xres/yres, pinned through EDID
  BR_CANVAS_H=800
  BR_FPS=30
  BR_HAS_AUDIO=1 # -audiodev dbus 48000/2/s16 + intel-hda (the guest emits no sounds of its own)
  BR_AUDIO_RATE=48000
  BR_AUDIO_CH=2
  BR_DISKS="olo.qcow2" # the ONLY writable disk (virtio-blk); carries the vmstate
  # Launcher hostfwd 127.0.0.1:5928-:22 (exec channel); clone port = +1000 by convention.
  BR_HOSTFWD_ORIG=5928
  BR_HOSTFWD_CLONE=6928
  # Tier 3: the cold boot ends at a login screen that never changes again; there
  # is no settling desktop to detect. No record driver: the login is supervised.
  BR_DETECT_TIER=3
  BR_TIER3_TIMER_MS=90000 # UNMEASURED placeholder
  BR_MAX_MS=180000        # UNMEASURED placeholder
}
