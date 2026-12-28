# decos boot capture — bridge prep

Status: **AUTHORED-UNTESTED**. No clip is recorded and `spa.bootVideo` is unset;
this file and the `decos)` arm in `bootrec-tiles.conf` exist so the cold-boot
path is audited, as the playbook requires before a tile ships.

The arm copies only the bridge `overlay.qcow2` (its shared base stays
read-only) and rewrites SSH 5829→6829. Before recording it stops `getty@tty1`
and reaps any simulator over clone SSH; after capture it starts the kiosk again.
Bridge kind intentionally skips `savevm`.

**Zero input is genuine, and a cold boot reaches the fixture.** The golden is RT-11 at
its prompt, and a cold boot arrives at the same screen, so a clip's last frame hands off
to the golden's first frame cleanly. Nothing is typed at any point.

Ready means that DEC's welcome text is printed and the `.` prompt stands below it. The
builder's test is the one to use here: `pnmcrop -black -verbose` reports lit pixels
within 80 px of the bottom edge. Canvas is the QEMU kiosk's scanout at 30 fps; the X root
is 1024×768.

**The kiosk reaps orphaned simulators with `SIGKILL`, and the prep command must
too.** SIMH catches `SIGTERM`, stops the simulated CPU and then keeps spinning
at 100 % of a core; a plain `pkill -x pdp11` in a prep step would leave a busy
orphan poisoning the recording's own CPU baseline. Use
`pkill -u bridge -KILL -x pdp11`.

Audio: the AC97 card is in the device set, as it is for every bridge tile, but
nothing in this guest makes a sound. Record with `BR_HAS_AUDIO=1` for device-set
parity and expect silence.
