# Copland D11E4 (`copland`)

Apple's unfinished successor to System 7, the test release for programmers of June 1996, on a Power Macintosh 9500 at 1152x870 in 256 colours. Slot 161, UDP 54161, TCG.

## Emulator

`/opt/qemu-museum-17`: the branch `copland` of [cat7/qemu-oldworld-rom](https://github.com/cat7/qemu-oldworld-rom) at `970be806`, with the patches in `streamhost/qemu-patches/copland-cat7/`. The checkpoint loads in this build only.

| Patch | What it is for |
|---|---|
| 0001 | a running guest survives `savevm` and `loadvm`: time base, Cuda, ADB, DMA and the graphics card are saved; the palette no longer comes back in the wrong colours |
| 0002 | the absolute pointer, clicks shorter than the guest's poll, the fast display poll |
| 0003 | the graphics card reports only what changed; before, every poll sent the whole picture |
| 0004 | a reset keeps the translated code of memory pages that it did not change |
| 0005 | Restart and Shut Down in the guest bring the checkpoint back |

Build: `scripts/provision/build-museum-qemu.sh` does not apply. Configure QEMU for `ppc-softmmu` with the D-Bus display and `--disable-aaruformat`, in a Debian 13 container.

Patch 0004 does what `keep-tbs=on` does in the branch `museum`. That option must not be used for ppc there, because that branch flushes translations when the byte order changes. This branch has no such state.

## Disk

| File in `assets/copland/` | Bytes | SHA-256 |
|---|---|---|
| `copland-base.qcow2`, with the checkpoint | 180 879 360 | `8bacabb4e27d9ac68bba4fa01a0be3f6c17292d7c2f2c477f02719f5078b3aac` |
| `pm9500.rom` | 4 194 304 | `098b588dbe12fdfa3d388636e431ccae69cd1c6e984801267b9b2602babbfd22` |
| `ati_mach_gt.rom` | 65 536 | `82f6dc3562f69e55138a50c0f0cd93da9ca1f658006453320801c90ebb10119c` |
| `nvram.bin` | 8 192 | `410a4feacbe9a88f946aed9ad7548b43be781efe78e64718ac0f32641b5bd12d` |

Not in the repo and not ours to pass on. `stations/copland/disk.qcow2` is a copy of the first. The disk is the one of the public Copland demo that runs in a browser (pagetable.com), changed in three steps:

1. `coplandpatch.py` of cat7's branch, nine corrections to the system's libraries.
2. Nine programs taken off that cannot run on D11E4.
3. `scripts/build-guests/copland/patch_kernelcore.py`, our own:

| Patch | Fault | What it does now |
|---|---|---|
| `nub`, `nubcfg` | any crash stopped the whole machine, which then waited for a debugger on a second Mac | the crashed program is closed |
| `syserror` | a fatal error in a program printed "not yet implemented" and went round for ever | the same, and the Finder stays usable |
| `idle` | an idle machine counted as fast as it could | it sleeps: 4 % of a core instead of 99 % |
| `appfork` | SimpleText and Eric's Solitaire opened once and never again: the system took their file for itself alone and did not give it back | the file is shared |

## Checkpoint

Cold boot, the folder Applications open, then every program and menu used once, everything closed, and a menu opened last. A checkpoint taken from an unused desktop made the visitor's first menu take 5 s.

**A new checkpoint has new pointer addresses.** Copland draws the pointer from a pair of 16.16 numbers in RAM, and the place changes with every cold boot. `scripts/build-guests/copland/findptr.py` finds the pair and its copy from four dumps of memory. Put them in the launcher (`addr`, `watch`) and in `pointerRamAddress`. With wrong ones `kh-ramabs` refuses to write.

The checkpoint was saved with QEMU's own network card in the machine and does not load without it, so the launcher keeps the card and closes its network (`-nic user,restrict=on`).

The clock says October 1996.

## Things to know

* No sound, no network and no command line in this release.
* A menu that is left in the same instant as the button is released stays open until the next click. That is Copland.
* Gerbils! shows its credits until the mouse button is held on its picture. Its menus open only after that.
* The menu Spaz stands where Special does in a finished system.
