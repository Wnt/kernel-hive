# The VAX, ITS and Multics are back in seconds after a restore (2026-12-28)

- 4.3BSD on the VAX-11/780, ITS on the PDP-10 and Multics now restore the way IBM MVS 3.8j does: a
  second machine waits, already started, and takes the first one's place in about two seconds. It
  used to take from 20 seconds to over a minute.
- The VAX now rests when nobody types: it uses a tenth of the processor time it did.
- IBM MVS 3.8j no longer logs its visitor off after an hour of rest: it once greeted people with a
  logon screen in place of its menu.
