# HP Compaq dc5800 Microtower - sources

Millimetres; x from the middle (+ to the right seen from the front), z from the desk, y from the front of the silver rails.
`u` = to the viewer's right seen from behind (= -x). MEASURED = stated by HP; SCALED = read off a rectified photo or a
square-on drawing whose outer size is known; ESTIMATE = no picture proves it.

Reference machines and papers (pictures stay outside the repo):

- **HRG** - HP Compaq dc5800 Microtower Hardware Reference Guide, 2008: square-on front (table 1-1), square-on rear (table 1-3),
  card reader (figure 1-2), keyboard (figure 1-5), oblique views, access panel and bezel removal (pp. 10-12). Its front and rear
  drawings have the same scale both ways (0.853 and 0.854 mm a pixel), so they serve as measured drawings.
- **BRO** - HP brochure 4AA1-9521ENUC for the dc5800 series, and QuickSpecs DA-12863: sizes, set picture. The set picture shows the SFF
  case, so only its monitor, keyboard and hp mark are used. The brochure's second "Microtower" photo shows another, taller case: not used.
- **A** - machine A (video frames `*-FnLOJvbYLaQ-*`): main reference, all sides. **B** - `*-uqonXl2mtiY-*`: badge, stickers, rear
  ports close up. **C** - `*-WsE50jkm8ys-*`: voltage switch, bays, fan guard. Folder `ref/video-frames/dc5800/`.
- **MAP** - HP's dc5800 Microtower illustrated parts map (c01362760): photos of the whole tower, of the access panel, the
  bezel (460883-001) and the supply as separate parts, and of the front socket bracket.
- **D** - `ref/muut-lahteet-2026-12-22/dc5800/kotelo-takaa-01.jpg` and `liittimet-takaa-01.jpg`: sharp straight photos of a tower's rear.
- **QS** - QuickSpecs DA-12863 version 27 (28 Oct 2009), `ohje-quickspecs.pdf` in the same folder: options, sizes of keyboard and mouse.
- **MON** - HP guide for the L1750/L1950/L1710/L1910/L1908w (c01162456): line pictures of the family's rear, side and stand
  (`pilvi-refs/dc5800/drawing-monitor-*`).
- **L** - an L1950g on video (`ref/video-frames/dc5800/*/l1950g-*`). **LS** - HP L1950g specification, version 2, 12 December 2008
  (manualslib.com/manual/273814, pages 2-3).
- **K** - KU-0316 keyboards (`ref/video-frames/dc5800/keyboard/ku-0316-*`, `nappaimisto-hp-*`). **MS** - HP PS/2 mouse (`hiiri-hp-ps2-*`,
  `pistoke-hiiri-ps2-01.jpg`).
