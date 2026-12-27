# Patches to Iris for the Octane station

Base: `techomancer/iris` 97c9fff7 with `Wnt/iris` `kh-native-2612` (40d13b40) merged in. Then `git am 00*.patch`.
Build for the server: `scripts/build-guests/emulators/build-iris-octane.sh SRC OUT`.

1. to 4. are the O2 station's first four: a hang in the PROM, `WAIT`, the absolute pointer on displays other than Newport, snapshots without `/proc`.
5. `IRIS_IDLE_LOOP=LO-HI` names the only guest loop to rest in (the Fuel's).
6. The absolute pointer on IMPACT graphics: the position and the hot spot are read from the VC3's cursor registers.
7. A named loop is recognised from three samples instead of a full window.
8. `IRIS_TIMER_SPIN_US`: the timer half of the O2's "a quiet screen costs little".
9. `IRIS_IDLE_LOOP` takes a second range: the Octane's `idle` calls `idler` from elsewhere. An idle desktop went from 65 % of a core to 3 % on the development Mac.
10. The control socket and the startup restore hold the machine's lock. A PROM asks for a hard reset early in a cold boot; it used to run in the middle of a restore and leave a black screen, one Octane start in 14.
