# craystation guest

One of the two terminals of the museum's Cray X-MP: the operator station of COS. The other is
[`crayconsole`](crayconsole.md). The machine, its start, sleep, reset, printer, licence and traps are in
[`docs/lab/CRAY-MACHINE.md`](../lab/CRAY-MACHINE.md).

- Slot / UDP / display: `152` / `54152` / `:152`
- What runs here: Xvfb 1024x768, one xterm of 80x25 (white on black, as the Ampex Dialogue 80), and
  `cray-term.pl`, in a systemd-nspawn container without a network. The only door out is the
  console's unix socket.
- Input: keys over XTEST; no pointer.
- Reset: relaunch; COS is up again in about 40 s, on screen.
- Builder: `scripts/build-guests/tiles/craystation.sh`
- Credentials: none; the operator's `LOGON` takes no password.
