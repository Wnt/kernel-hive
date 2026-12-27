# symbolics on the retronet: web and print

Genera 8.3 opens the museum's offline web in its Listener and prints on the queue `hpm477`. Both were tried on
labhost, from a clone in a sandbox, on 28 December 2026.

Parents: [`WEB-PLANE-PLAN.md`](WEB-PLANE-PLAN.md), [`GATEWAY.md`](GATEWAY.md). The station: [`../../guests/symbolics.md`](../../guests/symbolics.md).

## Allocation

| | |
|---|---|
| address | `10.99.0.219/24`, **static**, set by the FEP's `Set Network Address`. No default route. Resolver `10.99.0.2` |
| MAC | real value box-local in `registry/local.env` as `RN_SYMBOLICS_MAC`, with a Symbolics prefix; the repo has the placeholder `02:00:00:00:00:db`. It is in the checkpoint, so it must be the one the checkpoint was taken with |
| tap / bridge | `symbolicsrn0`. The launcher makes it with `kh-emu-netns` in the network namespace `symbolics-rn`, then `streamhost/stations/symbolics/rn-tapnet.sh up` puts it on `vmbr-rn` behind its guard, on every start |
| guard chain | `SYMBOLICSRN-IN` |
| peers | nft bridge table `rn_symbolics`: only `10.99.0.2` (gateway) and `10.99.0.50` (printer), in both directions |
| ICQ | none: no client for Genera was found |

A visitor has the whole system in hand here, as on the real machine. That opens nothing: the port on the bridge passes frames only to and
from the gateway and the printer.

## In the guest

`scripts/build-guests/tiles/symbolics-genera/site.lisp` writes it all. Three things cost time:

- Genera's resolver asks for records of class ANY, and the retronet's name server answers class IN only. `museum.lisp` advises
  `neti:domain-query`.
- The service of the name server is `DOMAIN UDP DOMAIN-SIMPLE`, and the root server's address is an attribute of the site, not of the host.
- The world carries a copy of the namespace with a timestamp. A changes file that starts later makes Genera read the objects again
  at boot; otherwise the new ones are ignored.

`http:show-url` of CL-HTTP sends a `Host:` header with a name and uses the seamless `:80` door. *Show Web Page* lays its answer out in the
Listener, with every link clickable. Pictures are shown as their description.

The printer is a `LASERWRITER-2` on a spooler of type `UNIX-LPD`: *Hardcopy File* sends PostScript.

## Tried on labhost, 2026-12-28

| What | Result |
|---|---|
| www.yahoo.com by a click on the guide page | drawn with its links |
| *Hardcopy File* `XL1200:>lispm>museum.lisp` | "has been sent to Museum LaserJet"; the page came out of `hpm477` with its text and heading right |
| isolation, frames sent from the station's own port | `10.99.0.2:80` and `10.99.0.50:515` open; `10.99.0.1` 22 and 8443, labhost's LAN address, the router, `1.1.1.1` and `10.99.0.46` silent |

On the development Mac's bench also www.sgi.com, links by mouse, and pages after a restore.
