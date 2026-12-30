# Compaq AlphaServer GS320: sources

Photos, manuals and films are in the shared reference folder `muut/kuvat/gs320/` and `videot/` (local only, never in this repository). They were looked at and measured; no picture is used as a texture.
Site guide = Compaq, "AlphaServer GS80/160/320 Site Preparation". User's guide, installation guide, service manual = Compaq's guides of the same names. QuickSpecs = Compaq's GS80/160/320 QuickSpecs.
Technical summary = Compaq, "AlphaServer GS Series Technical Summary". Films = two short films by Compaq of the GS320 and the GS160, 320 x 240 pixels. GS80 photos = a dealer's and an owner's photos of a GS80, the small model:
its cabinet has the same doors, control panel, PCI box and power units as the GS320's power cabinet, and its drawers take the same processor, memory, directory, clock and power system manager modules.
MEASURED = a figure given by the maker or a standard. SCALED = read from a photo or drawing whose scale was solved. ESTIMATE = neither.

**No sharp photo of a whole GS320 was found.** Its shape comes from the maker's drawings, its looks from the maker's films and from the GS80 photos.

## The machine shown

- A fully configured Model 32: two system cabinets with four system boxes, eight quad building blocks of four processors and four memory modules, the hierarchical switch, and the power cabinet with twelve 48 volt supplies, two PCI boxes and a storage shelf with six disks
  (technical summary, note 2 of the heat table). Expander cabinets were an option on top of that and are left out.
- **The station runs an AlphaServer ES40**, a smaller machine of the same family that runs the same Tru64 UNIX. The page says so.
- Monitor, keyboard and mouse are units of their own, placed by `with`: `table_es40`, `mon_mv540`, `gs320_set`. They are the stand-ins of the ES40's place. Compaq's own console for the GS320 was a Deskpro PC joined by a terminal server;
  the PCI box has keyboard and mouse sockets and takes a graphics card, so a monitor on the machine itself was possible too (user's guide, 2.5).

## Outside

| Item | What is modelled | Source | Grade |
|---|---|---|---|
| Width, depth, height | 2000 x 1000 x 1700 mm, doors included | site guide; technical summary | MEASURED |
| Widths of the cabinets | doors 600, 800, 600 mm; the frames of the two system cabinets meet 100 mm beside the joint of the doors | site guide figures 1-7 and 2-2 (front and plan) | SCALED |
| Order of the cabinets | power cabinet at the right, seen from the front | site guide; both films | SCALED |
| Bow of the front doors, depth of frame and doors | 21 mm bow, doors 29 mm deep at the corners, rear doors 48 mm | site guide, plan | SCALED |
| Heights of the bands, louvres and joints | `gs320_shape.BANDS`, openings 50 mm apart | GS80 photos on the 1700 mm height, checked against the GS320's front view | SCALED |
| Crescent openings, floor and slit | `gs320_shape.louvres` | GS80 photos | shape SCALED, depth ESTIMATE |
| Two plain panels in the upper half of the middle door, red COMPAQ in its top band | `gs320_doors.front` | film of the GS320 | SCALED |
| Folds in the silver bands, latches, machine's name | the same as on the GS80; the name reads GS320 | GS80 photos; the film is too coarse to show the name | folds SCALED, name ESTIMATE |
| Which side the doors turn | left door at the left, the other two at the right | film of the GS320 | SCALED, angles ESTIMATE |
| Lip behind the gap between the left and the middle door | black sheet | the films show no light there | ESTIMATE |
| Inside of the front doors, rear doors | black perforated sheet; plain frame with perforated sheet | film; view through the rear door in a GS80 photo | SCALED, cross bar of the rear door ESTIMATE |
| Roof | perforated windows | site guide, plan | places SCALED, look ESTIMATE |
| Feet and castors | `gs320_body.feet` | site guide front view | SCALED, castors ESTIMATE |
| Colours | slate blue, silver, black, zinc | GS80 photos, by eye | ESTIMATE, a few steps either way |

## Control panel

| Item | Source | Grade |
|---|---|---|
| Dark lens, three lamps, display, key switch, flap over three push buttons | user's guide figure 2-20; GS80 photos | SCALED |
| Meaning of lamps and switch | user's guide 2.6 | MEASURED |
| Colours of the lit lamps and display | - | ESTIMATE |
| Table of the signs on the frame above the power cabinet | GS80 photo, set in our own type | SCALED |

## Behind the doors

| Item | Source | Grade |
|---|---|---|
| Places of system boxes, blowers, supplies, PCI boxes, AC boxes, front | site guide figure 1-7 | SCALED |
| Order of shelf and PCI boxes from the top | QuickSpecs rear view; the site guide's front view has the shelf between the two PCI boxes' places | SCALED, one of two arrangements |
| Colours of the four system boxes | green, blue, brown, orange (service manual 4.4) | MEASURED order, places SCALED |
| Two boxes upright, two upside down | service manual figure 4-1 | SCALED |
| Cover plates with a window for the riser cards | film; QuickSpecs rear view | SCALED, screws and tabs ESTIMATE |
| Hierarchical switch and its air duct | service manual figure 4-17; QuickSpecs rear view | SCALED |
| Cables in the system cabinets | user's guide rear figure | ends SCALED, routes ESTIMATE |
| Front of the PCI box, of the 48 volt supplies and of the AC box | GS80 photos | SCALED |
| Storage shelf: one supply, six disks, interface module | technical summary for the number; GS80 photo for the carriers | SCALED, order of the carriers ESTIMATE |
| Rear of the power cabinet | QuickSpecs rear view; GS80 rear photo for the PCI box | SCALED, small parts ESTIMATE |

## Inside

| Item | Source | Grade |
|---|---|---|
| Order of the modules, front and rear, and which side their levers are | service manual figures 3-5 and 3-6 | SCALED |
| Panel, levers, arrows, coloured marks, labels | GS80 photos | SCALED |
| Processor, memory, directory, clock splitter and power system manager modules | GS80 photos of both sides of each | SCALED; board 238 x 214 mm |
| Main and auxiliary power and global port modules | only their panels; no photo of their boards | panels SCALED |
| Backplane | GS80 photo; film | SCALED, places of the round sinks ESTIMATE |
| Memory sticks | 133 mm long, as the standard has it; count from the photos | MEASURED length |
| Tracks and small parts of all boards | made up; no part or serial number is printed | ESTIMATE |
| Bodies of the supplies, disks and boxes behind their fronts | - | ESTIMATE |
| Order of the steps | service manual chapters 4 and 5; the switch leaves before the rear plates, because it stands before them | SCALED; distances are ours |

## Left out

Global port cables and clock cables to the switch, the inside of the switch and of the blowers, the network and disk cables, stickers with serial numbers, and the warning texts.
