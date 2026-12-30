# IBM 3830 Storage Control Model 2: sources

Pictures and books were used for measuring and comparison only; none is in the repository or in a texture.

| What | Source | Used for |
| --- | --- | --- |
| Size 1575 x 813 x 1524 mm, 730 kg, 3.3 kVA, plan, clearances, photograph of the front | IBM GC22-7064-10, 3033 Installation Manual, Physical Planning, page 3830.3 | outer form, two doors with louvres in front, two doors at the rear, hinges, place and side of the CE panel, openings in the floor, badge |
| Operator's panel | IBM GA26-1617-3, 3830 Storage Control Model 2 component description, and maintenance library R01, PANEL 1 | usage meter, switches CHANNEL A to D ENABLE and DISABLE, MULTITAG, keys POWER ON and POWER OFF |
| CE panel, lamps and their meanings | Maintenance library R01, PANEL 10 and 11 | every lamp, switch, knob and word on the panel |
| Diskette drive 23FD | Maintenance library R02, MPL 2, 5, 10A, 10B | base plate, guide, hub, access housing, stepping motor, cover hinged at its lower edge, cartridge that lifts straight up |
| Where everything stands | Maintenance library R03 (December 1978), LOC 2 to LOC 16 | frame, power boxes, regulators, bulk supplies, breakers, transformers, bias supply, gate A, gate B, channel connectors, wall |
| Regulator faces, sequence board, power parts | R03, PWR 31, 50, 85, 105; LOC 4, 8, 10, 12 | names, inverted position of PS6 and PS7, relays, contactor, breakers |
| Cards on the boards | R03, INTR 005 and 007 | which columns of A1, B1, B2 and B3 hold a card, and which are half cards |
| Cables | R03, INST 5, 10, 15 | control interface to the drives, channel cables |
| Colours | two colour photographs of an IBM 3350 of the same years, measured for the whole room | blue #4283ba, off-white #dcdad0, charcoal #232629 |

Version drawn: the earlier one of figures LOC 2 to LOC 14 (second bulk supply, line filter, connectors in four rows of four), with the feature for four
channels, so boards A1, B1, B2 and B3 hold cards and A2 and A3 are empty.

The CE panel faces into the machine while the gate is shut. The plan, the end view in LOC 16 and the order of the switches in PANEL 11 agree on it.

## Lamps

- `power_on`: the POWER ON key, lit while ac power is on (PANEL 1).
- `mpl_power`: power is on at the diskette drive and its disk turns (PANEL 10).
- `address_p0`, `address_0` to `address_15`, `address_p1`; `register_p`, `register_0` to `register_7`: what the ENTER/DISPLAY switch selects.
- `channel_disabled`: channel drivers degated. `dc_ready`: power sequence complete. `clock_stopped`: the clock does not run.
- `compare_sw`, `compare_acr`: equal compare. `check_1`, `check_2`: an error was found.
- `ps_failure`, `ps_thermal`, `gate_thermal`: on the rear edge of the power sequence box (LOC 12); dark in normal work. No label was found, so they have none.
- The two lowest of the five lamp rings there have no meaning in our sources and stay dark.

## ESTIMATE

- Blue doors and dark ends for this unit: the photograph is black and white, and customers chose the colour.
- Colour of the lit lamps (warm, as bulbs behind clear lenses) and red for the POWER OFF key; the drawing only shows it dark. The 3350 has a red one.
- Places inside were measured from the slanted view LOC 2 at about 2 mm a pixel, so they may be off by 20 mm and more.
- What is behind the plain panel left of the regulators was not found; the panel stays shut. So does the purpose of the duct in the left front bay.
- Forms of the two blowers over the regulators, of the blowers of the gate and of the ducts. The figures name them, but show little of them.
- Number and size of the filter capacitors in the bank, forms of small parts on the starter cards and on the sequence board.
- All runs of wires and cables, the wire pattern on the pin side, and which channels have cables (A and B here).
- Faces of the regulators behind their covers: words from PWR 50, layout simplified.
- The louvres at the rear doors are drawn like those in front; no photograph of the rear was found.
- Paths and resting places of the parts that come out.
- Grey of the louvre slats: chosen so that they show as light lines, as in the photograph.
