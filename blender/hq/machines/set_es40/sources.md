# Keyboard, mouse and leads of the AlphaServer ES40: sources

A unit beside the machine, in the machine's own frame. What Compaq listed for the ES40 is in `es40/sources.md`, "Monitor, keyboard and mouse".
MEASURED = a document or standard gives the number. SCALED = read off a photo or drawing. ESTIMATE = judged or our choice.

| Item | What is modelled | Source | Kind |
|---|---|---|---|
| Keyboard | Compaq Enhanced PS/2 keyboard with Windows keys, 457 x 165 x 38 mm: a STAND-IN of the same maker and years, not the LK461 family that the QuickSpecs list | built by `deskproen_desk.keyboard`; sources in `deskproen/sources.md` | as there |
| Mouse | Compaq M-S69 wheel mouse: a STAND-IN; the ES40 list names a three-button mouse in carbon | `deskproen_desk.mouse`; `deskproen/sources.md` | as there |
| Keyboard and mouse sockets | lower mini-DIN keyboard, upper mini-DIN mouse | owner's guide, figure 1-4 and its legend; places from `es40/rear.py` | places DRAWING |
| Keyboard and mouse plugs | purple and green mini-DIN, short body (18 mm) | colours of the PC convention, as in the Deskpro EN set | ESTIMATE |
| Graphics card | only its bracket: PCI full-height, 120.02 x 18.42 x 0.86 mm, lying on the fifth blank slot cover from the top; its ends are hidden inside the case | PCI standard for the size; figure 1-4 draws a VGA card about there; the guide calls the card "if installed" and no card is documented for this machine | size MEASURED, the card and its slot ESTIMATE |
| VGA socket | DE-15, blue insert, two jack posts 24.99 mm apart | D-subminiature standard | MEASURED size |
| VGA plug | blue, two thumbscrews | the Deskpro EN set's monitor plug, shortened to 32 mm | SCALED; length ESTIMATE |
| Monitor lead | from the MV540's cable boot (`deskproen_mv540.relief`), with its ferrite, over the table's rear edge to the bracket | cable and ferrite as in `deskproen/sources.md`; its route is ours | route ESTIMATE |
| Keyboard and mouse leads | off-white, over the table's rear edge, loops behind the table | our own routing | ESTIMATE |
| Depth behind the machine | the leads turn down right behind the plugs: at most 85 mm behind the rear port sheet | museum hall's wish | our choice |
| Places on the table | keyboard front 40 mm from the table's front edge, mouse to its right, monitor behind, all facing straight forward | our choice | ESTIMATE |
| Mains cords | left out | - | - |

The far version holds the keyboard and the mouse only; the leads are left out of it.

The lock lamps `lamp_num`, `lamp_caps` and `lamp_scroll` are those of the Deskpro EN's keyboard: `deskproen/sources.md`, "Lamps and parts that open".
