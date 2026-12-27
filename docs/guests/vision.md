# Visi On 1.0 (VisiCorp, 1983)

Station `vision`, slot 152, udp 54152. An IBM PC XT (5160) under PCE, host-native in
its own namespaces. How it was built, measured and packaged is in
[VISION-WAVE.md](../lab/VISION-WAVE.md); this page is what you need to run it.

## Start state

The Visi On desktop with the Services window open on Word, Calc and Graph. PCE has no
save state, so a reset is a cold boot: the launcher copies `hd0.pbi` and the two
application manager floppies from `assets/vision/disk`, and `vision-inner.sh` types
`VISION` at `C:\>`. Ready in about 80 s.

To write a letter: `start`, Word, a name and Enter, `create`. Word was tried this way
after a reset on 2026-12-26. Calc opens the same way and takes numbers (tried 2026-12-27).
Graph starts and shows its series menu; no chart was made in it.

## Installing a title

1. Put the title's first floppy in B: (below). Click `install` in Services, then
   Archives, and follow the prompts. Each step takes about a minute.
2. When it asks for the second disk, change the floppy and go on.
3. Return to DOS with `exit` in the Services window (make it FULL to see the word), then
   stop the station and copy `work/hd0.pbi` over `assets/vision/disk/hd0.pbi`.

The image before Word, Calc and Graph is kept as `hd0.pbi.bak-20261226-era-apps`.

## Changing a floppy

Send SIGINT to `pce-ibmpc` to reach its monitor, then write to the monitor FIFO:

```
m disk.eject "1"
m disk.id "1"
m disk.insert "/work/VOWORD2.psi"
g
```

`1` is B:, `0` is A:. `di 1 /work/X.psi` is a syntax error in this build.