- Monitor choice: QS page 16 lists the L1950g (KR145AA) as an option of the dc5800; the rear label in L says made November 2008.
- Model check: A's type label on the lid reads dc5800 Microtower, B and C are titled so, and the case matches HRG.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Case, over all | 176.5 w x 377.2 h x 428 d | BRO | MEASURED |
| Silver front rails | x 80.6..88.25, corner radius 14 at the top; front edges of the side skins, not of the bezel | HRG front, A `etu-suoraan`; MAP: the bezel part is all black, the panel part has the round corners | SCALED |
| Black cap | z 361.6..376.6, roll radius 13 | HRG front, A `kansi-viisto`, `kansi-tarrat` | SCALED, radius ESTIMATE |
| Depth steps of the front | frame 3, bays 6, ribs 1.6 behind the rails | A, B by eye | ESTIMATE |
| 5.25 in writer | x +-71.7, z 322..361; door bottom z 343; lamp x -23; button x 46..60, z 331.7 | A `etu-suoraan` rectified | SCALED |
| Writer's door marks | Compact Disc, LightScribe, DVD, RW, dark grey | A `etu-kylki`, C `etu-c` | SCALED, small lettering simplified |
| Second bay blank | z 278..320.6 | A, B | SCALED |
| 3.5 in blank and card reader | blank x -72..-28.9, reader 99.8 x 25.7 | HRG figure 1-2, A, B | SCALED |
| Card reader slots, lamp, USB, legends | places in `card_reader` | HRG figure 1-2, A | SCALED, depth ESTIMATE |
| Intel Core 2 Duo and Windows Vista stickers | 19 x 24 at x -60.5; 18.6 x 25 at x -38 | A `etu-suoraan`, B `hp-compaq-kilpi-tarrat` | SCALED; factory-fitted: same pair in the same place on three unrelated machines (A, B and the one of D; `kotelo-edesta-01.jpg`), and BRO sells it with both |
| Grille | 25 bars, pitch 6.04, width 3.05, z 249 to the foot; ties at z 191.4, 127.7, 63.9 | HRG front, A, B | SCALED, bar depth ESTIMATE |
| Centre panel | x +-14.3, z 132.7..249.4, seam z 218.3, glossy | HRG front, A `etuliittimet-ja-ritila`; gloss: MAP tower photo | SCALED |
| hp badge | 14.6 x 9.4 at z 235.8, disc 8.73 | A `etuliittimet-ja-ritila`, B | SCALED |
| hp mark, shape | traced from the large print on BRO, sideways stretch 1.066 taken out | BRO, checked against the pressed mark of A | SCALED |
| "HP Compaq" | 21 wide, z 224; every letter set to the place and height traced from the photo | B `hp-compaq-kilpi-tarrat` | SCALED, letter shapes from Futura Medium, thickened |
| Power button | 8.7 x 20.2 at z 202.7, faint power sign | A | SCALED |
| Lamps, signs | disk left, power right, both drawn unlit (near black), at x +-5, z 186.7; power sign a bulb with rays and base | A, `kotelo-edesta-01.jpg` | SCALED |
| Front jacks | steel, x +-6.4, z 170.5; microphone left, headphones right | A, HRG table 1-1 | SCALED |
| Front USB x 2 | z 155.7 and 145.7 | A, HRG | SCALED |
| Side skins | 1.0 mm sheet, flange 7.6 over the lid's edge | A `kansi-viisto`, `sisus-kylki-b` | SCALED, thickness ESTIMATE |
| Pressed hp mark, right side | disc 68.4 across at y 220, z 189.5; closed field y 154..283, z 151..228 | A `kylki` rectified, MAP access panel | SCALED, height 0.8 ESTIMATE |
| Pressed hp mark, left side | the same mark, upright and readable: the tall upper stem is the leftmost stroke in the photos, which only an upright mark gives | A `etu-kylki`, `kansi-viisto`. B's left side is plain | SCALED for A |
| Lid | black grained sheet between the skins, turned down 7 at the rear | A `kansi-tarrat`, HRG rear | SCALED |
| Stickers on the lid | left out: licence, warranty, type label, Energy Star, test label | A | on purpose |
| Feet | four round rubber feet, d 24, at x +-58, y 52 and 384 | `case/pohja-nelja-jalkaa*` | round shape and count seen; size and places SCALED by eye |
| IEC C14 inlet | 30.4 x 22 at u -44.6, z 351, earth pin below | HRG rear, A `taka-c` | SCALED |
| Voltage switch | red, 10.6 x 4.8 at u -44.7, z 330 | HRG rear, C `taka-ja-kylki-auki`; A has none | SCALED |
| Supply plate and fan guard | bluish grey paint, sheet round it brighter zinc; rings r 26 and 36.2, hub 15.6, 8 spokes at u 22.9, z 331.5 | HRG rear, A, D | SCALED |
| Hooks and slots at the supply's edges | three a side, two below | D | places SCALED by eye |
| Stamped capsule and channels | outline in `beads` | HRG rear, A `taka-c` | SCALED, height 0.9 ESTIMATE |
| Rear fan guard | r 42.6 at u -22.7, z 144.3; 5 + 10 + 10 openings between slim ribs, hub r 13.5 | `kotelo-takaa-02.jpg`, straightened by its four screws and unrolled; compared with D | SCALED, averaged to equal steps; the bent-in ends of the outer ribs are left flat |
| Side vent row | 18 slots, pitch 8.33, u 73.1..76.7 | HRG rear, B | SCALED |
| Line in (blue), line out (lime) | u 49.7 and 62.1, z 207.7 | HRG table 1-3, B `takapaneeli` | SCALED |
| Serial, male, upright, teal insert | u 42.9, z 183.5; thin drawn shell with rounded rim, opening with a lug at either end, steel flange behind | D, `kotelo-takaa-02.jpg` | SCALED |
| PS/2 keyboard (purple), mouse (green) | u 61.5, z 191.2 and 174.3; steel ring, three key slots, peg hole, six contacts | D | SCALED |
| VGA, blue, upright | u 43.1, z 147, same opening as the serial port | D, A `vga-kytketty` | SCALED |
| Blanking plate with slit | outline of a second D-socket, u 58..68.5, z 128..165.8 | D | SCALED |
| USB x 6, upright | four at z 118.3, two at z 99.6 | HRG, B, C | SCALED |
| Network socket on its side | u 43.4, z 99.6; two lamp windows beside the latch | HRG, B, D | SCALED; the lower lamp is the green one: `kotelo-takaa-02.jpg` |
| Stamped port signs | drawn in `signs` | D | SCALED |
| Four slot covers | pitch 20.35, u -33.5..66 | HRG rear, A `taka-c` | SCALED. The parallel port card of B and C is an option: left out |
| Slot lock flap | u -44.4..-33, 15 deep | HRG rear, A, C | SCALED, depth ESTIMATE |
| Lock loop, thumbscrew | u -74, z 256; u -76, z 188.8, d 11.8 | HRG rear, A `taka` | SCALED |
| Barcode label at the rear | left out (serial number) | A | on purpose |
| Bezel removal, panel removal | see model.py | HRG pp. 10-12 | direction MEASURED, travel and angle ESTIMATE |
| Chassis wall behind the bezel | drive opening, socket opening, slots in rows, square grille low on the right | HRG drive picture (p. 28), slots seen through A's grille | layout SCALED by eye, slot count ESTIMATE |
| Bracket of the front sockets | steel, 22 x 40 | MAP | size ESTIMATE |
| Inside of the case | bare sheet; drive cage, supply box and board left out for the emulated machine's own space | A, C `internals/*` | on purpose |
| Keyboard, size | 458 x 163 x 25 | QS | MEASURED |
| Keyboard KU-0316, plan, keys, lamps, silver band | layout in `kbd.py` | HRG figure 1-5, K `ku-0316-ylhaalta*` | SCALED |
| Key legends | capitals 0.225, figures 0.18, words 0.15 of the key pitch | K, K's sister KB-0316 `kb-0316-nappaimet` | SCALED |
| hp badge of the keyboard | rectangular, as on two KU-0316 examples; other examples carry a round mark | K | SCALED |
| Safety notice on the keyboard | the panel is SCALED; seen only in Spanish and Arabic | K | English wording ESTIMATE |
| Keyboard, side profile | slope 4.7 degrees | - | ESTIMATE, PENDING: request 198 |
| Keyboard plug and cord | moulded black USB plug in the outermost upper socket | HRG (USB keyboard) | shape ESTIMATE |
| Mains cord | black C13 plug, straight Schuko plug | A `taka` shows a black C13 cord | plug shape ESTIMATE |
| Monitor L1950g, panel | 414 x 347 x 58 | LS | MEASURED |
| Monitor, screen opening | 378 x 303; the 16:9 picture is shown 378 x 212.6 with black above and below | LS | MEASURED |
| Monitor, height on the desk | top at 440, between LS's 378 and 508 | L | ESTIMATE |
| Monitor, bezel, buttons | layout in `lcd.py`; cold bright lip, mid-grey silver bezel | L `etu`, `painikkeet`, `ylakulma` | SCALED |
| "HP L1950g" | 22.9 wide, letter places traced | L `jalusta`, `etu` | SCALED, letter shapes from Futura Medium |
| Monitor's front hp badge | bright plate 14.9 wide with a black disc | L `etu-b` shows its lower edge only; whole badge on the sister L1710, `logo-naytto-01.jpg` | width and place SCALED, height and drawing from the sister |
| TCO'03 label | 11.4 square, top right; an approval label, seen on one example | L `ylakulma` | SCALED |
| Monitor, back shell, vents, rails | - | MON rear, L `takakuori` | SCALED |
| Monitor's handle | scoop with rounded corners, 145 x 38, opening 136 x 29 | L `takakuori`, MON rear | outer size SCALED, corner radii and wall by eye |
| Mounting plate | 118 square, corners 8, about 10 below the hp plate | L `takakuori` | SCALED by eye |
| Monitor, sockets facing down | mains, two USB-A, USB-B, DVI-D, VGA | MON bottom, L `liittimet` | order from the drawing, places SCALED |
| Monitor stand | upright, hinge, arm 112 wide, tongue, clips | MON side, L `varsi-takaa`, `jalusta` | shape SCALED; hinge heights, arm width, clips ESTIMATE |
| Monitor foot | 301 wide x 293 deep over all; silver ring with black tray | LS, L `jalusta` | over all MEASURED, ring depth 232 ESTIMATE |
| Monitor's rear label | left out (serial number) | L | on purpose |
| Monitor cords | VGA cord with blue plugs to the tower, own mains cord | blue plugs: `naytto-takaa-01.jpg` (sister L1710), A `vga-kytketty` | colour seen on those, not on an L1950g; run and plug shapes ESTIMATE |
| Mouse EY703AA, PS/2, two buttons and wheel | 62.1 x 117 x 39.5 | QS | MEASURED |
| Mouse, outline, mark, "Optical", feet | width over length 0.47, 0.41, 0.305, 0.225 at 70, 80, 90 and 95 % | MS from above and below | SCALED |
| Mouse, side: height of the tail, S-shaped seam | tables in `mouse.py` | MS side (oblique) | SCALED by eye |
| Mouse plug | green PS/2 plug with a tapered grip | MS `pistoke-hiiri-ps2-01.jpg` | SCALED by eye |

