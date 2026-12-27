# TRS-80 Model III (`trs80m3`)

Tandy Radio Shack, 1980: Z80 at 2.03 MHz, 48 KB, two disk drives. Host-native **sdl2trs** (the SDL2 branch
of SDLTRS, BSD 2-clause) at commit `dc27c824`, with our patch
`streamhost/sdl2trs-patches/0001-kiosk-native-outputs.patch`. No QEMU, no X server, no network.
Slot 252, UDP 54252. **Hidden** (`listing.state`): it streams at `/os/trs80m3` and is in no list.

## Reproduce

```
SDL2TRS_BUILD=<scratch> SDL2TRS_DEST=<assets> scripts/build-guests/emulators/build-sdl2trs.sh
TRS80_STAGING=<scratch> TRS80_ASSETS=<assets> SDL2TRS_SRC=<scratch>/sdl2trs scripts/build-guests/tiles/trs80m3.sh
```

The live assets are `/data/vms/streamhost/assets/trs80m3`: `bin/sdl2trs` and `media/` with the ROM and two diskettes,
1.2 MB in all. The shipped binary was built in a Debian 13 amd64 container (needs glibc 2.34 and `libsdl2-2.0-0`;
SHA-256 `80d1c8f39be7717d18ecddc907371635ade53e2e7d449ec88307c5344181a013`).

| File | From | SHA-256 | May we pass it on? |
|---|---|---|---|
| `model3.rom`, 14 336 bytes | github.com/lkesteloot/trs80, `packages/trs80-emulator/roms` | `beeb3741175a8b8706cc384d5b2534ebf32e383662864054e5a0ce4d861a43bb` | No: Tandy and Microsoft. ROMs A and B are MAME's; C is MAME's revision B but for two memory-mapped bytes |
| `ld3-531.zip`, LDOS 5.3.1 | tim-mann.org/trs80 | `9d2fe0cc4e8d5f32fbbafa422e0df6fffbb9e9e837efc6fdb45a0a476f84651b` | Yes, with the notice in the zip's comment |
| `Cornsoft.zip` | the same | `60ff7a7c603b6cb9b930ea95bb2b703ab78326b3a28867585fbeeb9b13632c2e` | Yes, as above. `FROGGER.CMD` is left out: its title screen names SEGA |
| `Lance.zip` | the same | `4d4d18eea77460876fc0fd7f65d1afcb459979e9270a09abfe5048f115f84bd1` | Yes, as above |
| `led.zip`, the LED editor | the same | `61aacef9cd6c72c584de7764fd5cc9fc4daa4c17ce8ce0bf407e4245c2734c94` | Listed under the same permission; no notice in the zip |

None of it is in the repo. The shipped diskettes, which carry the date of the day they were made:
`trs80m3-boot.dsk` `70226ef36d9521059e8fed39695219fd1781f054e45ed4e520f36d4499b1be07`, `trs80m3-games.dmk` `49100c9aec5baa768e1abb809ed722b0e72c2ca5762409ea21d2f58913ca67dd`.

## The scene

A cold start, about 3 s, ends in `MENU/BAS`, our menu in English. LDOS lies in drive 0 (the lower one, lamp `fd0`), the programs
in drive 1 (`fd1`). Choice 14 opens LED on an empty `NOTE/TXT`: LED needs the type-ahead driver, which can be installed only at command
level, so by a JCL job, and it refuses to start during a job; `EDIT/CMD` ends the job and starts it. The driver
is not installed for good because Dancing Demon falls back to the menu with it.

Reset is a relaunch: both diskettes are fresh copies at each start. F10 presses the orange reset button, which
keeps what the visitor wrote.

## Picture, keys, lamps, sound

* **Picture:** IFB1 shared memory (`SH_CAPTURE=shm`), 1024x768.
* **Keys:** the patch speaks `vicectl/1`, so the daemon's `vicesock` backend and its shared table of keysyms drive it. Characters go in as
  characters: `"` is Shift 2 on a US keyboard and Shift 2 on this one, `@` its own key here, and both arrive right. Esc is
  BREAK; Ctrl, Home and Delete are CLEAR; F5 is `@`, F6 is Shift 0 (lower case on and off), F10 is reset. A key that is not
  in the list in `trs_ctl.c` is refused.
* **Lamps:** the verb `LAMPS`; a lamp is lit while its drive is selected and the motor runs.
* **Sound:** the cassette port, 48 kHz s16le stereo into the FIFO.

## Safety

SDLTRS has menus with a file selector (right mouse button, F7, Alt keys) and instructions (ED 28 to 3F) by which a
program in the machine opens files of the host; its own option `-emtsafe` still lets it read them. With
`SDLTRS_KIOSK=1`, which the launcher always sets, SDL input of every kind is dropped, those instructions and ED F6
(leave the emulator) do nothing, the serial port of the host is not opened, and at most 200 error lines are written.
There is no window to click in either, the printer is off, and `kh-emu-run` leaves the emulator nothing of the host to
read.

Proven on 26 December 2026 with this patch under a real X server, each action with and without the kiosk mode: right click, F7, F8, F9, F11,
Print Screen, Alt M and Alt D open a menu or change the picture without it and do nothing with it. A program that opens a host file by ED 30 and
reads it by ED 32 gets its text without the kiosk mode and nothing with it.

## Paper guide

`spa/src/museum/manuals/trs80m3.json`. Every step in it was tried on a copy of the machine on 26 December 2026.
Two things found then: the adventure and the checkers take capitals only, and Android Nim reads the keyboard
only between two movements, so a key must be held for about a second.
