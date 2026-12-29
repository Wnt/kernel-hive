# xserve2008 guest

An Apple Xserve (Early 2008) with Mac OS X Server 10.5 Leopard (9A581), the Intel half of the retail disc, on QEMU q35 under KVM.
The Xserve G4 with the same print studio is [xserve](xserve.md).

- Slot / UDP: `162` / `54162`
- Machine: `pc-q35-11.0,vmport=off`, `isa-applesmc`, Penryn, **one processor**, 2048 MB, 1680x1050
- Start: Chameleon 2.1 (r2069) on the disk, unchanged kernel; `/Extra/smbios.plist` names the machine `Xserve2,1`
- Input: `usb-kbd`, `usb-tablet`, absolute, corrected by the daemon as on `xserve`
- Network: an `rtl8139` on the retronet; web, iChat and printing, and what may pass: [`STATION-xserve2008.md`](../lab/retronet/STATION-xserve2008.md)
- Sound: none
- Reset: `loadvm golden`; checkpoint in `disk.qcow2`
- Binary: `/opt/qemu-museum-9`
- Account: `guest/xserve2008`; visitors need no password

## What the machine needs

- `lenient-msrs=on`: the kernel reads processor registers that KVM does not know.
- `isa-applesmc` with Apple's line, or the drivers do not start.
- **One processor.** With two, 10.5.0 panics on a busy host: `pmap_flush_tlbs() timeout: cpu 0 failing to respond to interrupts`. The kernel gives
  the other processor a moment to answer, and the host may not run it in that moment. Seen twice, once at the login window and once after five minutes.
- Not an Intel card: the link of `e1000` and its kin stays "inactive" in 10.5.0, whatever the slot.

## Two driver changes (`tiles/xserve2008-net/drivers.sh`)

- `AppleIntelCPUPowerManagement.kext` is taken out. It waits in a loop where the machine should halt: 97 per cent of a core at rest with it.
- `AppleRTL8139Ethernet` polls the card by its own timer and loses that timer's interrupt; then the card is deaf for up to 128 s. One
  conditional jump made unconditional, and it uses the card's receive interrupt.

## The disk

Installed by hand from the retail DVD in the Standard configuration, without the network; nothing is copied from the G4. **The disk is licensed
software and is private to the box.** The station folder is `0700` and the disk `0600`, both root's. Never copy it to a sandbox, a media store
or another station.

The scripts in `scripts/build-guests/tiles/xserve2008-net/` do the rest, as root in the guest, in this order: `drivers.sh`, `directory.sh`,
`people.sh`, `rights.sh`, `setup.sh`, `filter.sh build`, and last `lock.sh`, which closes every way in and powers off.
By hand: Workgroup Manager's limits of `operator` (the four people; passwords, preferences, info), iChat's account, Safari's bookmark
*This Server*, and for the group Workgroup *Allow anyone to view these services*.

The server administration module has the same local change as on the G4. A disk built anew needs it before it is opened to visitors: see
`LOCAL-CHANGES.md`, `server-module.sh` and `keychain.py` in the station folder.

Riverside Print Studio is that of the G4: four people, the groups design, office, pressroom and workgroup, and `operator`, who may administer AFP, SMB and
iChat, watch iCal, Open Directory and Web, and edit the four people. `sudo`, `su` and the setuid bit of ARDAgent are off.
**Never sign a program in as the administrator in a checkpoint.** Tried from the checkpoint: Workgroup Manager refuses the operator a new password for the
administrator.

**Joining an overlay with its base:** `qemu-img convert` while the machine is off and before the checkpoint is taken.

## The wiki

`http://server.riverside.private/` leads to the wiki of the group Workgroup. Anyone may read it, the group may write. The operator gives a person a password in
Workgroup Manager, and that person signs in at the pencil. This does not work on the G4, where group wikis are off.

## Speed

On labhost, 2026-12-29, from the click to the last change of the picture. The G4's figures are from [its page](xserve.md).

| | xserve2008 | xserve (G4) |
|---|---|---|
| Server Admin, first start, signed in | 2 s | |
| Workgroup Manager, a person | under 0.5 s | 30 to 60 s |
| Workgroup Manager, the list of groups | under 0.5 s | about 2 min |
| Workgroup Manager, a group | under 0.5 s | about 8 min |
| Safari, start with a page | 1 s | 30 s and more |
| Restore in a new process | 1.5 s | 5 to 7.5 s |
| At rest | 13 % of a core | 45 % |
| Memory on the host | 780 MB | 675 MB |

## Known

- Server Admin says "1.7 GHz (unknown)" for the processor, though the machine names a Xeon.
- New User in Workgroup Manager is refused to the operator.
- The guest clock stands still while the station is paused.
