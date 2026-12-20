// The PC keyboard's non-typing keys, per profile family, and what each one puts
// on the wire. Two questions, kept apart: WHICH profile carries a key (an era
// and backend decision — keyboardProfiles.data.pc.ts) and WHAT scancode it
// sends (guestQuirks). A key that is present but resolves to the wrong code is
// as dead as one that is missing.
import { describe, expect, it } from 'vitest';

import { codeToScancode, keysymToScancode } from '../../three/guestQuirks';
import { keysymFromKeyboardEvent } from '../../three/streamClient/keysym';
import { XK } from '../../three/useStreamControl';
import { OS_FAMILY, type Family } from './keyboardProfiles';
import { PROFILES, keyboardProfileFor } from './keyboardProfiles.data';
import type { KeyDef, KeyboardProfile } from './keyTypes';

const defs = (p: KeyboardProfile): KeyDef[] => [...p.rows, ...(p.moreRows ?? [])].flat();
const ids = (p: KeyboardProfile): Set<string> => new Set(defs(p).map((d) => d.id));
const def = (p: KeyboardProfile, id: string): KeyDef => {
  const d = defs(p).find((k) => k.id === id);
  if (!d) throw new Error(`${p.family}: no key '${id}'`);
  return d;
};
/** The wire scancodes a key sends, in order, downs only (what the guest is TOLD). */
const wireDowns = (d: KeyDef): number[] =>
  (d.action === 'macro' ? (d.steps ?? []).filter((s) => s.down).map((s) => s.keysym) : [d.keysym ?? -1])
    .map((ks) => keysymToScancode(ks) ?? -1);

const EDIT = ['ins', 'del', 'home', 'end', 'pgup', 'pgdn'];
const SYS = ['prtsc', 'scrlk', 'pause', 'break'];

describe('which families carry the PC special keys', () => {
  it('windows: PrtSc/ScrLk/Pause/Break, the edit cluster, Win, Menu and the one-tap combos', () => {
    const k = ids(PROFILES.windows);
    for (const id of [...SYS, ...EDIT, 'win', 'menu', 'cad', 'alt-tab', 'alt-f4', 'ctrl-esc', 'alt-prtsc']) {
      expect(k.has(id), `windows lacks ${id}`).toBe(true);
    }
  });

  it('every windows station gets the windows profile, w2kalpha the es40 cut without Pause/Break', () => {
    for (const st of ['win95', 'win98se', 'win2000', 'winxp', 'reactos', 'nt4', 'magiccap', 'win11']) {
      expect(keyboardProfileFor(st), st).toBe(PROFILES.windows);
    }
    const alpha = ids(keyboardProfileFor('w2kalpha'));
    expect(alpha.has('prtsc') && alpha.has('alt-prtsc') && alpha.has('win')).toBe(true);
    expect(alpha.has('pause') || alpha.has('break'), 'es40 ctlsock has no Pause row').toBe(false);
  });

  it('win3x: PrtSc and Alt+PrtSc (the 3.x Clipboard has both), but no Win/Menu key', () => {
    const k = ids(PROFILES.win3x);
    for (const id of [...SYS, ...EDIT, 'alt-prtsc']) expect(k.has(id), `win3x lacks ${id}`).toBe(true);
    expect(k.has('win') || k.has('menu'), 'Win/Menu keys predate nothing on Windows 3.x').toBe(false);
  });

  it('no Win key before 1995: dos, os2, win3x, xenix, linux-tty and pc carry none', () => {
    for (const f of ['dos', 'dos-xt', 'os2', 'win3x', 'xenix', 'linux-tty', 'pc'] as Family[]) {
      const k = ids(PROFILES[f]);
      expect(k.has('win'), `${f} has a Win key`).toBe(false);
    }
  });

  it('dos and os2: Pause, Break, ScrLk and the edit cluster, but no Print Screen (it prints)', () => {
    for (const f of ['dos', 'os2'] as Family[]) {
      const k = ids(PROFILES[f]);
      for (const id of ['scrlk', 'pause', 'break', ...EDIT]) expect(k.has(id), `${f} lacks ${id}`).toBe(true);
      expect(k.has('prtsc'), `${f}: PrtSc goes to a printer that is not there`).toBe(false);
    }
  });

  it('vision is dos without Pause/Break (83-key XT keyboard; x11test has no Pause row)', () => {
    const k = ids(keyboardProfileFor('vision'));
    expect(OS_FAMILY.vision).toBe('dos-xt');
    for (const id of ['scrlk', ...EDIT]) expect(k.has(id)).toBe(true);
    expect(k.has('pause') || k.has('break')).toBe(false);
  });

  it('linux-tty, xenix and the pc desktops gain the edit cluster; pc also PrtSc', () => {
    for (const f of ['linux-tty', 'xenix', 'pc'] as Family[]) {
      const k = ids(PROFILES[f]);
      for (const id of EDIT) expect(k.has(id), `${f} lacks ${id}`).toBe(true);
    }
    expect(ids(PROFILES.pc).has('prtsc')).toBe(true);
    for (const st of ['beos', 'haiku', 'ubuntu', 'redhat62', 'freebsd411', 'serenityos']) {
      expect(OS_FAMILY[st], st).toBe('pc');
    }
  });

  it('special keys ride moreRows (the OS tab), never the landscape-budgeted base rows', () => {
    for (const f of ['windows', 'win3x', 'dos', 'os2', 'pc', 'linux-tty', 'xenix'] as Family[]) {
      const base = new Set(PROFILES[f].rows.flat().map((d) => d.id));
      for (const id of [...SYS, ...EDIT, 'alt-prtsc']) expect(base.has(id), `${f}: ${id} in a base row`).toBe(false);
    }
  });

  it('non-PC families are untouched', () => {
    for (const f of ['amiga', 'classicmac', 'suncde', 'atarist', 'nokia9300', 'generic'] as Family[]) {
      const k = ids(PROFILES[f]);
      for (const id of ['prtsc', 'pause', 'break', 'alt-prtsc', 'pgup']) {
        expect(k.has(id), `${f} gained ${id}`).toBe(false);
      }
    }
  });
});

