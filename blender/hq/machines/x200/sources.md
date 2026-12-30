# Lenovo ThinkPad X200: what each part is based on

Unit followed: a US-keyboard X200 with finger-print reader and no camera (photo set "olx1"), completed from other
X200 units where it does not show a part. Still frames are named by their file in the photo packet. Photos are kept
outside the repository and were only measured from; none is a texture.

* MEASURED: a published figure. SCALED: read off a photo squared up on a known length (19.05 mm key pitch, the
  25.0 mm between the VGA jack nuts, the 295 x 210 mm outline, the 261.1 x 163.2 mm picture). ESTIMATE: judged by eye.
* Data sheet: <https://www.mysoft.hu/docs/LENOVO/ThinkPad_X200.pdf>, the same figures in
  <https://www.manualslib.com/manual/436315/Lenovo-74542nu.html?page=3>. Lenovo's own Hardware Maintenance Manual
  could not be fetched from here.

## Photos from Wikimedia Commons

Compared side by side with renders of the closed and the open model. Only looked at: not in the repository, not in a texture.
Author and licence are on each page; they were not in the list the photos came with and are not repeated here.

* WK: <https://commons.wikimedia.org/wiki/File:ThinkPad_X200_keyboard.jpg>, keyboard, buttons, reader, hinge; US keys
* WI: <https://commons.wikimedia.org/wiki/File:ThinkPad_X200_internals.jpg>, insides from above, keyboard and palm rest off
* WC: <https://commons.wikimedia.org/wiki/File:Lenovo_65W_20V_AC_adapter_%28FRU_42T5283%29_for_ThinkPad_laptops.jpg>, the mains adapter from straight above
* WL: <https://commons.wikimedia.org/wiki/File:Lenovo_Thinkpad_x200_with_Libreboot.jpg>, front; UK keys, other firmware
* WD: <https://commons.wikimedia.org/wiki/File:Libreboot_on_an_x200_with_docking_station..jpg>, on its docking station
* W0: <https://commons.wikimedia.org/wiki/File:ThinkPad_X200_%280%29.jpg>, front
* W1: <https://commons.wikimedia.org/wiki/File:ThinkPad_X200_%281%29.jpg>, front, with the adapter
* W2: <https://commons.wikimedia.org/wiki/File:ThinkPad_X200_%282%29.jpg>, has the swivel hinge of the X200 Tablet: not used
* WT: <https://commons.wikimedia.org/wiki/File:ThinkPad_X200_with_ThinkLight.jpg>, lamp lit
* WP1: <https://commons.wikimedia.org/wiki/File:ThinkPad_X230_and_x200_%288729880509%29.jpg>, right-hand side; the X200 is the front one
* WP2: <https://commons.wikimedia.org/wiki/File:ThinkPad_X230_and_x200_%288731001536%29.jpg>, lids; the X200 is the upper one
* W3: <https://commons.wikimedia.org/wiki/File:Thinkpad_X100e_vs._X30_vs._X200.jpg>, the X200 is the right-hand one

Kept as on the unit followed, though these photos differ: finger-print reader, no camera, US keys, no stickers (Intel, Windows and Linux
stickers on others), no docking station, the maker's own firmware.

## Choices

