# indyr4400 on the retronet: the web, without giving the emulator a network

Netscape on the SGI Indy R4400 opens the museum's offline web. The guest has a static
address, no default route, and no ICQ client.

Parents: [`WEB-PLANE-PLAN.md`](WEB-PLANE-PLAN.md), [`GATEWAY.md`](GATEWAY.md). The station:
[`../../guests/indyr4400.md`](../../guests/indyr4400.md). The same IRIX in another
emulator: [`WEB-STATION-irix.md`](WEB-STATION-irix.md).

## Allocation

| | |
|---|---|
| retronet address | `10.99.0.46/24`, **static**; reserved in `RETRONET_DHCP_RESERVATIONS` as the plane's ledger |
| MAC | real value box-local in gitignored `registry/local.env` as `RN_INDYR4400_MAC`; `rn-tapnet.sh` carries the placeholder `02:00:00:00:00:2e`. It must keep **SGI's OUI**: with the fleet's prefix IRIX finds no `ec0` and says "Cannot access primary interface. Using standalone network mode." |
| tap / bridge | `indyr4400rn0` on `vmbr-rn`, made and guarded by `streamhost/stations/indyr4400/rn-tapnet.sh up` from the launcher on every start |
| guard chain | `INDYR4400RN-IN`, hooked into `INPUT` on the guest's IP and MAC |
| joined | 2026-12-23 |

`wave.sh alloc` hands out the highest address plus one, which is now `.52`. That is the
first of the walk-in cells' reserved `.52`-`.100`; this station took a free one below.

## The wire

Iris runs in an nspawn container with `--private-network`: only `lo`, no `CAP_NET_RAW`, no
`/dev/net/tun`. That stays. Iris can put its Ethernet on a unix socket (`backend =
"stream:unix:PATH"`, QEMU's `-netdev stream` framing), so the stock binary needs no
change:

```
IRIX ec0 -> SEEQ 80C03 in Iris -> run/net.sock -> rn-wire.py (host) -> tap indyr4400rn0 -> vmbr-rn
```

`rn-wire.py` opens the tap as root, then becomes the container's unprivileged uid. It drops
frames whose source is not the station's MAC, so a guest cannot step around the guard chain
by changing its address, and drops frames for an Iris that is paused.

`IRIS_NET=retronet` in `station.env` turns it on; `off` unplugs the port. Iris's own NAT
gateway, its default, is never used. A cold boot of the bare disk asset also runs unplugged:
that install has an older address.

## In the guest

`scripts/build-guests/irix/iris-golden/retronet-bake.sh` writes all of it: the address in
`/etc/hosts`, a /24 mask, no `static-route.options`, `routed` and `timed` off,
`nameserver 10.99.0.2`, and two bookmarks. The home page stays the machine's own
`http://localhost/`.

## Containment, measured from inside the guest (2026-12-23, on the clone)

| From the guest | Result |
|---|---|
| `ping 10.99.0.2`, `ping hamsterdance.com` | replies, both from the gateway |
| `GET http://www.sgi.com/` | 28 KB, under a second |
| `ping 10.99.0.1`; TCP `:22` and `:8443` there (labhost) | 100% loss; timeout |
| `1.1.1.1`, the LAN gateway, labhost's LAN address | Network is unreachable |
| the same after root adds a default route via `10.99.0.1` | timeout |
| default routes in the table | 0 |

Other guests on the bridge can reach this one, and its telnetd has a passwordless root, as
on `irix`.

## The golden

The MAC is in the NVRAM and in the running kernel, so it took a cold boot:

1. Restore the old golden on a clone, run the bake script as root, `shutdown -y -g0 -i0`.
2. Wait for "Okay to power off", stop Iris, copy `work/disk.raw.overlay{,.dirty}`.
3. Start the launcher with `IRIS_STATE= IRIS_SEED=<that directory>`: a cold boot from the
   overlay, with a blank NVRAM that Iris fills with the station's MAC.
4. As root: `cd /var/sgi_apache; httpd-outbox/sbin/apachectl start`. Log out.
5. Log in as `demos`, `SAVEST golden`, restore it in a fresh process, swap `state/` in.

Rollback: [`../../guests/indyr4400.md`](../../guests/indyr4400.md), "The desktop's local
pages". The golden and `IRIS_NET` go back together.
