# Lamps that light and doors that open

What a closed model (`near.glb`) must hand over so that the 3D hall can light its lamps by the
machine's real state and open its drives, doors and flaps. The method for the rest is in
[`HQ-MODELS.md`](HQ-MODELS.md). The hall reads names and one extra, nothing else: a model that
follows this page needs no code of its own.

## In the kit

Both go into `kit["controls"]`, like the keys: the objects stay in their group too, and `loosen`
in `blender/hq/panels.py` cuts them loose after the shade is baked. Millimetres, desk axes
(front −Y, up +Z), as everywhere in the kit.

    "controls": {
      "lamp_hd":  {"of": "system", "parts": [lens], "at": (x, y, z), "on": "#ffb21a"},
      "tray_cd":  {"of": "system", "parts": [door, tray], "at": (x, y, z), "name": "CD-ROM tray",
                   "open": {"move": (0, -118, 0), "time": 1.6}},
      "button_cd": {"of": "system", "parts": [ceject], "at": (x, y, z), "press": (0, 1.2, 0), "works": "tray_cd"},
      "door_front": {"of": "system", "parts": [...], "at": <a point on the hinge>, "name": "Front door",
                   "open": {"axis": (1, 0, 0), "deg": 88, "time": 0.6}},
      "lever_fd0": {"of": "system", "parts": [...], "at": ..., "name": "Drive lever",
                   "open": {"axis": (0, 1, 0), "deg": 90, "time": 0.25}, "behind": "door_front"},
    }

| Key | Meaning |
|---|---|
| `on` | the lamp's colour when lit, from a photo of a lit one or the manual; `"red": "#..."` or `"amber"` beside it for a lamp that has a second colour |
| `open` | what opening does: `move` in mm, or `axis` and `deg` about `at`, or both; `time` in seconds, as fast as the real one |
| `behind` | what must be open first; the hall opens it by itself, and closes in the other order |
| `works` | the part a button opens and closes; a part without a button is clicked itself |
| `rides` | on a lamp or a part: the part it sits on, such as `tray_cd`, so that it goes along with it |
| `press`, `tilt` | how far a button goes in, in mm; `{"press": (axis, degrees)}` for one that rocks, with `press` (0, 0, 0) |
| `name` | short English name, the label of the part |
| `runs` | a tape in two vacuum columns, such as `tape_1`: where its rollers and columns are, in mm from `at` (`runs()` in `blender/hq/machines/tape_ibm7094/run.py`). `spa/src/museum/hall/tapeRun.ts` draws it anew with its loops as far down as the panel's `loopsOf` says. Listed under `turns` too |
| `spins`, `slides` | an axis about `at`, or a way in mm: what turns or goes by itself while the machine works, such as `reel_file_1`, `drum_stacker` or `cards_hopper`. The machine's panel (`turnOf` in `spa/src/museum/hall/lightPanels.ts`) says how far, in radians or as a share of the way. List such nodes under `turns` in `live_parts.json` |

In the file each of these nodes also names its group: `"of": "system"`. When an open unit replaces that group, they go away with it.

The model stands with **everything shut and every lamp dark**: the lens has the colour of the unlit
lamp, and no lamp is painted lit into a picture. A lamp that was drawn lit must be drawn again.

## Names

The name says what the lamp means, and that is how the hall finds its state:

| Lamp | Lit by |
|---|---|
| `lamp_power` | the machine is on |
| `lamp_monitor` | the display is on |
| `lamp_hd` | reads and writes of the hard disk |
| `lamp_fd0`, `lamp_fd1` | the first and second diskette drive (also a Microdrive or a tape unit) |
| `lamp_cd` | the CD or DVD drive |
| `lamp_drive` | one lamp for all drives together; on `jaz1gb`, a drive in a box of its own, only the word `jaz`, the removable QEMU disk with `jaz` in its name |
| `lamp_net` | traffic on the network, on a QEMU station with a tap; `net_0`, `socket`, `nic_active_0` and `lan_active_0` are the same, the port with the cable |
| `lamp_caps`, `lamp_num`, `lamp_scroll` | the lock lamps of the keyboard, as the guest sets them |
| `lamp_<own word>` | anything else, with a line in the list; `lamp_<word>_0`, `_1` ... for a row, from the left or from bit 0 |