* Station picture: `openbsd/desktop.webp` (1920 x 1200, 16:10, the panel's shape). `ninefront/desktop.webp` is
  1280 x 720 (16:9) and would have been distorted.
* Finger-print reader: YES, as on the unit followed. Camera: NO; the blank panel over the picture is the real one.
* TrackPoint with three buttons, no touchpad. The unit followed has lost its middle button; it is taken from two others.
* Not shown on purpose: serial numbers, product key sheet, bar-code values, the owners' stickers.
* Lid open at 110 degrees (still `avattu-kyljesta`, SCALED within about 5 degrees).

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Outline | 295 x 210 mm with the 6-cell pack | data sheet | MEASURED |
| Thickness, shut | 20.7 mm front to 35.3 mm rear with the feet | data sheet; split between lid (about 10.5) and case scaled from side stills | MEASURED / SCALED |
| Picture | 12.1 in, 16:10: 261.1 x 163.2 mm | data sheet, computed | MEASURED |
| Key pitch | 19.05 mm; F row, arrows and cut keys narrower | `nappaimisto-irti-viisto`, olx1-1 | SCALED |
| Cap shape, dish, height over the deck | long front apron; the two corners towards the user much rounder than the rear ones; 0.35 mm over the deck | same, WK | outline SCALED, dish and height ESTIMATE |
| Legends, US layout, blue Fn symbols | 89 keys; letters 4.4 mm high, figures 4.1 mm, number-pad figures 2.6 mm, words 2.4 to 2.6 mm | WK squared up on the key field, WL; olx1-1, `nappaimisto-suoraan` | SCALED (drawn; typeface is a stand-in) |
| Button panel: mute, volume, ThinkVantage, power | places and sizes | `nappaimisto-irti-viisto` | SCALED |
| TrackPoint cap | 8.7 mm across, at the G-H-B corner | same | SCALED, height ESTIMATE |
| TrackPoint buttons | 60 x 19 mm block, red strips 1.2 mm wide close to the front edge, 7 dots | WK, `nappaimisto-ja-kammentuki` | SCALED |
| Finger-print reader | 14 x 5.6 mm, thin gilt rim, gilt contact strips along both long sides, dark amber sensor; finger track with sloping sides, triangle, round dimple 12 mm behind it | WK, olx1-1, olx1-5 | SCALED, depths ESTIMATE |
| Finger scoops before the arrow keys | three, 18.5 mm apart, up to 4.8 mm deep into the deck | olx1-5, `avattu-kyljesta` | SCALED |
| Front edge of the palm rest | rounded nose, about 7 mm deep | olx1-1, `avattu-kyljesta` | radius ESTIMATE |
| Case surface | matt rubber paint, roughness 0.74; the display frame is as dark as the palm rest | W0, WL, olx1-4 | by eye |
| Display surface | matt (roughness 0.55) | olx1-4, `x200-kilpi-ja-merkkivalot`: soft reflections only | ESTIMATE |
| Palm-rest badge | 26 mm, about 38 degrees | olx1-1 | SCALED |
| Lid badge | 26 mm, about 37 degrees, red dot on the i | olx1-3, `thinkpad-kansi` | SCALED |
| ThinkPad lettering | drawn stroke by stroke | `lenovo-ja-thinkpad-kansi`, `thinkpad-kansi` | SCALED |
| lenovo lettering | outline traced point by point from a square-on charger label | tori-49579224 | SCALED |
| lenovo on the lid | 40 mm, dark on dark | olx1-3 | SCALED |
| lenovo and X200 on the lower bar | 20 mm, 4 mm high | `x200-kilpi-ja-merkkivalot`, olx1-4 | SCALED |
| Status lights | ten symbols, unlit: see Lamps | same, olx1-4, olx1-5 | SCALED |
| Rear light window in the lid | 25 x 7 mm, three symbols | olx1-3 | SCALED |
| Speaker grilles | two slanted fields, 44 slots each | olx1-4 | SCALED field, slot count ESTIMATE |
| UltraConnect mark | moulded, 22 mm | olx1-4 | SCALED |
| ThinkLight, latch hooks, rubber stops, microphone slits | places | olx1-4, olx1-1 | SCALED, depth ESTIMATE |
| Latch hooks | flat stem out of the lip, foot turned to the right, bright metal on the upper edge; 6.6 mm long, the most that fits the shut case | olx1-4 | shape SCALED, length ESTIMATE |
| Windows key | one waving flag leaning right, 5.8 x 3.9 mm, thin gaps | `nappaimisto-ja-kammentuki`, olx1-5 | SCALED |
| Space bar magnifier with a plus, outlined speaker symbols | | olx1-5, `nappaimisto-ja-kammentuki` | SCALED |
| Hinge covers | 8.6 and 7.6 mm wide, metal; small bright plate on the ledge outside the right-hand one | olx1-1, olx1-3, `takareuna-sarana` | SCALED, plate ESTIMATE |
| Hinge axis | 4.5 mm in from the rear edge, 5.6 mm over the rim | from the covers' shape | ESTIMATE |
| Left: power inlet, yellow ring | at 96.5 mm behind the middle | `vasen-kylki-viisto` | SCALED |
| Left: fan grille | 4 x 2 openings and a low third row, copper fins | `vasen-kylki-vga-usb-verkko` | SCALED, fin pitch ESTIMATE |
| Left: USB, VGA (15 holes), Ethernet, USB | in this order to the front | same | SCALED |
| Left: ExpressCard slot with dummy, eject button (grey), radio switch: ribbed slider 11 mm, lime-green field 2.4 mm | | same, `vasen-kylki-kytkin`, `x200-osat/kylki-vasen-thinkwiki.jpg` | SCALED |
| Right: USB, headphones (blue), microphone (red), modem | from the front; thin colour rings round 4.7 mm holes; the modem opening is in the case itself, 10.8 x 10.5 mm with two steps to the latch and a thin bright shield | `oikea-kylki-usb-aani-modeemi`; sizes `x200-osat/kylki-oikea-thinkwiki.jpg` squared up on the USB socket | SCALED |
| Right: disk cover, lock slot | bare slot without a frame, a trace of its steel deep inside | `oikea-kylki-kokonaan`, `levyluukku-kyljessa` | SCALED |
| Front: lid release and card slot | places | `pohja-akku-irti`, `x200-x200s-mainos-etureuna` | SCALED place, shape ESTIMATE, PENDING a photo from the front |
| Front slope: air slots | two rows of seven, 5.8 x 1.1 mm at 7.6 mm, 4 mm under the palm-rest seam, closed pockets | `pohja-akku-irti` | SCALED, depth ESTIMATE |
| Front slope: two recesses with a slit across | 10.2 mm wide, 105.5 and 203.4 mm from the right-hand side | `pohja-akku-irti` | SCALED, depth ESTIMATE |
| Rear: pack, hinge screws, rear foot | | `takareuna-akku-ja-saranat` | SCALED |
| Battery | 6 cells, two round-backed rows, 208 mm long | `akku-salvat-ja-liitinpuoli`, `pohja-akku-paikallaan` | SCALED |
| Battery bay plates and contacts | four plates, two green boards | `pohja-akku-irti` | SCALED, simplified |
| Underside slots, black screws, drains, feet, dock connector | | `pohja-akku-irti`, `pohja-suoraan` | SCALED |
| Underside label texts | main lines readable in the still | `pohja-lahelta`, `pohja-akku-irti` | wording read; smallest lines ESTIMATE |
| Type label | "TYPE 7458", no serial number, meaningless bars | `pohja-akku-irti` | SCALED |
| Memory cover | 90 x 83 mm, two screws | `pohja-akku-irti`, `muistiluukku-auki` | SCALED |
| Charger | Lenovo 65 W, 20 V, FRU 42T5283, P/N 92P1154 | WC; the same kind beside an X200 in W1, `laturi-kytkettyna` | identity read |
| Charger body | 108 x 46 x 29 mm, corner cut off beside the bar strip, four round pips | WC; no published size found | proportions SCALED, scale and height ESTIMATE |
| Charger label | 38.5 x 89.5 mm, head at the cord: headings, marks, bar strip, white warning field; serial number and date left out, Korean lines left out (no such letters in the fonts used) | WC | SCALED, wording read |
| Charger cord relief | slanting root, then a slotted sleeve lying along the end; the cord leaves sideways | WC | SCALED, thickness ESTIMATE |
| Round plug and ferrite | 13.5 mm and 14.4 x 29 mm | `laturi-kytkettyna` | SCALED |
| Mains plug at the adapter | flat block 23.5 mm wide, taper, relief with five slots | WC | SCALED, thickness ESTIMATE |
| Mains lead with Schuko plug | | tori-49579224 | shape seen, size ESTIMATE |
| Inside of the closed model | empty room; the cooler's fins behind the grille are `fill_` parts | | the real parts are in "Inside" below |

## Lamps

Code: `live.py`. All stand dark. HMM is the table "Status indicators" of Lenovo's Hardware Maintenance Manual (43Y6632, page 57 on manualowl.com, page 79 on
manualslib.com), known here from the text that a search engine shows, not from the page. Each lamp is cut out in the shape of its symbol.

