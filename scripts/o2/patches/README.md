# Patches to Iris for the O2 station

Base: `techomancer/iris` 97c9fff7 with `Wnt/iris` `kh-native-2612` (40d13b40) merged in; the merge has no conflicts. Then `git am 000*.patch`.

Build on macOS: rustup with its own `RUSTUP_HOME` and `CARGO_HOME`, then
`cargo build --release --features lightning,jitv2,gpujit,idle-pause --bin iris`.
Build for the server: `scripts/build-guests/emulators/build-iris-o2.sh SRC OUT`.

1. Decode table: no zero-sized default device. Fixes a random hang in the PROM. The Octane's HEART had the same type.
2. `WAIT` gives the host its core back (R5000 idle loop).
3. Absolute pointer on displays other than Newport (`cursor_track`), and the 1600SW panel (`IRIS_O2_PANEL=1600sw`).
4. Snapshots find their binary on hosts without `/proc`.
5. A quiet screen costs little: the display thread took 5 % of an M5 core at idle, now 0.5 %. `IRIS_TIMER_SPIN_US=0` stops the timer thread's spinning.

Not a patch, but needed on a slow host: `IRIS_JIT_CACHE=1 IRIS_JIT_CACHE_DIR=...` keeps recompiled code between runs.
6. The restore, save and reset verbs hold the machine lock, from the Octane branch: a hard reset by the PROM could run in the middle of a restore.