The state comes with the station's stream (`KIND_PARAMS` subtype 5, `streamhost/streamhost/src/lamps.rs`): on a
QEMU station from the operation counts of its drives, which `kh-emu-run` serves on `lamps.sock`, and from the lock lamps
the guest sets; on a station whose emulator has a control socket of ours (VICE, FS-UAE) from the emulator itself, which
answers the verb `LAMPS` with a line `EV LAMP fd0 1` for every change. An emulator without the verb leaves its lamps dark.
A switch that the machine itself knows stands as the machine says: a register lamp named like the lever, `lever_extend` or
`lever_tw:17-0` for a row of them, moves it, whoever threw it. What a click on it does in the machine is in
`spa/src/museum/buttonKeys.ts`. The PDP-1's console works so.
`heartbeat` goes on and off for as long as the machine is on.

The columns of a BeBox, `load0_<n>` and `load1_<n>` from the lowest up, show how hard each processor of the QEMU guest
works, on a station with `SH_LOAD_LAMPS=1` (`load_lamps.rs`). One processor lights one column.
Where the guest is an emulated BeBox, `SH_LOAD_LAMPS=bebox` reads the byte that BeOS itself writes to the front panel.
`SH_LOAD_LAMPS=host_a:23,host_b:23` names other columns and how many lamps each has, as on the Xserve RAID; with fewer processors
than columns they take turns. The lamps `drive_<n>` of an array blink together with the station's `hd`.

A MAME station names what lights its lamps in `SH_MAME_LAMPS` (`streamhost/streamhost/src/mame_lamps.rs`): values that
the emulated machine holds, such as the motor line of a floppy drive, read over the control socket with mamectl's
`ITEM`. Try a value first: while the machine reads a disk, `ITEM :fdc:0:35dd/0/m_mon` has to change. An emulator
needs no new build for it, but only the first element of an array can be read. The timers of a device are
in that list too: the Apollo's disk controller keeps no address to look at, but starts one for each read.

An emulator that tells nothing of its drives (Previous, es40, PCE) still moves the place at which it reads
the file of a disk. `SH_DISK_LAMPS=hd=disk.dd cd=os.iso` names those files by the end of their path, and the streamhost
follows them (`streamhost/streamhost/src/disk_lamps.rs`) in the process of `SH_IDLE_PAUSE_PIDFILE`: the lamp is lit while the place
moves, and the way of a hard disk's arm goes to its sound. Look first whether `pos` in `/proc/<pid>/fdinfo/<fd>` moves while
the machine reads: an emulator that uses `pread` leaves it where it is.

The console of the PDP-11/70 shows the processor that Open SIMH simulates inside the QEMU guest: `run`, `master`,
`kernel`, `super`, `user`, `address_<n>` and `data_<n>`, on a station with `SH_SIMH_PANEL` (`simh_panel.rs`). They are
read from the guest's memory, at addresses that the golden settles. After a new golden, print the line again with
`scripts/dev/simh-panel.py <station> <simulator>`; with a stale one the panel stays dark or shows nonsense.

A console that shows whole registers, such as the BESM-6's with its 545 lamps, gets one number for each register and not a
word for each lamp: `"bits":{"acc":10}` lights `lamp_acc_1` and `lamp_acc_3`, for bit `n` of the number is the lamp
`<register>_<n>`. The emulator writes its registers into a file as a ring of samples, whose layout `register_lamps.rs`
gives; the station names the file in `SH_REGISTER_LAMPS_FILE` and says in `SH_REGISTER_LAMPS` which lamps each word
lights, from the youngest bit to the oldest: `acc:1-48`, or `ac:17-0` for a machine of DEC that counts from the oldest.
A name without numbers, `run`, is a single lamp, and `run+fetch+pc:17-3` puts several into one word, the youngest bit first. The file is read ten times a second while somebody watches, and only what
has changed is sent.

A device beside the machine that an emulator plays along with it writes its display into a file, which the station names in
`SH_DISPLAY_TEXT` (`display_text.rs`): `mt32:20:mt32.lcd` is the MT-32 of the Atari ST. The text goes out with the lamps, and the
hall writes it on the pane that the model names `lcd` (`hall/display.ts`).