| Lamp | Place, left to right on the bar | Meaning | Colour when lit |
|---|---|---|---|
| `lamp_wireless_power` | aerial | HMM: radio on and its link ready; lit in all photos of a running machine, so it goes with the machine | green, olx1-4, `x200-kilpi-ja-merkkivalot` |
| `lamp_bluetooth` | oval sign | HMM: Bluetooth in use; dark in all photos | green, HMM |
| `lamp_wwan` | mast | HMM: mobile network; dark in all photos, no such card here | green, HMM |
| `lamp_num`, `lamp_caps` | padlocks with 1 and A | the locks; there is no lamp for scroll lock | green: caps is lit in WK, same colour as its neighbours |
| `lamp_hd` | disk | drive in use | green, ESTIMATE |
| `lamp_power` | arrow in a ring | on | green, olx1-4 |
| `lamp_battery_power` | battery, also in the lid's window | well charged; lit in all photos of a running machine | green, olx1-4; orange when low, not modelled |
| `lamp_mains` | plug, also in the lid's window | HMM: connected to the mains | green, olx1-4 |
| `lamp_sleep` | moon, also in the lid's window | HMM: standby | green, HMM |
| `lamp_think` | under the lip of the lid | ThinkLight, on by Fn and PgUp | white, WT |
| `lamp_lan_link`, `lamp_lan_active` | upper corners of the network socket | link and traffic; no cable stands in the socket | the amber lens is seen in `vasen-kylki-vga-verkko-lahelta`; the green one and both meanings ESTIMATE |

