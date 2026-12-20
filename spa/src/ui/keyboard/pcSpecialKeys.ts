// ============================================================================
//  pcSpecialKeys — the PC keyboard's non-typing keys, for the PC-family OSKs
//  ---------------------------------------------------------------------------
//  The keys a PC keyboard of the era has and a phone does not: the edit/nav
//  cluster (Ins Del Home End PgUp PgDn) and the system keys (Print Screen,
//  Scroll Lock, Pause, Break). They ride moreRows — the OS tab's extra rows —
//  never a base row: the base rows are budgeted for landscape.
//
//  WHICH profile gets WHICH key is an era and a backend question, decided in
//  keyboardProfiles.data.pc.ts. The wire facts every choice there leans on:
//    - Print → 0xE037, Pause → 0xE046 (guestQuirks). On a QEMU station the
//      emulated i8042 turns those into the real sequences, modifier-aware
//      (Alt+PrtSc is SysRq 0x54, Ctrl+Pause is Break E0 46) — see the comment
//      on the KEYSYM_TO_SCANCODE rows.
//    - NOT every backend has Pause. The es40 ctlsock (w2kalpha) and the X11
//      us-layout table (x11test stations such as vision) carry no 0xE046 row,
//      so a Pause or Break key there would be silently dead. Those stations
//      get a profile built WITHOUT them (`withoutPause`), never a dead button.
// ============================================================================

import type { KeyDef, KeyRow, KeyboardProfile } from './keyTypes';
import { XK } from '../../three/useStreamControl';
import { tap, chord } from './keyboardProfiles';

/** The six-key edit/navigation cluster above the arrows. */
export const EDIT_NAV: KeyRow = [
  tap('ins', 'Ins', XK.Insert, { hint: 'Insert' }),
  tap('del', 'Del', XK.Delete, { hint: 'Delete' }),
  tap('home', 'Home', XK.Home),
  tap('end', 'End', XK.End),
  tap('pgup', 'PgUp', XK.Prior, { hint: 'Page Up' }),
  tap('pgdn', 'PgDn', XK.Next, { hint: 'Page Down' }),
];

export const prtsc = (hint: string): KeyDef => tap('prtsc', 'PrtSc', XK.Print, { hint });
export const SCRLK = tap('scrlk', 'ScrLk', XK.Scroll_Lock, { hint: 'Scroll Lock' });
export const PAUSE = tap('pause', 'Pause', XK.Pause, { hint: 'Pause — halts scrolling output until the next key' });
/** Ctrl+Pause IS the Break key on an enhanced keyboard (it sends E0 46). */
export const BREAK = chord('break', 'Break', XK.Control_L, XK.Pause, 'Ctrl+Break — interrupts the running program');
/** Alt+PrtSc: Windows copies the ACTIVE WINDOW (not the screen) to the clipboard. */
export const ALT_PRTSC = chord('alt-prtsc', 'Alt+PrtSc', XK.Alt_L, XK.Print, 'Copy the active window to the clipboard');

const PAUSE_IDS = new Set(['pause', 'break']);

/** The same profile minus Pause and Break, for a backend that cannot send them. */
export const withoutPause = (p: KeyboardProfile, family: string): KeyboardProfile => ({
  family,
  rows: p.rows,
  moreRows: (p.moreRows ?? [])
    .map((r) => r.filter((d) => !PAUSE_IDS.has(d.id)))
    .filter((r) => r.length > 0),
});