## Lamps and parts that open

Code: `live.py`. Everything stands shut and dark. HRG here is the Microtower guide c01363847, table 1-1 (p. 2) and table 1-2 (p. 3);
MON is c01162456, the front panel table of the L1750/L1950 guide. T2 = `muut-lahteet-2026-12-22/dc5800/kotelo-takaa-02.jpg`.

| Lamp | Place | Meaning | Unlit lens | Lit colour |
|---|---|---|---|---|
| `lamp_power` | centre panel, right one of two, over the bulb sign | power on; flashes red with a fault code: HRG p. 2 | near black, as its neighbour in A `etuliittimet-ja-ritila` | green: HRG p. 2, SEEN lit in A `etuliittimet-ja-ritila` |
| `lamp_hd` | centre panel, left one, over the disk sign | hard drive activity: HRG p. 2 | near black: A | green ESTIMATE (QS: "Dual Color Power and HD LED") |
| `lamp_cd` | writer's front, left of the middle: A `etu-suoraan`, HRG p. 2 | optical drive activity: HRG p. 2 | pale window: A | green ESTIMATE |
| `lamp_card` | card reader, between the slots: A, HRG p. 3 | reader activity: HRG p. 3 | grey | green ESTIMATE |
| `lamp_link`, `lamp_net` | network socket, two windows at the latch, lower and upper | connection, activity: which is which ESTIMATE | lower one green, upper one pale: T2 (was the other way round: corrected) | green and amber: QS ("NIC LEDs (integrated) (Green & Amber)") |
| `lamp_monitor` | L1950g, small hole left of the power button: L `painikkeet` | MON: green on, amber asleep | near black: L | green, amber: MON |
| `lamp_num`, `lamp_caps`, `lamp_scroll` | silver band under the signs 1, A and arrow: K `ku-0316-ylhaalta`, `nappaimisto-hp-ylhaalta-01.jpg` | the lock keys | dark grey in both photos (was pale grey: corrected) | green ESTIMATE |

