# olo on the retronet — web (as built)

**Status: web plane proven in the wave sandbox on the final device set,
2026-12-21; landing pending.** Olo Browser (Ladybird engine) renders the
AltaVista-styled `http://search.retronet/`; the golden is `olo.qcow2` snapshot
`golden` (restore-proven); the station has no ICQ plane.

Parents: [`WEB-PLANE-PLAN.md`](WEB-PLANE-PLAN.md) (the web plane and the
addressing ledger), [`ICQ-CLIENTS.md`](ICQ-CLIENTS.md) (which IM client this era
can run, and how to drive it), [`GATEWAY.md`](GATEWAY.md) (the server).

## Allocation — written by `wave.sh alloc`, not by hand

| | |
|---|---|
| retronet address | `10.99.0.51`, **dhcp** |
| MAC | fleet scheme `52:54:00:52:4e:<last IP octet>`. Real value box-local in gitignored `registry/local.env` as `RN_OLO_MAC`; the committed launcher and `rn-tapnet.sh` carry the scrubbed placeholder `02:00:00:00:00:33` and read the one line at boot. **It lives in the golden's device vmstate, so changing it needs a cold re-bake** |
| tap / bridge | `olorn0` on `vmbr-rn`, persistent, created + guarded by `streamhost/stations/olo/rn-tapnet.sh up` from the launcher on every start |
| guard chain | `OLORN-IN` — ESTABLISHED,RELATED RETURN, everything the guest opens toward labhost DROP, hooked into `INPUT` on both the guest IP and the guest MAC |
| ICQ | none — web plane only (no period IM client) |
| joined | 2026-12-21 |

The address is reserved in `RETRONET_DHCP_RESERVATIONS` **whether or not the
guest speaks DHCP** — that file is the plane's uniqueness ledger, and a static
station missing from it is an address the next agent will hand to somebody else.

## The device set

| | |
|---|---|
| NIC (retronet) | `-netdev tap,id=rn0,ifname=olorn0,script=no,downscript=no -device virtio-net-pci,netdev=rn0,mac="$RN_OLO_MAC"` — a DMA-capable paravirtual card; the guest is a 2026 Linux, so no era NIC applies |
| NIC (exec) | `e1000e` on slirp with **`restrict=on`**, carrying only the sshd hostfwd `127.0.0.1:5928` (no x11warp here; the pointer is usb-tablet). `restrict=on` is containment: without it slirp hands the guest a default route via 10.0.2.2. The two models differ so NetworkManager keyfiles match by driver (`virtio_net` / `e1000e`) |
| Guest interface | `enp0s6` (retronet, virtio-net) and `enp0s7` (slirp, e1000e), measured in the guest |
| Guest IP | DHCP from the retronet gateway (10.99.0.51), through the NetworkManager keyfile `retronet` (`/etc/NetworkManager/system-connections/retronet.nmconnection`: match `driver=virtio_net`, `never-default=true`, IPv6 off). The `slirp` keyfile matches `driver=e1000e` with `never-default` and `ignore-auto-dns` |
| DNS | 10.99.0.2, from DHCP, on `enp0s6` only (`resolvectl dns`) |
| Default route | **none** (containment Lock 1): `ip route` shows the two on-link routes only |

**Everything above is one device set, and the golden is one combination with
it.** Adding this NIC invalidates `loadvm` on the old golden, so the golden is
re-baked by a COLD boot on the final launcher — including `restrict=on`, which
is a backend option rather than a device but is still baked with the exact args.

## Web plane

Browser: **Olo Browser** (Ladybird engine), HTTP/1.1 with a `Host:` header, so
it uses the `:80` origin directly: no proxy, the retronet is seamless.
`curl http://search.retronet/` from the guest returns 200, including after a
restore.

Proof frame (bring-up evidence dated 2026-12-21; sandbox path removed at
teardown): `/data/vms/sandbox/olo/proof/web-plane-search-retronet.png` — the
AltaVista-styled `http://search.retronet/` rendered in the guest on the FINAL
device set. The lasting frame is the golden baseline,
`spa/public/posters/olo/desktop.webp`, which shows the same page in Olo Browser.

## ICQ plane

**None.** Olo has no period IM client; the station is web-plane only
(`registry/stations/olo.json` `retronet.planes` is `["web"]`). It needs no
roster flip and no `seed_contacts.py` pass.

## Containment — measured from inside the guest

Measured in the guest on the final device set (2026-12-21).

| From the guest | Expected | Measured |
|---|---|---|
| addresses | `enp0s6` retronet, `enp0s7` slirp | `enp0s6` 10.99.0.51/24 (DHCP), `enp0s7` 10.0.2.15/24 |
| fetch `http://search.retronet/` | the corpus | 200 |
| `ping 1.1.1.1` | no route / unreachable | `Network is unreachable` |
| connect `10.99.0.1:8443` (the gallery) | **BLOCKED** by `OLORN-IN` | timed out (dropped) |
| connect `10.99.0.1:22` (labhost sshd) | **BLOCKED** | timed out |
| default routes in the table | **0** | **0** (`ip route`: the two on-link routes only) |

The gateway ping and the `10.99.0.2:5190` OSCAR rows are not recorded: the
station has no IM plane, and the web fetch above proves the gateway CT answers.

Host `ping` toward the guest is NOT a check — containment means labhost-initiated
traffic is exactly the traffic that is allowed.

## The golden

`olo.qcow2`, snapshot `golden`, baked 2026-12-21T16:15:53Z on the final launcher
(both NICs, `restrict=on`): VM_SIZE 1.5 GiB, VM_CLOCK `0000:10:37.316`. Restore
proof on a FRESH emulator process under the production launcher args: QEMU was
killed after typing `echo dirty-scene`, the launcher restarted with
`-loadvm golden -S`, and the `screendump` before `cont` is byte-identical
(`cmp`) to the baseline taken before `savevm`. After restore the guest's sshd
answers on `127.0.0.1:5928` and the retronet fetch returns 200. Full facts:
[`../OLO-WAVE.md`](../OLO-WAVE.md), [`../../guests/olo.md`](../../guests/olo.md).
The shipped golden was baked on the final device set; the earlier bring-up bake
(3.86 GiB vmstate) was superseded, not kept as a rollback.

## Landing

1. `rn-verify.sh olo` on the box (tap UP on vmbr-rn, unit active, the tap named
   in the launcher/env, the reservation rendered in CT 951, MAC on the fdb).
2. No IM plane, so no roster flip and no `seed_contacts.py` pass.
3. Re-home every claim (tap, chain, rnip, slot/port/vmid) from the wave session
   to the station session.

## Open

1. `rn-verify.sh olo` and the DHCP reservation in CT 951 are checked at landing,
   not before; closed by `rn-verify.sh olo` passing on the live station.
2. The guest clock is not disciplined (no NTP route) and resumes from the
   golden's instant after every reset.
