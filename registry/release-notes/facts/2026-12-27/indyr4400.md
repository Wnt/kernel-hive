# indyr4400 — facts for the week closing 2026-12-27

- The museum's R4400 [SGI Indy](station:indyr4400) runs on a new version of its
  emulator, Iris, with the just-in-time compiler switched on. The same small
  programs that took it 6 to 7 seconds now take just over 1, about twice as
  fast as the R4600 Indy next to it (measured 2026-12-22, host clock).
- A pointer move reaches the screen in **29 ms**; it was 56 ms.
- `atlantis`, the swimming whales demo, went from 5.6 to 19 frames a second.
- The machine has **sound** for the first time. It stays audible after a reset.
- It idles on a third to a half of one processor core; it used to need three.
- Two of the fixes are the museum's own: the emulator left the sound chip out of
  its saved states, and it never noticed that IRIX was idle, because the idle
  loop is 60 steps long and the check came every 320.
- Windows can be moved and **resized from every edge and corner**, and `fsn`, the
  3D file browser, starts from its desktop icon (2026-12-23).

Sources: docs/guests/indyr4400.md "Measured cost" and "Audio".
