# palmpc on the retronet: printing

The PalmPilot's PC, Windows 95. It is here for one thing: to print on `hpm477`. It has no browser and no messenger.

Parents: [`WEB-PLANE-PLAN.md`](WEB-PLANE-PLAN.md), [`GATEWAY.md`](GATEWAY.md). The PC itself: [`palmpc.md`](../../guests/palmpc.md).

## Allocation

| | |
|---|---|
| retronet address | `10.99.0.7`, **DHCP** reservation, no default route |
| MAC | real value box-local in gitignored `registry/local.env` as `RN_PALMPC_MAC`; the committed launcher and `rn-tapnet.sh` carry the placeholder `02:00:00:00:00:07`. The golden holds the real one |
| tap / bridge | `palmpcrn0` on `vmbr-rn`, made by `streamhost/stations/palmpc/rn-tapnet.sh up`, which the launcher runs on every start |
| guard | chain `PALMPCRN-IN`: ESTABLISHED,RELATED RETURN, everything the guest opens toward labhost DROP. The bridge table `rn_palmpc` leaves it the gateway and the printer, no other station |
| NIC | `pcnet`, the card of `win95`, whose disk this one was made from: Windows found it at the first start and asked nothing |
| joined | 2026-12-29 |

## Printing

RAW 9100 to `10.99.0.50`, driver "HP DeskJet 1200C/PS". How it is installed: [`palmpc.md`](../../guests/palmpc.md#the-printer).

Printed on a clone and then on the station, with the printer naming `10.99.0.7` as the sender: Excel's claim form, the same after the checkpoint was loaded
again, and the two memos from PalmPilot Desktop.
