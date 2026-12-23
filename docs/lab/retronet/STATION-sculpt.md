# sculpt on the retronet — web (as built)

**Status: LIVE on the web plane.** Falkon renders `http://search.retronet/` in the
guest, also after a restore. No chat client exists for Genode. The as-built facts,
containment checks and checkpoint are in [`../../guests/sculpt.md`](../../guests/sculpt.md);
of this page only the allocation below is authoritative.

Parents: [`WEB-PLANE-PLAN.md`](WEB-PLANE-PLAN.md) (the web plane and the
addressing ledger), [`ICQ-CLIENTS.md`](ICQ-CLIENTS.md) (which IM client this era
can run, and how to drive it), [`GATEWAY.md`](GATEWAY.md) (the server).

## Allocation — written by `wave.sh alloc`, not by hand

| | |
|---|---|
| retronet address | `10.99.0.38`, **dhcp** |
| MAC | fleet scheme `52:54:00:52:4e:<last IP octet>`. Real value box-local in gitignored `registry/local.env` as `RN_SCULPT_MAC`; the committed launcher and `rn-tapnet.sh` carry the scrubbed placeholder `02:00:00:00:00:26` and read the one line at boot. **It lives in the golden's device vmstate, so changing it needs a cold re-bake** |
| tap / bridge | `sculptrn0` on `vmbr-rn`, persistent, created + guarded by `streamhost/stations/sculpt/rn-tapnet.sh up` from the launcher on every start |
| guard chain | `SCULPTRN-IN` — ESTABLISHED,RELATED RETURN, everything the guest opens toward labhost DROP, hooked into `INPUT` on both the guest IP and the guest MAC |
| ICQ | UIN `19000`, nickname `sculpt`, password in `registry/local.env` as `RETRONET_ICQ_SCULPT_PASS` |
| joined | 2026-09-09 |

The address is reserved in `RETRONET_DHCP_RESERVATIONS` **whether or not the
guest speaks DHCP** — that file is the plane's uniqueness ledger, and a static
station missing from it is an address the next agent will hand to somebody else.
