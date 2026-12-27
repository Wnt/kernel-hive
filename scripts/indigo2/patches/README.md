# Patches to Iris for the Indigo2 station

Base: `Wnt/iris`, branch `kernel-hive`, 8579fbee. Then `git am 00*.patch`.
Build for the server: `scripts/build-guests/emulators/build-iris-indigo2.sh SRC OUT`.

1. The absolute pointer on XZ graphics (GR2): the position is read from the VC1's cursor registers.
2. A named idle loop runs interpreted. IRIX 4's is so short that the recompiler ran it past the point where the parking looks.
3. `IRIS_CTL_ARROW_X`, `IRIS_CTL_ARROW_Y`: the hot spot of the arrow the golden is parked with. The VC1 holds only position plus hot spot.
