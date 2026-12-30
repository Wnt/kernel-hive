# Apple Xserve (Early 2008, A1246) with every option, on an Xserve RAID: sources

The server is the one of `xserve/sources.md`, whose table holds for everything that is not named here. The Xserve RAID is a model of its own:
`xserve_raid/sources.md`. Apple sold both together for six weeks, from 8 January to 19 February 2008.

MEASURED = stated by the maker or a standard. SCALED = read off a scale drawing or a squared-up photo. ESTIMATE = judged by eye.

- TO = Apple, Xserve Technology Overview, January 2008.
- LS = LSI, product brief of the LSI7104EP, LSI7204EP and LSI7404EP, with a photo of the card; and the user's guide of the family.
- CT = Apple's compatibility table, which names the LSI7204EP.
- D3 = Apple, specification of the aluminium Cinema Displays of 20, 23 and 30 inches (support article 112528).

Photos and guides served for comparison only. All artwork is drawn; nothing of theirs is in the repository.

| Item | What is modelled | Source | Status |
|---|---|---|---|
| Configuration | two quad-core processors, eight FB-DIMMs (32 GB), three drive modules, two power supplies of 750 W, Fibre Channel card | TO: list of options | stated |
| Second power supply | the same unit again, 72.7 mm beside the first | TO; pitch of the bays from the rear view of the User's Guide | SCALED |
| Fibre Channel card | LSI7204EP, 167.6 x 68.9 mm, two SFP cages, black cooler, contacts for eight lanes | LS, CT | size MEASURED, parts SCALED; small print left out, solder side and tracks ESTIMATE |
| Its place | expansion slot 1, parts down, behind a bracket of full height | LS (bracket); PCI Express (side) | slot ESTIMATE; both slots would take it |
| Its lamps | one light pipe beside each port, green | LS | places SCALED; colour ESTIMATE |
| Fibre Channel leads | copper, SFP plugs at both ends, one to each controller of the RAID | guide of the RAID | form of the plugs and route ESTIMATE |
| Display | 23-inch aluminium Cinema HD Display A1082, 536 x 450 x 187 mm, 1920 x 1200 dots. TO: the built-in port drives displays up to 23 inches, so not the 30-inch one | TO, D3 | sizes MEASURED; panel, stand and hinge after the 20-inch one ESTIMATE |
| Mains leads | black, end at the rear edge of the desk | IEC 60320 | standard size; route ESTIMATE |

Lamps besides those of `xserve/sources.md`: `supply_1` on the second power supply, `fc_0_ready` and `fc_1_ready` on the card.
