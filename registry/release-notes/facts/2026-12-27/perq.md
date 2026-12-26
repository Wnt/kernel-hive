# perq — facts for release notes

**What changed for visitors:** the PERQ can now make documents. `pepper letter.mss` opens
a letter for changing, and `mint` sets it in type: a whole page, with proportional letters
and justified lines, on a screen shaped like the page. 3Prose (a plain-text formatter) and
DP (a drawing program) are there too, and `?` lists them all. The paper guide beside the
machine has two new pages. The two text editors were on the disk from the start; nothing
told visitors so.

**Under the hood:** Mint (Peter Hibbard, Carnegie Mellon University) survives only as
compiled modules for the previous major release of the operating system. 85 small edits
fit it to POS G.7. The disk is now built by a script that writes the PERQ's own file
system and links its programs from outside, checked word for word against the machine's
own linker.

**It prints:** the PERQ has its own Canon laser printer, 300 dots to the inch. `cprint` prints a
file, and `Ctrl+Shift+P` prints whatever the screen shows, dot for dot, from any program. The
driver is part of the operating system, so the system was built anew from outside with the
printer in it, the way PERQ Systems' own installation script did it on the machine.
(Not yet for visitors to see: the paper shows in the hall when the printer's model stands there.)

Links: https://kernelhive.madekivi.fi/os/perq
