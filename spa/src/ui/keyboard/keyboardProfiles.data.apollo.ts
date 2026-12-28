// ============================================================================
//  keyboardProfiles.data.apollo — the Apollo Domain/OS profile (domainos), a
//  shard of its own because the pc and exotic halves are at the ts-src
//  600-line cap. See keyboardProfiles.ts for the wire-rule notes that govern
//  every keysym below, and keyboardProfiles.data.ts for the assembled PROFILES.
// ============================================================================

import type { KeyboardProfile } from './keyTypes';
import { XK } from '../../three/useStreamControl';
import { tap, latch, F, ARROWS, CTRL_LATCH } from './keyboardProfiles';

export type ApolloFamily = 'apollo';

// The Display Manager is driven by keys that carry its verbs: CMD opens the
// command line at the foot of the screen, READ and EDIT open a file, EXIT
// closes a pad. A PC keyboard has none of them, so the emulator places them on
// F1..F12, Insert and Delete (MAME apollo_kbd.cpp), and that is what each
// button sends.
//
// A key with two words is engraved with both, the shifted one above. The label
// keeps the engraving's order, and Shift is in a BASE row because half of the
// verbs are behind it.
export const PROFILES_APOLLO: Record<ApolloFamily, KeyboardProfile> = {
  apollo: {
    family: 'apollo',
    rows: [
      [
        tap('shell-cmd', 'SHELL/CMD', F(1), { hint: 'CMD: the command line; with Shift: SHELL' }),
        tap('read', 'READ', F(9), { hint: 'Open a file to read' }),
        tap('save-edit', 'SAVE/EDIT', F(10), { hint: 'EDIT: open a file to edit; with Shift: SAVE' }),
        tap('abort-exit', 'ABORT/EXIT', F(11), { hint: 'EXIT: close the window; with Shift: ABORT' }),
        tap('next-window', 'NEXT WINDOW', XK.Insert, { hint: 'Move to the next window' }),
        tap('pop', 'POP', XK.Delete, { hint: 'Bring the window to the front' }),
        tap('move-grow', 'MOVE/GROW', F(4)),
        tap('help-hold', 'HELP/HOLD', F(12)),
      ],
      [
        latch('shift', 'Shift', XK.Shift_L),
        CTRL_LATCH,
        tap('tab', 'Tab', XK.Tab),
        tap('bksp', '⌫', XK.BackSpace, { repeat: true }),
        tap('ret', '⏎', XK.Return),
        tap('space', 'Space', 0x20, { repeat: true, wide: true }),
        ...ARROWS,
      ],
    ],
    moreRows: [
      [
        tap('ins-mark', 'INS/MARK', F(5)),
        tap('cut-copy', 'CUT/COPY', F(2)),
        tap('undo-paste', 'UNDO/PASTE', F(3)),
        tap('line-del', 'LINE DEL', F(6)),
        tap('char-del', 'CHAR DEL', F(7)),
        tap('again', 'AGAIN', F(8)),
      ],
      [
        tap('esc', 'Esc', XK.Escape),
        tap('home', 'HOME', XK.Home),
        tap('end', 'END', XK.End),
        tap('roll-up', 'ROLL ↑', XK.Prior),
        tap('roll-down', 'ROLL ↓', XK.Next),
      ],
    ],
  },
};
