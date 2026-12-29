# palmpc: the PalmPilot's PC

Windows 95 OSR2.5 with PalmPilot Desktop 2.1 and HotSync Manager 2.0.1 (1997), at the far end of the
HotSync cradle of station `palmos`. The cable, the joint reset and the visitor's steps are in
[palmos.md](palmos.md#hotsync-the-cradle-and-its-pc). In the hall it is a Compaq Deskpro 2000.

## Device set

`streamhost/stations/palmpc/qemu-streamhost.sh`: the machine of `win95` (KVM, 256 MB, `pentium,-apic`,
`acpi=off`, `-vga std`, SB16) with three differences.

| | |
|---|---|
| COM1 | `com1.sock`, the cradle's cable. HotSync Manager holds it |
| COM2 | `com2.sock`, the pointer: `C:\WARPCOM.EXE COM2` (`streamhost/guest-agents/win9x/warpcom.c`). Buttons are PS/2 |
| Network | none, `-nic none`: PalmPilot Desktop needs none. So there is no exec and no UI agent either |

A click may follow a move by 10 ms and still land on it (8 of 8; at 5 ms, 6 of 8);
`SH_WARPD_BUTTON_DELAY_MS` is 40.

## The checkpoint

800x600, 16 bits. PalmPilot Desktop is maximized on its Memo page with the two memos it comes with, user
"Museum Visitor". Five expenses have come from the PalmPilot, and HotSync Manager waits beside the clock. The date is 1 January 1997, the PalmPilot's
own, so that "today" is one day on both.

It is one half of a pair: make both new together, right after a sync, and load both
together. `palmpc-golden.qcow2` holds the disk and the checkpoint `golden`, about 620 MB.

## How it was made

`scripts/build-guests/tiles/palmpc.sh` makes the disk and the CD; then, in Windows:

1. Add New Hardware, "No", Ports, Communications Port, twice: COM1 at 03F8, IRQ 4, and COM2 at 02F8, IRQ 3.
   COM2 gets its name at the next start.
2. Install PalmPilot Desktop, COM1, user "Museum Visitor". Tools, Options: start in Memo Pad.
3. Copy `WARPCOM.EXE` to `C:\` and start it from the registry's `Run` key. Not from `load=` in
   `WIN.INI`: that takes each word for a program, and complains that it cannot find `COM2`.
4. Take away what needs a network: ICQ, Internet Explorer, Outlook, online services, the printer,
   Network Neighborhood, the network agents.
5. 800x600.
6. Exit HotSync Manager and PalmPilot Desktop, and install the upgrade to 2.1 (next section).
7. Put the disk on DMA: `IDEDMADrive0`, as on `win95` ([WEB-STATION-win95.md](../lab/retronet/WEB-STATION-win95.md#the-disk-runs-on-dma)).
   It counts from the next cold start. Without it Expense takes 20 seconds to open, with it 2.
8. Shut down, and start cold without the network card and with `-rtc base=1997-01-01T17:00:00`, which sets
   the date. The checkpoint keeps it when the launcher, with `base=localtime`, loads it.
9. Write the expenses on the PalmPilot, sync, `savevm golden`, and take the PalmPilot's savestate in the same minute.

## Expense and Excel 97

The Expense button starts Excel with `C:\PILOT\USRXPENS.XLA`, which makes a claim form of the expenses that came
with the last HotSync. **PalmPilot Desktop 2.0 cannot do it with Excel 97**: "Compile error in hidden module:
mExpenseDialogCode". Its own `README.TXT` says that Excel 97 is not supported. 3Com's *PalmPilot Desktop 2.1
Upgrade* of 23 October 1997 mends it, and takes HotSync Manager to 2.0.1:

- `ppilot21.exe`, 1 929 971 bytes, SHA-256 `9e9c3aa059c55874029ab7bf750966ea0f66ca12c2244dbcea9edac4c105ce5f`, a zip.
  It is on O'Reilly's CD "PalmPilot: The Ultimate Guide" (1998), archive.org item
  `Palmpilot_The_Ultimate_Guide_1998_OReilly`, `Everything CD/Software/3comPalm/Desktop21/`. The copies of 3Com's own
  pages in the Wayback Machine have the description, not the file.
- `SETUP.EXE` needs 2.0 installed first. Its last question, about the README, once took the N key and not the pointer.
- It brings Palm OS 2.0.4 as well, for the Install Tool. The PalmPilot does not have it: its savestate is Palm OS 2.0.

In Excel, "Always ask before opening workbooks with macros" is off, so nobody is asked about macros, and the
Assistant's welcome has been answered. There is no printer, so Print says "There are no printers installed".

**A cold start can stop at an empty teal desktop**: Explorer waits. Ctrl+Alt+Del and then Esc set it
going both times it happened ([win9x.md](win9x.md)). The checkpoint does not go through a cold start.
