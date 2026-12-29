# bebox on the retronet: web and print

The BeBox with BeOS 1.1d7. Parents: [`GATEWAY.md`](GATEWAY.md), [`WEB-PROXY.md`](WEB-PROXY.md).

## Allocation

| | |
|---|---|
| retronet address | `10.99.0.3`, **static**, no gateway that answers; DNS `10.99.0.2` |
| MAC | real value box-local in gitignored `registry/local.env` as `RN_BEBOX_MAC`; the committed launcher and `rn-tapnet.sh` carry the placeholder. The golden holds the real one |
| tap / bridge | `beboxrn0` on `vmbr-rn`, made by `streamhost/stations/bebox/rn-tapnet.sh up`, which the launcher runs on every start |
| guard chain | `BEBOXRN-IN`: ESTABLISHED,RELATED RETURN, everything the guest opens toward labhost DROP |
| NIC | an NE2000 on ISA, `0x300`, IRQ 5 |
| joined | 2026-12-29 |

## Web

Orb, patched to ask for whole addresses ([`docs/guests/bebox.md`](../../guests/bebox.md)). It opens `http://www.be.com`, Be's own front page of August 1996.

* The red links under the picture work. **The dock in the picture does not**: it is a server-side image map, `homedock.map`, which nobody archived, and Orb says *Could not process query (-9)*.
* Orb draws no tables: what stood side by side comes one after the other, or on top of a picture.
* BeOS puts `retro.net` after every name it looks up. The gateway answers `www.be.com.retro.net` as it answers any name.

## Messenger

None for this release.

## Print

Writer sends PostScript to the raw port 9100 of `10.99.0.50`, `HP Color LaserJet M477 (hpm477)`. BeOS 1.1d7 has no printing of its own. A page came out of the printer on 2026-12-29, about a minute after *Print*.
