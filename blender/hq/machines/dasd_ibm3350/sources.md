# IBM 3350 Direct Access Storage, Models A2 and B2: sources

Pictures are for comparison only and are not part of the repo. **P1** = colour photo of a string with one lid open, Wikimedia Commons. **P2** = colour photo of a string
with a Japanese plate, Wikimedia Commons; the plate was not copied. **PP** = IBM GC22-7064-10, physical planning, PDF pages 55 to 58. **MM** = IBM 3350 maintenance
information manual, volumes R01 to R05, cited by its own page names. **IN** = IBM GA26-1638-0, introduction, July 1975.

| Item | Modelled | Source | Kind |
|---|---|---|---|
| String | 2286 x 851 x 1181 mm: two boxes of 1067 and an end cover of 76 at each end | PP | MEASURED |
| Heights of doors, lids, windows, plates and panels | from the camera of P1, solved with the published size; corners fit within about 5 px of 2500, the rear edge of the lid within 12 px | P1 | SCALED |
| Lid | window in a deep frame, underside with five ribs, latch box between two clips, rear of the operator panel, hinge plates | P1 | SCALED; the depth of the latch box is ESTIMATE |
| Operator panel | Ready, Attention, R/W or READ, START or STOP, address digits | P1, MM PANEL 10 | SCALED; its slope of 36 degrees is ESTIMATE, 35 to 40 fit |
| Type plate and power panel | IBM 3350 Disk Storage; Enable and Disable, Power On, power switch | P1 | SCALED |
| Colours | blue, off-white, charcoal, cream underside | P1 | MEASURED from the photo, evened out for its light |
| Head disk assembly | eight 14-inch disks, smoked cover, label 3350 Native Mode | P1, MM OPER 32, HDA 705 to 710 | SCALED |
| Addresses | 151 on the right drive of the Model A2 | P1 | seen; 150, 152 and 153 are ESTIMATE |
| Rear | four top covers with a slot, four lower doors | MM R04, INST pages | shapes SCALED; the blue of the lower doors, their look and hinges are ESTIMATE |
| Foot of the front doors | 100 mm from the floor | P1 gives about 125, the drawings show less | ESTIMATE |
| Door hinges and latches | | | ESTIMATE |
| Typefaces | similar ones | | ESTIMATE |

## Lamps

| Lamp | Lights when |
|---|---|
| `lamp_ready_0` to `lamp_ready_3` | Ready of the drive: the disks turn at full speed, the heads stand on a track and no error is found; dark while stopped and during a rezero (MM PANEL 10) |
| `lamp_power` | Power On of the Model A2, the string has its power |

No lamp shows a transfer. Lit colours are ESTIMATE.

## Inside

Sizes were read from drawings without a scale, held to the size of the frame.

| Part | Modelled | Source | Kind |
|---|---|---|---|
| Baseplate, voice coil motor | cast trough on four mounts | MM HDA 710, 725 | SCALED |
| Drive motor, brake, belt | the brake stops the disks in 8 to 14 seconds | MM HDA 720 | SCALED |
| Prefilter, blowers, absolute filter, hoses | two blowers on one motor | MM HDA 730, LOC 2 | SCALED; the run of the hoses is ESTIMATE |
| Logic gate | boards A1 and A2, cards and cable plugs | MM LOC 4, 6, INST 3 | SCALED; which places hold cards, and the colours, are ESTIMATE |
| DC and AC compartments | capacitors, transformers, regulators, contactor, breakers, relays | MM LOC 12, 14 | SCALED; the single wires are ESTIMATE |
| Cover of the AC compartment | box with a notch in the middle | MM LOC 2 and LOC 12 show its outline only | SCALED; its plain front and screws are ESTIMATE |
| CE panel, CE mode panel, sequence panel, tailgate | | MM LOC 2, 14, INST 1, 4 | words from the manual; exact places are ESTIMATE |
| Bus and tag cables | four pairs, light grey plugs into black ones | MM INST 4 | SCALED |

Capacity, 317.5 million bytes a drive: IN. Heads, 30 and one servo head: MM R05. Up to three B2 units to one A2: IN.

The order of the steps follows MM HDA 705 to 730. Two things are ours: where the parts are set down, and that the logic gate is lifted right out, while in the real
machine it swings to the rear on its hinge. The Model B2 stays shut.
