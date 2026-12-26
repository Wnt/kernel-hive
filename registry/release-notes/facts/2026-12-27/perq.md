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

Links: https://kernelhive.madekivi.fi/os/perq
