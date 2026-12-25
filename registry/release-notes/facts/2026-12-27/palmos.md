# palmos — facts for release notes

**What changed for visitors:** the PalmPilot Professional works as a PalmPilot. It runs
at its own speed (it ran at a seventh of it), a short tap counts, and the four round
buttons, the scroll buttons and power do what is printed on them. On its own page it is
drawn with its case and its printed strip, so Applications, Menu, Calculator and Find can
be found. In the 3D hall its buttons go down. A finger is the stylus. It no longer
switches itself off while somebody reads, and Restore takes under a second instead of
three minutes.

**Under the hood:** seven faults in MAME's PalmPilot, repaired in
`scripts/build-guests/patches/mame-mc68328-palm.patch`. The largest: the LCD was shifted
out one pixel a timer callback, and a savestate wrote past the end of a 64-word buffer,
which is why the station had opened without one. The oddest: a tap could empty the
battery, as the converter that reads the pen reads the battery too.

Link: https://kernelhive.madekivi.fi/os/palmos
