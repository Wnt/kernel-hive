# Patches to Iris for the Fuel station

Base: `techomancer/iris` 97c9fff7 with `Wnt/iris` `kh-native-2612` (40d13b40) merged in. Then `git am 000*.patch`.
Build for the server: `scripts/build-guests/emulators/build-iris-fuel.sh SRC OUT`.

1. to 4. are the O2 station's first four: a hang in the PROM, `WAIT`, the absolute pointer on displays other than Newport, snapshots without `/proc`.
5. The absolute pointer on the VPro: the position and the hot spot are read from its cursor registers.
6. `IRIS_IDLE_LOOP=LO-HI` names the only guest loop to rest in. Without it the kernel's symbol search passed for the idle loop, and IRIX stood five minutes at "The system is coming up."
7. `IRIS_TIMER_SPIN_US`: the timer half of the O2's "a quiet screen costs little".
8. The `idle_park` tests no longer race the host's clock.
9. `IRIS_VPRO_SWAP_INTERVAL=2` latches a buffer swap at every second retrace at most: Quake draws 25 to 30 frames a second in under two cores, not 45 in three.
10. A restore, save or reset holds the machine's lock, so the hard reset the PROM asks for cannot land in the middle of it.