describe('the special keys put the right scancode on the wire', () => {
  const w = PROFILES.windows;
  it('PrtSc → 0xE037 (QEMU qcode print), Pause → 0xE046 (qcode pause)', () => {
    expect(keysymToScancode(XK.Print)).toBe(0xe037);
    expect(keysymToScancode(XK.Pause)).toBe(0xe046);
    expect(wireDowns(def(w, 'prtsc'))).toEqual([0xe037]);
    expect(wireDowns(def(w, 'pause'))).toEqual([0xe046]);
  });

  it('Break is Ctrl held across Pause; Alt+PrtSc is Alt held across PrtSc', () => {
    expect(wireDowns(def(w, 'break'))).toEqual([0x1d, 0xe046]);
    expect(wireDowns(def(w, 'alt-prtsc'))).toEqual([0x38, 0xe037]);
  });

  it('ScrLk, Win, Menu and the edit cluster', () => {
    expect(wireDowns(def(w, 'scrlk'))).toEqual([0x46]);
    expect(wireDowns(def(w, 'win'))).toEqual([0xe05b]);
    expect(wireDowns(def(w, 'menu'))).toEqual([0xe05d]);
    expect(EDIT.map((id) => wireDowns(def(w, id))[0])).toEqual([0xe052, 0xe053, 0xe047, 0xe04f, 0xe049, 0xe051]);
  });

  it('Ctrl+Esc, Alt+Tab, Alt+F4 and Ctrl+Alt+Del', () => {
    expect(wireDowns(def(w, 'ctrl-esc'))).toEqual([0x1d, 0x01]);
    expect(wireDowns(def(w, 'alt-tab'))).toEqual([0x38, 0x0f]);
    expect(wireDowns(def(w, 'alt-f4'))).toEqual([0x38, 0x3e]);
    expect(wireDowns(def(w, 'cad'))).toEqual([0x1d, 0x38, 0xe053]);
  });
});

describe('a physical PrtSc/Pause reaches the same codes', () => {
  it('KeyboardEvent key and code both resolve', () => {
    expect(keysymToScancode(keysymFromKeyboardEvent({ key: 'PrintScreen' }) ?? -1)).toBe(0xe037);
    expect(keysymToScancode(keysymFromKeyboardEvent({ key: 'Pause' }) ?? -1)).toBe(0xe046);
    expect(codeToScancode('PrintScreen')).toBe(0xe037);
    // No e.code row for Pause: the positional path falls back to sendKey(XK.Pause),
    // and CODE_TO_SCANCODE is the vocabulary vice-keymap.py's table must cover.
    expect(codeToScancode('Pause')).toBeNull();
  });
});
