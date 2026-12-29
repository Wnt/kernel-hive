# jaz1gb: sources

Iomega Jaz 1 GB, external SCSI drive (model V1000S), 1996.

| What | From | Certainty |
|---|---|---|
| Size 128 x 207 x 37 mm | two 4K video frames of the front and one of the rear, cameras solved together; scale from the contact pitch of the 50-way sockets (1.27 mm) | SCALED, joint error 4 pixels of 1920 |
| Front: slot, button, lamps, marks | line drawing in Iomega's user's guide (EN149803, page 2), 1.7795 points a millimetre; outlines of the marks traced from the same drawing | MEASURED |
| Lid, window, ribs, rests, seams | video frames | SCALED |
| Rear panel | video frames; meaning of the parts from the user's guide, page 3 | SCALED |
| ID 4 | factory setting in the user's guide | FACT |
| Green lamp | power, lit also while the drive sleeps (user's guide) | FACT |
| Amber lamp | data: flashes while the drive is busy (user's guide) | FACT |
| Off colour of the lamps, lit colours | video frames | SEEN |
| Cartridge | video frames; how far it comes out (45 mm) | ESTIMATE |
| Flap behind the slot, seen when the drive is empty | left out: the cartridge fills the slot | |
| Supply on the floor, SCSI lead, ways of the leads | no picture | ESTIMATE |

The label of the underside is left out: its print holds a serial number and an address.
The lead goes to the lower socket and to the SCSI socket of tdz2000; the place of the drive in the station is STATION in jaz1gb_rear.py.

## Lamps and parts

`lamp_power` green, power. `lamp_drive` amber, real traffic of this drive's disk. `button_eject` works `tray_cartridge`, which moves 45 mm.