The symbols in the lid's window are nearly as dark as the lid when unlit (olx1-3). The lid itself is not a moving part: the picture is in it.

## Inside

The openable version (`open.py`; parts in `board.py`, `cards.py` and `inlid.py`, places in `layout.py` and `smd.py`, pictures
in `inart.py`). The photos were compared by eye and measured; none is in the repo or in a texture. Case, keys, sockets, covers and lid
are the closed model's own objects, sawn and hollowed.

Order of work: Lenovo's Hardware Maintenance Manual for the ThinkPad X200, read on manualslib.com (document 360110). One change: the
manual removes the keyboard bezel before the display, here it follows the display, because the closed model's hinges stand on it.

| Part | What was used | Source | Status |
|---|---|---|---|
| System board | "Mocha-1 MB", 07226-2, 48.47Q01.021, HannStar J, MV-4 94V-0 | ThinkWiki photo of the fuses, photos of loose boards | read |
| Board outline, holes, slots, large chips | squared up on the mounting holes | the same, both sides | SCALED |
| Front edge of the board | cut 4.7 mm short, the modelled case is thinner there | | ESTIMATE |
| Small parts | about 900 places found in the photos by colour and size | the same | places SCALED, kinds and reference numbers ESTIMATE |
| Copper tracks | drawn, not traced | | ESTIMATE |
| Processor, north bridge, south bridge | Core 2 Duo P8400, GM45, ICH9M (AF82801IEM) | board photos | read; small print shortened |
| Cooler, heat pipe, fan | shape and screw places; black film with a small label over the fins, silver label on the hub | photos of the loose cooler, teardown stills, WI | SCALED, thickness ESTIMATE |
| Black insulating sheet under the board | left out, so that the chips can be seen | board photos | simplified |
| Steel plates, card cage | outline | teardown stills | SCALED, thickness ESTIMATE |
| Keyboard, underside | plate, lead, part labels | teardown stills | SCALED; hole pattern ESTIMATE |
| Palm rest, underside | foils, fingerprint reader board and its lead | teardown photo | SCALED, foil creases ESTIMATE |
| Disk, rubber rails, memory, wireless card | usual sizes of their kind | teardown photos | labels generic, without serial numbers |
| Audio, USB and modem card, speaker, backup battery | shape and place; black tape over the rear third of the card reader and a bar label, plain black speaker | WI, teardown photos | SCALED, thickness ESTIMATE |
| Case, inside | light grey-beige magnesium, black outer walls, windows over the battery bay | WI, teardown stills | colours SCALED; posts, ribs and wall thickness ESTIMATE |
| Display: brackets, inverter, Bluetooth card, aerials | places | three photos of a display taken apart | SCALED, depths ESTIMATE |
| Display lead | flat: gilt mesh along one half, white along the other, orange end with print at its socket | WI | SCALED; the black wrapping at the hinge ESTIMATE |
| Back of the panel, inside of the rear cover | plain | no photo found | ESTIMATE |

Seen in WI but not modelled: the aerial leads beside the disk bay (they would pass through the bezel when the display lifts) and the
power inlet's lead with its yellow plug behind the fan (no room under the keyboard).

Not there: a camera (this one has none), an expansion-card door in the base (the X200 has only the slot in its side), and a second
wireless card (the socket is empty). The battery contacts stay in the case.
