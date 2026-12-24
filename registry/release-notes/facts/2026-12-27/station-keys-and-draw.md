# Commodore keys, and !Draw on RISC OS (2026-12-24)

- RUN/STOP + RESTORE works on the Commodore 64, VIC-20 and C128. Hold Esc and
  press Page Up, or press STOP+RESTORE on the phone keyboard. The screen clears
  and BASIC comes back. It had never worked in the gallery: RESTORE waited for
  RUN/STOP to come up.
- The Plus/4 has a RUN/STOP key: End. Before, no key stopped a program.
- !Draw on RISC OS 3.11 draws. The emulator had skipped floating point
  instructions, which RISC OS handles in software. Two fixes to MAME's ARM core.
- Found because every command in the paper guides was tried on a copy.
