# Compaq ProLiant DL380 (`proliant380`)

Windows 2000 Server SP4 as a domain controller, `ALDDC01` of `aldermoor.local`, with the invented company Aldermoor
Instruments in Active Directory: 67 people in eight departments, groups, 36 computer accounts and an empty folder, Visitors.
Slot 253, UDP 54253. **Hidden** (`listing.state`): it streams at `/os/proliant380` and is in no list.

QEMU emulates a generic PC (i440FX, Pentium III, 512 MB, IDE, Cirrus 5446, rtl8139), **not** the DL380: no Smart Array, no
ATI Rage, no Remote Insight. The poster says so.

## Source

| File | From | SHA-256 |
|---|---|---|
| `2003-08_X09-76804_X09-64523_ZRMSSEL_EN.7z`, 449 058 304 bytes | archive.org, item `X09-76804` | `b7b3473f57ca372c86459ea3efb6d98008abf081bdc13eac01f76b7eaebeee4e` |
| the ISO made of its raw image | `tiles/proliant380.sh` | `73bca3a1da6fad9940900f9ff87586c56af963b4611cfbb1658cc8c7a9a71cb5` |

A volume licence disc: Setup asked for no product key. The licence is the operator's matter. Nothing of it is in the repo.
Recipe: `scripts/build-guests/tiles/proliant380.sh`, with `assets/proliant380/`; the header says what is by hand.

## Network: none, on purpose

A domain controller runs a DNS server and wants to be asked. This one has QEMU's own network with `restrict=on`: no tap, no bridge,
no way to the retronet or the internet, and `kh-emu-run` leaves it only a loopback on labhost. The card must stay, because
without a link Windows takes the address away and Active Directory loses its DNS. DHCP Server is not installed.

Signing in from the station `win2000` would need both machines on one bridge, DNS for `aldermoor.local`, a computer account,
clocks less than five minutes apart and a new checkpoint of `win2000`. Not done.

## Clock

`-rtc base=2001-03-16T10:00:00,clock=vm`. The clock is part of the checkpoint and stands still while the station is paused, so the
directory, the Kerberos tickets and the clock always agree. Do not change it to `base=localtime`: Windows would then jump by decades and passwords and tickets expire.
