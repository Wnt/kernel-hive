# Symbolics XL1200 (`symbolics`)

Symbolics, 1990 (launched in May of that year, [Computer Business Review](https://www.techmonitor.ai/technology/symbolics_claims_new_xl1200_offers_big_price_performance_gain)):
an Ivory processor with 40-bit tagged words, 16 megawords of memory, a black and white console, Genera 8.3. Host-native
**[xl1200-emu](https://github.com/unya/xl1200-emu)** (MIT) at commit `4881fe1`, with our patch `streamhost/xl1200-emu-patches/0001-kh-station-plane.patch`.
No QEMU and no X server. Its Ethernet is on the museum's own network ([`STATION-symbolics.md`](../lab/retronet/STATION-symbolics.md)).
Slot 242, UDP 54242. Open to visitors since 28 December 2026. The hall's model is `xl1200`.
The hall's Symbolics 3600 is another machine, and only on show: no emulator of that family was found.

## Reproduce

```
XL1200_BUILD=<scratch> XL1200_DEST=<assets> scripts/build-guests/emulators/build-xl1200-emu.sh
scripts/build-guests/tiles/symbolics.sh --from <a directory with bin, media and state>
```

The live assets are `/data/vms/streamhost/assets/symbolics`: `bin/`, `media/` and `state/golden.snap`. None of it is in the repo. Genera
belongs to its owners; the emulator's authors do not ship it either.

| File | From | SHA-256 |
|---|---|---|
| `boot0.vhd`, the disk before our changes | archive.org, item `boot0.vhd`; the same as the MiSTer core of this machine names | `75b2f2daf0a483092b18cfe73c275899c13338006ebea989cd3b0beb81117758` |
| `genera.vhd`, the station's disk | made from it as below | `4a8e7f4c0ab5fcdb1fd8c870db4abb57154111ee94798020f2fbbcd74c82d59e` |
| `rom.dump`, the boot ROM | the release 0.13 of xl1200-emu (`prom/custom-rom.dump`), written by its authors | `b4407feda1d6842d561e11a5e9e568bd30ff771fe044e78688a7a1d7f385bc84` |
| `fep8.raw`, a small second disk with the emulator's drivers for Genera | made with the tools of xl1200-emu from its own Lisp sources | `7615a549a9339bccaa0fe7313eca723b5b98d616b7c9becc8c7113d9aca2f28a` |

## The patch

- **Picture**: IFB1 to `KH_SHM_PATH`, 1024x846, clean pixels, only the rows that changed. The machine draws 1152x880; the rest is
  its black border.
- **Keys and pointer**: `mamectl/1` on `KH_CTL_SOCK`. The pointer is absolute: the emulator's own VME card (`--vme-ivpv`) and Genera's
  driver for it. The same driver tells the emulator when Lisp has nothing to do, so that it can rest.
- **Restore**: `SAVEST` and `LOADST <name>` in `KH_STATE_DIR`. The state of the VME bus controller was missing from the emulator's
  snapshots; without it the restored pointer was dead.
- **Sound**: 48 kHz s16le stereo to `KH_AUDIO_FIFO`.
- **Lamps**: the verb `LAMPS`, looked at ten times a second. `fault`, `run`, `u1` and `u0` are the four bits that the FEP and Lisp
  write to the processor board; `rcv`, `cd` and `xmt` are packets on the Ethernet; `12v` and `scsi` show a supply and stay lit.
- **Builds with SDL 3.2**, which Debian 13 has.
- **Its core library is loaded in place.** The emulator copies it to the temporary directory first, to be able to reload it, and
  `kh-emu-run` lets nothing run from there.

## Keys

`streamhost/stations/symbolics/symbolics.keymap`. F1 to F12 are Select, Function, Network, Local, Resume, Abort, Suspend, Help,
Complete, End, Clear Input and Refresh. Alt is Meta, the Windows key or Command is Super, the right Ctrl is Hyper, Menu is
Symbol. Backspace is Rubout, Page Down is Scroll. A Symbolics keyboard has no arrows: they send c-B, c-F, c-P and c-N, which move
in the editor and in the Listener. `[ ] { } \ |` work as on a US keyboard, though they are on other keys of the real one.

The drawn keyboard (`spa/src/museum/board/symbolicsBoard.ts`) is the real one, with all 88 keys where they are and the signs
that are on them. Its ids are the names of the keys in the hall's model.

## The disk

Made on a copy of `boot0.vhd` with the files in `scripts/build-guests/tiles/symbolics-genera`:

1. `site.lisp`, evaluated once: the address, the resolver, the printer, and the files that the FEP reads at boot.
2. `museum.lisp`, compiled to `XL1200:>lispm>museum.ibin`. **These are the museum's additions, not Symbolics software**: the guide page
   (*Show Museum Guide*), the text browser (*Show Web Page*) on top of the CL-HTTP client in this world, *Run Display
   Hack*, which starts Genera's own demos by name, and advice that makes the resolver ask for records of class IN.
3. `lispm-init.lisp`, the init file of the user `Lisp-Machine`: loads the emulator's driver and the additions.

`scsi commit 0` on the emulator's `--debug-sock` writes the changes to the image. Macsyma and the NS chip tools ask for a licence
password at their start and are left alone. Genera's calendar runs 28 years behind (`--rtc-y2k-shift`), on the same weekday.

**Run Display Hack ends a demo when its Listener is selected again.** A demo runs in the Listener's own process. Before
28 December 2026 *Select L* hid the demo and left it waiting (*Output Hold* in the status line), and the Listener took no
key but c-Abort; Life, Munching Squares, Worm and Crock all did this. The command typed by hand failed as well (*Cannot
coerce ... into a string*), because its argument was compared with older input that was no string.

## The checkpoint

`XL1200_COLD=1` in the launcher's environment starts the machine at the prompt of the FEP. Type `Hello`, then `Boot`, and in Genera `Login
Lisp-Machine`: 40 s in all. Type `Show Museum Guide`, park the pointer, send `SAVEST golden` and move `emu/golden.snap` to the assets'
`state/`. The checkpoint holds the memory and what was written to the disk, so it belongs to one disk image and one Ethernet address. It
does not name the binary or its architecture: one taken on arm64 loads in the x86-64 build.

Every visitor's clock starts at the moment of the checkpoint, 28 December 1998.

## Measured on the development Mac, 2026-12-28

| | |
|---|---|
| `LOADST golden` | 77 to 88 ms (arm64), 159 ms (x86-64, itself emulated) |
| idle, at the Listener | 6 to 9 % of a core |
| pause of 15 s with SIGSTOP | goes on as before |
| every line of the guide page | opens; End leaves the demos |

## Measured on labhost, 2026-12-28

A clone in a sandbox, by the branch's own launcher, held to one core at nice 19, with the shipped daemon on a port of its own beside it.

| | |
|---|---|
| start to the first picture | 0.8 to 1 s |
| `LOADST golden` | 210 to 244 ms |
| idle, at the Listener | 24 % of a core, 81 MB of memory; stopped when nobody watches |
| pointer, letters, `[ ] { } \ |` through the daemon | right on the picture |
| lamps, 8 s | idle: `run` lit, `u0` blinks twice a second, `u1`, `fault` and the network dark. While a page is fetched `u1`, `rcv` and `xmt` flicker |
| web page, manual, print | work ([`STATION-symbolics.md`](../lab/retronet/STATION-symbolics.md)) |

Shipped binaries: `ivory-xl1200` `5f2ec3a9289f90e6e37182180dd4d60dde92a4801c5b7c3437db009f16eeb728`,
`libivory_core.so` `2376cd4735b2d42c16659b19ab59e7763e6cd5b3178489fdcedebcac7a4bbd12`; `golden.snap`
`03e121011d4747cad8f0f88c7b3f5b1e016181f7f64c0841feebf6f0edd5c3c4`.

In a browser on 28 December 2026: the picture, the pointer to the pixel, the beep, the lamps, Restore, and the drawn keyboard.
`(read-char)` in the Listener named each of its 65 keys that make a character, alone and with Shift, then the modifiers of
both sides. Caps Lock and Mode Lock stay down until the next press, as on the real keyboard. A tap of Local or Repeat shows nothing.
