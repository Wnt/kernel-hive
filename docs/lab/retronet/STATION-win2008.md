# win2008 on the retronet: web, messenger and print

Windows Server 2008 for Itanium. Parents: [`GATEWAY.md`](GATEWAY.md), [`ICQ-STATION-win2000.md`](ICQ-STATION-win2000.md).

## Allocation

| | |
|---|---|
| retronet address | `10.99.0.5`, **static**, no gateway; DNS `10.99.0.2` |
| MAC | real value box-local in gitignored `registry/local.env` as `RN_WIN2008_MAC`; the committed launcher and `rn-tapnet.sh` carry the placeholder `02:00:00:00:00:05`. The golden holds the real one |
| tap / bridge | `win2008rn0` on `vmbr-rn`, made by `streamhost/stations/win2008/rn-tapnet.sh up`, which the launcher runs on every start |
| guard chain | `WIN2008RN-IN`: ESTABLISHED,RELATED RETURN, everything the guest opens toward labhost DROP |
| NIC | e1000, built into the machine |
| messenger | ICQ 2001b, UIN `15900`, OSCAR, TCP 5190 |
| joined | 2026-12-29 |

## Web

Internet Explorer 7 opens `http://search.retronet/`. Enhanced Security Configuration and the phishing filter are off. With the first one off, Internet Explorer opens its own warning page at each start until `IEHardenIENoWarn` = 1 is under `HKCU\Software\Microsoft\Windows\CurrentVersion\Internet Settings\ZoneMap`.

## Messenger

ICQ 2001b build 3659, installed from a CD image, an x86 program that Windows translates. *Launch ICQ on startup* is on and HiveBot is on the server's list. How to save the checkpoint so that it signs on quickly: [`docs/guests/win2008.md`](../../guests/win2008.md).

## Print

`HP Color LaserJet M477 (hpm477)`, the default printer, raw port 9100 of `10.99.0.50`, with the *HP Color LaserJet 4700 PS* driver that comes with Windows for Itanium. A page from Notepad arrived as PostScript at the test bench's printer.
