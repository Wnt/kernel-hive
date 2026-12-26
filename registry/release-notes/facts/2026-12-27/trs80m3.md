# trs80m3: facts for release notes

NOT ANNOUNCED YET: `trs80m3` is hidden (`listing.state`). Leave this out until it is listed.

**What changed for visitors:** the TRS-80 Model III of 1980, Radio Shack's computer in one case, with two disk drives.
A menu offers thirteen games and shows, a text editor, the disk directory and BASIC. F10 is its orange reset button.

**Under the hood:** the emulator sdl2trs runs without a window. Our patch gives it the picture, the keys, the sound and
the drive lamps, and takes away its menus and its way to the host's files.