The light panels of the Connection Machine CM-5 are sixteen nodes, `led_0` to `led_15`; each holds one lamp in every row of all the
boards. The hall plays them (`spa/src/museum/hall/lightPanels.ts`), for no emulator runs the machine: six of them are lit, first 0, 1, 3, 7, 8 and 12, and at
each step `(k + step) % 16` for every k of the set. Bands of four rows then run left and right in turn, as in the machine's own interleaved
modes. One member of the set changes now and then for the random look. Which row belongs to which phase is an ESTIMATE.

The Connection Machine CM-2 has sixteen such nodes too, `leds_front_0` to `leds_front_7` and `leds_rear_0` to `leds_rear_7`, each with 64 lamps
scattered over every door of its face. The same file plays them: every 100 to 250 ms each node goes on or off at random, half
of them lit on average; all are dark while the machine is off.

The IBM 7094 has no station either, but an emulator in the visitor's own browser. Its lamps are a panel of the same file, by the names of
the registers: `accumulator_35`, `counter_21`, `drive_1_selected`. They show one state of the registers ten times a second, not the blur of thousands
that the eye saw ([`IBM7094.md`](IBM7094.md)).

A machine that no station runs may show one moment from a photo of it at work: `MOMENT` in `parts.ts` lists the lamps that are lit there, as on
the panel of the ELEA 9003. They never change, and the page of the machine says so.

A lamp whose state nobody tells stays dark; `power`, `monitor`, `mains`, `run`, `supply`, `diag_<n>`, `link`, `lan_link`, `switch`, `ready`, `online`, `select`, `std`, `column`, `mouse`, `source_0`, `lsi_run`, `ready_<n>`, `addressing_22` and `<word>_power`, `_ready`, `_normal`, `_confidence_a<n>`
are lit while the machine is on. `hd_0`, the first of a row of disks, is the station's `hd`. The hall's side is `spa/src/museum/hall/parts.ts` and `touch.ts`.

Every lamp is a node of its own, also in a row of forty: the hall joins them into one draw, so lamps
do not count against the 30 draws. Two machines in one set (a terminal and its host) have their own files, and so their own names.

Parts that open begin with `tray_`, `door_`, `lid_`, `flap_` or `lever_`, buttons with `button_`; then the drive (`cd`, `fd0`, `fd1`) or the place.

A button of the machine itself, such as the three keys of the BESM-6's desk, sends the machine a key while one sits at it: `spa/src/museum/buttonKeys.ts` has which.

## What must be behind it

- A tray or door leaves a **real opening**: 25 mm deep at least, dark walls, and no hole through which one sees the empty case. A CD tray is a whole tray with its hollow for the disc,
  at least 120 mm long, that is wholly inside the machine when shut; there it may stand in a `fill_` block, which nobody sees.
- Nothing may pass through anything else on the way, the table and the monitor's foot included.
- The shade is baked with everything that opens lifted away (`panels.apart`), so the inside is lit as in an open machine. The outside keeps the shade of the shut machine (`panels.blend`).
- The inside is drawn from a photo of the drive when it is open. Without one: ESTIMATE in the source table.
- `<machine>.open.glb` stays as it is: the hall shuts everything before a machine is taken apart, so it must agree with the shut state.
- Colours of lit lamps, their places and meanings each get a line in `<machine>.sources.md`; a guess is an ESTIMATE there.
- The budget grows by 3 000 triangles and by one draw for each part that opens.

`python3 blender/hq/check_live.py <dir>/<machine>.near.glb` checks names and extras against this page and the list.
`node blender/halls/live-check.mjs` lights and opens them in the hall itself, from a folder of models that nobody has published yet.

## The list

`blender/hq/live_parts.json`: what each machine has, read from its own source table, and in which wave it is made (1 first).
`load_0..15` means sixteen lamps, `lamp_load_0` to `lamp_load_15`. `ask` is for the modeller to settle from photos or the manual; then the line is corrected.
A lamp or a part that is found on the way and is missing there is added.
