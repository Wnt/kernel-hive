# Symbolics XL1200: sources

Marks: MEASURED (a figure somebody gives), SCALED (read off a photo whose camera was solved), ESTIMATE (our own choice). The photos were used for
comparison only; none of them is in the repository or in a texture.

## Sources

| What | Where | Used for |
|---|---|---|
| Owner's figures, 64 x 24 x 81 cm | a collector's page on his XL1200 | overall size, MEASURED |
| XL User's Guide, Symbolics, "Controls and connectors" with figures 98 to 100 | scanned manual | names, order and meaning of switches, connectors and lights; three drive places; seven slots |
| chai-i-1_B_L.jpg, 800 x 600 | a museum's collection page | front, right side, top, plinth: SCALED, camera solved to about 1 pixel |
| chai-SMBX_3600_XL_3620-2.jpg, 590 x 478 | the same page | the only photo of an XL1200's rear: SCALED to about 10 percent |
| chai-xl400.jpg, chai-xl1200-1..3.jpg, joey-xl1200.jpg | the same page and another owner's | left side of the front, the recess down to the plinth |
| kortti-IMG_1704, 1696, 1700, 1678, 1776, 2167 | an owner's photos of a main board | the whole component side (homography over the four corners), solder side, Weitek and Ivory chips |
| sisar-virta-1389, kortti-io-4086 | the same owner's XL1201, a sister in another case | manner of the supply and of the backplane |

## Closed machine

- Body 236 x 640 x 815 mm. The solves gave a width of 232 and depths of 839 (front photo) and 728 (rear photo, unreliable); the owner's 24 cm is
  the body, not the plinth. Plinth about 380 mm wide at the floor and 45 mm high: SCALED.
- Front: chamfers 12 and 14 mm, the panel right of the ridge 4 mm deeper, opening 86 x 151 mm: SCALED. How the deeper panel comes
  forward again at the right corner is not clear in the photo; it slopes: ESTIMATE.
- Louvres every 9.525 mm at the sides and at the rear (measured 9.65 by the period of the picture), 8.93 mm in the front of the plinth.
- Switch panel 48 x 26 mm, two square keys with a window each: photo and figure 98. The power key stays in while the machine is on.
- Badge: place and length off the photo, where its letters are blurred, and small and dark in chai-xl1200-1.jpg; the word is drawn as on the 3600, "XL1200" beside it is an ESTIMATE.
- Tape unit: slot, bright guide and blank plate off the photo. The guide says "MCD-405/SCSI 3M tape drive" and a button that lets the cartridge
  out; the one small bright spot under the slot is taken for that button: ESTIMATE. No door and no lamp are seen, so there is none.
  Four blurred marks beside the slot are left out.
- Rear: opening, recess, lower plate with two round black screws, cable opening, plinth with main switch, inlet, a dark plate and a flat
  socket: SCALED. The dark plate's print cannot be read and is left out. The flat socket is taken for the guide's "standard SCSI connector",
  its type (50 contacts in two rows) is an ESTIMATE.
- Cards: 9U panels, 20.32 mm apart. Slot one, leftmost from behind, is the main board, slot two the I/O board, as the guide says. The machine
  in the photo had more cards for a color system; ours has plain covers in slots three to seven.
- Main board's panel with its gap for the IMbus, white handles: its own photo. RESET and the lights stand where the board has its switch and
  its diodes. Order of the lights: FAULT, RUN, U1, U0. Heights of the I/O board's connectors: SCALED, about 10 percent. Its display socket
  is drawn with 9 contacts: ESTIMATE.
- Color: light neutral grey off the least yellowed parts of the photos; the field on the top is a brownish grey. The card panels are bare aluminium,
  made light so that they read as in the rear photo, which was taken with a flash.

## Lamps and parts that work

| Name | What | Lit |
|---|---|---|
| lamp_power | green window of the POWER switch | while the power is on |
| lamp_mains | the main switch at the rear glows red | while the mains is on |
| lamp_fault | FAULT, red | only for a hardware fault, and while starting |
| lamp_run | RUN, green | in normal use: the FEP is operating |
| lamp_u1, lamp_u0 | U1 and U0, yellow | blink while Lisp runs, dark when it does not |
| lamp_12v | +12V to the network transceiver | steadily |
| lamp_rcv, lamp_cd, lamp_xmt | network: receive, collision detect, transmit | flicker with the traffic |
| lamp_scsi | the I/O board feeds the SCSI termination | steadily |
| button_reset, button_power, button_eject, button_board | reset, power, eject, reset of the main board | |

The guide gives no color for the five lights of the I/O board: green is an ESTIMATE. Nothing on the closed machine opens.

## Inside

No photo or drawing of an opened XL1200 was found, by search or in the guide. ESTIMATES: the frame, the places of supply, fan and disk, the
backplane, all cables, and the order of taking apart. The guide gives: front cover off to reach three drive places, tape in the topmost, one
internal fan, seven slots, two boards joined by an IMbus of 160 contacts.

- Main board, 400 x 367 mm: 218 chips, capacitors, resistor packs, spare places, red bus bars, three edge connectors and two memory boards at
  their places in the photo. Numbers on the white labels as far as they can be read. Serial numbers, bar codes and a handwritten figure on
  the Ivory chip are left out; so are the marks of the chip makers, except on the Weitek chip. Tracks are drawn, not copied.
- I/O board: connectors, lights and the edge connectors are known, every chip is an ESTIMATE.
- Disk: a full-height 5.25 inch disk with two edge contacts (ESDI): ESTIMATE of its look.
- Supply: two units in the manner of the XL1201's Todd supply on one plate: ESTIMATE.

## Views and photos

| View | Photo |
|---|---|
| ref_etu | chai-i-1_B_L.jpg |
| ref_taka | chai-SMBX_3600_XL_3620-2.jpg |
| paneeli | chai-i-1_B_L.jpg, part |
| opened, main board from above | kortti-IMG_1704.jpg |
