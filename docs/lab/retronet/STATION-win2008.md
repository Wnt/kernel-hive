# win2008 on the retronet: print

Windows Server 2008 for Itanium. Parents: [`GATEWAY.md`](GATEWAY.md).

## Allocation

| | |
|---|---|
| retronet address | `10.99.0.5`, **static**, no gateway; DNS `10.99.0.2` |
| MAC | real value box-local in gitignored `registry/local.env` as `RN_WIN2008_MAC`; the committed launcher and `rn-tapnet.sh` carry the placeholder `02:00:00:00:00:05`. The golden holds the real one |
| tap / bridge | `win2008rn0` on `vmbr-rn`, made by `streamhost/stations/win2008/rn-tapnet.sh up`, which the launcher runs on every start |
| guard chain | `WIN2008RN-IN`: ESTABLISHED,RELATED RETURN, everything the guest opens toward labhost DROP |
| NIC | e1000, built into the machine |
| joined | 2026-12-29 |

## Web and messenger

None. Internet Explorer 7 and ICQ 2001b were on the disk for a day and were taken off on 29 December 2026 because they were too slow: [`docs/guests/win2008.md`](../../guests/win2008.md). The ICQ account `15900` is still on the gateway, unused.

## Print

`HP Color LaserJet M477 (hpm477)`, the default printer, raw port 9100 of `10.99.0.50`, with the *HP Color LaserJet 4700 PS* driver that comes with Windows for Itanium. Two pages from Notepad came out of the museum's printer, 2026-12-29.