| Part | How it opens | Source | Status |
|---|---|---|---|
| `tray_cd` | the door of the DVD writer comes out with the tray, 122 mm in 1.6 s | door with its joint all round SEEN shut in A, C, D | a tray drive; travel, tray and the inside ESTIMATE |
| `button_cd` | the oval button right under the door goes in 1 mm and works the tray | A; HRG p. 2, "optical drive eject button" | travel ESTIMATE |
| Card reader | open slots, no flaps | A, HRG p. 3 | SEEN |
| Front door | there is none | A, HRG | SEEN |

## Inside

Short names: S1 = `muut/kuvat/dc5800/sisus-01.jpg` (one opened Microtower, square-on from the open side); S2 = `sisus-02.jpg` (the same machine, oblique);
BP = a photo from straight above of a bare board 461536-001, squared up by the board's corners (the four holes of the cooler then come out 72.2 x 72.3 mm apart, Intel's drawing has 72); V = `ref/video-frames/dc5800/internals`, `drives`, `pcb`, `cables`; QS = HP QuickSpecs.
The camera of S1 was solved from the case's known outline; places in the case were read through it. `layout.py` keeps the places on the board in the photo's own pixels.
`ohje-hp-c01516126.pdf` (hardware guide) shows the Small Form Factor machine and was not used.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Chassis | bare zinc sheet, slotted rim, pressed base, drive cage with bay numbers, disk cage, tray with two pressings, spare screws | S1, S2 | SCALED; the tray behind the board plain, ESTIMATE |
| Access panel, bezel and rear wall, inner side | the closed model's sheets; the rear wall lined with plain zinc sheet | S1 shows the rear wall at a slant | shape from the closed model, finish ESTIMATE |
| System board | 266.7 x 246.4 mm with its cut-out and tongue, "Cheetah REV.A", 461536-001: capacitors, coils, chips, sockets, slots, headers, screws and print | BP, checked against S1 and S2 | SCALED; heights of parts ESTIMATE; tracks invented |
| Smallest parts of the board | about where and how thickly they lie | BP | single places ESTIMATE (drawn by lot) |
| Solder side of the board | solder points under the parts of the front | none found | ESTIMATE |
| Processor socket LGA775 | load plate, lever, contact field | BP | SCALED |
| Processor | 37.5 mm square, lid, flat pads | the general form of Intel's LGA775 package | print on the lid ESTIMATE |
| Memory | four DDR2 modules in four sockets | S2; type QS | label ESTIMATE, no maker's name |
| Processor cooler | fins, two heat pipes, cross with four sprung screws, label | S1, S2, V `jaahdytin-irti` | SCALED; foot ESTIMATE |
| Chipset cooler | fins and wire clip | BP, S2 | SCALED |
| Air ducts and fans | front duct, front fan, processor duct with its clip, rear fan | S1, S2; V `asemakehikko-ja-emolevy` (front fan at the inner end of the front duct), `jaahdyttimen-ilmanohjain` | SCALED by eye; front fan 92 mm ESTIMATE |
| Power supply | box, vents, label (300 W, spare 460879-001); serial number, date and output currents left out | S1, S2, V | SCALED; underside partly ESTIMATE |
| Power leads | 24-pin plug, 4-pin plug, drive string, in their colours | S1, S2 | route SCALED by eye, hidden parts ESTIMATE |
| Data cables | two grey SATA cables; front panel leads | S1, S2 | SATA route SCALED by eye; front panel route ESTIMATE |
| Drive latch | green plate with its cut-outs | S1, S2 | SCALED |
| DVD writer, card reader | plain steel bodies behind the closed model's fronts | S1 (side of the drive only) | rear, label and card reader body ESTIMATE |
| Hard disk | 3.5 inch, blue rubber-ringed screws | S1, S2 | body SCALED; label and underside ESTIMATE |
| Order of taking apart | panel, bezel, rear fan, drives, supply, disk and ducts, cooler, board | set by what stands in the way in S1 and S2 | ESTIMATE, not HP's own list |

