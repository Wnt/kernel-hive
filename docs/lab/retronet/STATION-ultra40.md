# ultra40 on the retronet — web + icq (as built)

**Status: live since 29 December 2026.** Mozilla opens the museum's web, Gaim 1.5.0 signs in as UIN 16000 and HiveBot answers, StarOffice prints
on `hpm477`. `rn-verify.sh ultra40` is OK on the live station, and Gaim signed in there by itself.

Parents: [`WEB-PLANE-PLAN.md`](WEB-PLANE-PLAN.md) (the web plane and the
addressing ledger), [`ICQ-CLIENTS.md`](ICQ-CLIENTS.md) (which IM client this era
can run, and how to drive it), [`GATEWAY.md`](GATEWAY.md) (the server).

## Allocation — written by `wave.sh alloc`, not by hand

| | |
|---|---|
| retronet address | `10.99.0.6`, **static** |
| MAC | fleet scheme `52:54:00:52:4e:<last IP octet>`. Real value box-local in gitignored `registry/local.env` as `RN_ULTRA40_MAC`; the committed launcher and `rn-tapnet.sh` carry the scrubbed placeholder `02:00:00:00:00:06` and read the one line at boot. **It lives in the golden's device vmstate, so changing it needs a cold re-bake** |
| tap / bridge | `ultra40rn0` on `vmbr-rn`, persistent, created + guarded by `streamhost/stations/ultra40/rn-tapnet.sh up` from the launcher on every start |
| guard chain | `ULTRA40RN-IN` — ESTABLISHED,RELATED RETURN, everything the guest opens toward labhost DROP, hooked into `INPUT` on both the guest IP and the guest MAC |
| ICQ | UIN `16000`, nickname `ultra40`, password in `registry/local.env` as `RETRONET_ICQ_ULTRA40_PASS` |
| joined | 2026-12-29 |

The address is reserved in `RETRONET_DHCP_RESERVATIONS` **whether or not the
guest speaks DHCP** — that file is the plane's uniqueness ledger, and a static
station missing from it is an address the next agent will hand to somebody else.

## The device set

| | |
|---|---|
| NIC (retronet) | `-device e1000,netdev=rn0,mac="$RN_ULTRA40_MAC",bus=pci.0,addr=0x3` on the tap; Solaris drives it with its own `e1000g` |
| NIC (pointer) | none, the pointer is `gallery-hid-pci` |
| Guest interface | `e1000g0` |
| Guest IP | `/etc/hostname.e1000g0`, `/etc/inet/hosts`, `/etc/inet/ipnodes`; mask in `/etc/inet/netmasks` |
| DNS | `/etc/resolv.conf` → `10.99.0.2` |
| Default route | **none over the tap** (containment Lock 1). `netstat -rn` in the guest shows none |

The guest is set up by [`ultra40-retronet.sh`](../../../scripts/retronet/guest/ultra40-retronet.sh), the sibling of the Ultra 45's.

## Web, messenger and printing

- **Web:** Mozilla 1.7, the `:80` origin. *Museum Web* on its toolbar opens `http://search.retronet/`.
- **Messenger:** Gaim 1.5.0 from Sun's own desktop with its `autorecon.so`. HiveBot comes from the server's list. It sends a sign of life every 60 s, and the
  checkpoint is taken shortly before one: after a restore, with the old connection closed on the server, it noticed after 10 s and was signed in after 18 s.
- **Printing:** LP with `netstandard` to `10.99.0.50:9100`. A page from StarOffice came out of `hpm477` with the sender `10.99.0.6`.
- **Exec channel:** `labctl exec ultra40`, port 7788, from `10.99.0.1` alone. A script of 50 KB sent over it in one call stalled; pieces of 3 KB went through. The cause
  was not looked for.

## Containment — measured from inside the guest

| From the guest | Expected | Measured |
|---|---|---|
| `ping 10.99.0.2` (gateway CT) | replies | alive |
| fetch `http://search.retronet/` | the corpus | the search page and its pages |
| connect `10.99.0.2:5190` (OSCAR) | open | open |
| connect `10.99.0.1:8443` (the gallery) | **BLOCKED** by `ULTRA40RN-IN` | timed out; `:443` too |
| connect `10.99.0.1:22` (labhost sshd) | **BLOCKED** | timed out |
| `ping 1.1.1.1` | no route / unreachable | unreachable |
| default routes in the table | **0** | 0 |
| connect `10.99.0.206:7788` (the Ultra 45) | **BLOCKED** | timed out |

Host `ping` toward the guest is NOT a check — containment means labhost-initiated
traffic is exactly the traffic that is allowed.

From labhost, only ping and port 7788 answer: 21, 22, 111 and 6000 are closed by Solaris' IP Filter.

## The golden

[`docs/guests/ultra40.md`](../../guests/ultra40.md) has the path, the hashes and how to take it.

## Landing

1. `rn-verify.sh ultra40` on the box (tap UP on vmbr-rn, unit active, the tap named
   in the launcher/env, the reservation rendered in CT 951, MAC on the fdb).
2. Flip `onboarded` to `true` in `scripts/retronet/icq/roster.json` **only** with
   a signed-in frame, then the coordinator's one fleet-wide
   `seed_contacts.py ssi --apply`.
3. Re-home every claim (tap, chain, rnip, slot/port/vmid) from the wave session
   to the station session.

## Open

- The fleet-wide `seed_contacts.py ssi --apply` has not been run for this station: the other machines do not have it on their lists yet.
