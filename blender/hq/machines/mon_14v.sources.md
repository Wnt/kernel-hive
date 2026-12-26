# IBM 14V colour display (6324-001): what each detail is modelled from

Code: `mon_14v.py`, `mon_14v_art.py`. The monitor stands beside the RS/6000 40P (`rs6000`): IBM announcement 194-338 put it in the special-price model 7020-SPE.
Photos are private references for comparison only (`pilvi-refs-v2/rs6000/`, from the CRT Database), neither in this repo nor on any page.
F = `monitor-14V-front-01-angled-crtdatabase.jpg`, S = `monitor-14V-right-01-crtdatabase.jpg`, R = `monitor-14V-rear-01-angled-crtdatabase.jpg`, plus the close-ups of the label and the badge.
SP = IBM specification sheet for the 14V (archive.org, `mwbook`). P = IBM's sizes for the sister model 14P (9524) with its stand, 367 x 413 x 403 mm (W x D x H).
MEASURED = printed in a document; SCALED = measured in photos whose cameras were solved; ESTIMATE = no source shows it well enough.
IBM's own outer sizes of the 14V were searched for and not found. The scale comes from the printed one-inch grid of the cutting mat under the monitor: each camera
was solved from the grid (1.0 to 1.2 px), then the case from the three photos at once (1 to 5 px, about 0.3 to 1.5 mm). The photos show the monitor without its stand.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Head, outside | 366 x 349 x 409.5 mm (W x H x D) | F, S, R; width and depth agree with P within 4 mm | SCALED |
| Whole height | 403 mm | P | ESTIMATE: taken from the sister model |
| Tilt and swivel stand | round-cornered foot 240 x 228 mm, neck, cradle; 54 mm under the head | SP says it is standard; no photo shows it. 54 mm = 403 of P less the 349 of the head | ESTIMATE, shape and place |
| Front face | bowed sideways, radius 1228 mm; corners 10.5 mm | F | SCALED; 3 mm edge rounding ESTIMATE |
| Screen opening | 281.8 x 214.6 mm at the face, 270.8 x 203.3 at the glass | F; SP gives 270 x 202 mm as the largest picture | SCALED |
| Tube | sphere of 575 mm radius, its middle 1.5 mm behind the face | F, the edge of the glass | SCALED |
| Picture | 256 x 193 mm | SP, default picture size | MEASURED |
| Badge | capsule 27.9 x 20.1 mm, IBM climbing 34 degrees, dark line round it | F and close-up | SCALED; logo drawn anew |
| Control flap | 178 x 38 mm, closed, finger hollow of 6.6 mm radius, "14 V" | F | SCALED; hollow 1.5 mm deep ESTIMATE; stand-in condensed Helvetica |
| Controls behind the flap | not modelled | the CRT Database mentions the panel, no photo shows it open | left out |
| Power key, lamp, mark | key 18.6 x 18.9 mm with a hollow, slot 6.2 x 2.7 mm, ring with a bar | F | SCALED; depths ESTIMATE. The lamp is off in F and dark in the model; lit it is green, ESTIMATE |
| Collar behind the front | 361 mm wide, y 27 to 143 mm | S, R | SCALED; the soft hollow where the body meets it is left out |
| Body | 302 mm wide at the collar, 270 at the rear, underside rising 14 degrees | S, R | SCALED; left side mirrored from the right |
| Raised duct | level grille with 22 slots, sloping grille with 13 broad blades and narrow slots | R, S | SCALED; depth of the slots and lean of the blades (25 degrees to the slope) ESTIMATE |
| Side grilles | 30 slots each, pitch 6.4 mm | R, S | SCALED; depth ESTIMATE |
| Bulges beside the duct | half ellipse 302 mm wide, 70 mm high | R, S | SCALED |
| Small hole | 3.4 mm, right side as seen from behind | S, R | SCALED; whether the other side has one is not known |
| Rear panel | set in a rim, 42 slots of pitch 6.09 mm, two of them shallow, cross-bars behind | R | SCALED; cross-bars and depths ESTIMATE |
| Rating label | 214.5 x 31.4 mm: type 6324-001, P/N 39G6234, V 100-125, A 1.7, Hz 50-60 | R and close-up | SCALED; stand-in Helvetica. Serial number and date left blank on purpose, the ETL report number left out as illegible, middle letters of the FCC ID an ESTIMATE (worn in the photo) |
| Mounting block | 104 x 106 mm under the body | S, R: only its rear end shows | width and rear end SCALED, front end ESTIMATE |
| Cord | one short collar and stub under the rear | S, R show one loop of cord leaving the underside | place across and shape ESTIMATE; the rest of the cord left out |
| Second cord exit (mains or signal) | not modelled | no photo shows the underside | left out |
| Colours | case #cac6ba, badge and lettering greys | F, S, R in warm light, evened with the rs6000 | ESTIMATE |

| View | Photo (under `pilvi-refs-v2/rs6000/`) |
|---|---|
| `ref_front` | `monitor-14V-front-01-angled-crtdatabase.jpg` |
| `ref_side` | `monitor-14V-right-01-crtdatabase.jpg` |
| `ref_rear` | `monitor-14V-rear-01-angled-crtdatabase.jpg` |

The photographed head rests on its lower edge, leaning about 1 degree; the model stands upright, so the three views agree to a few millimetres only.

## Lamps

`lamp_monitor`: the lens in the slot beside the power key. Place F, SCALED; no picture shows it lit, the green is an ESTIMATE. Nothing opens.