## Views that match a photo

| View | Photo |
|---|---|
| ref_etu | HRG table 1-1 (`pilvi-refs/dc5800/drawing-tower-front-hrg.png`) |
| ref_etuviisto | `ref/video-frames/dc5800/case/etu-suoraan-FnLOJvbYLaQ-23m05s.jpg` |
| ref_etuvasen | `ref/video-frames/dc5800/case/etu-kylki-FnLOJvbYLaQ-00m05s.jpg` |
| ref_kylki | `pilvi-refs/dc5800/tower-access-panel-psu-bezel-01-hp-partsmap.jpg` (panel, square-on); `ref/video-frames/dc5800/case/kylki-FnLOJvbYLaQ-01m05s.jpg` |
| ref_kansi | `ref/video-frames/dc5800/case/kansi-viisto-FnLOJvbYLaQ-00m25s.jpg` |
| ref_taka | `ref/muut-lahteet-2026-12-22/dc5800/kotelo-takaa-01.jpg` |
| ref_takaviisto | `ref/video-frames/dc5800/ports/taka-c-FnLOJvbYLaQ-05m25s.jpg` |
| ref_keskipaneeli | `ref/video-frames/dc5800/drives/etuliittimet-ja-ritila-FnLOJvbYLaQ-23m55s.jpg` |
| ref_nappaimisto | `ref/video-frames/dc5800/keyboard/ku-0316-ylhaalta-pYvuo7jwrec-00m45s.jpg` |
| ref_pohja | `ref/video-frames/dc5800/case/pohja-nelja-jalkaa-npxW7xJH93U-12m30s.jpg` |
| ref_naytto | `ref/video-frames/dc5800/monitor/l1950g-etu-AheJcvpa7HI-01m25s.jpg` |
| ref_nayttotaka | `ref/video-frames/dc5800/monitor/l1950g-takakuori-AheJcvpa7HI-00m45s.jpg` |
| ref_varsi | `ref/video-frames/dc5800/monitor/l1950g-varsi-takaa-AheJcvpa7HI-00m50s.jpg` |
| ref_napit | `ref/video-frames/dc5800/monitor/l1950g-painikkeet-AheJcvpa7HI-00m20s.jpg` |
| ref_nayttonurkka | `ref/video-frames/dc5800/monitor/l1950g-ylakulma-AheJcvpa7HI-00m30s.jpg` |
| ref_liittimet | `ref/video-frames/dc5800/ports/l1950g-liittimet-AheJcvpa7HI-01m05s.jpg` |
| ref_hiiri | `ref/muut-lahteet-2026-12-22/dc5800/hiiri-hp-ps2-paalta-01.jpg` |
| ref_hiirisivu | `ref/muut-lahteet-2026-12-22/dc5800/hiiri-hp-ps2-sivu-pistoke-01.jpg` |

## Changes made so that the parts come apart without passing through each other

All ESTIMATE.

- The processor's supply leads and the drive power string are routed past the data cables instead of through them.
- The chassis' upper folded edge on the open side is shallower where the power supply comes out past it, and two of its hook slots' tongues are left out there.

## Checked again on 26 December 2026

| Detail | Now | Source | Status |
|---|---|---|---|
| Silver of the front | darker grey with fine metal flakes | `kotelo-viisto-02.jpg` | tone by eye, ESTIMATE |
| Black covers | a little darker, slightly blue | the same | tone by eye, ESTIMATE |
| Rear sheet and power supply | galvanised, with a weak spangle | `kotelo-takaa-02.jpg` | SEEN, size of the grains ESTIMATE |
