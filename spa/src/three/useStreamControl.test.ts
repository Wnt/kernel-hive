// Regression coverage for the stuck-key class of bug found in production
// (clientlog.jsonl session 6a888f3d): a key's RELEASE must send the SAME
// scancode its PRESS did, from the physical KeyboardEvent.code — never one
// re-resolved from KeyboardEvent.key, which can already have changed character
// by the time the keyup arrives. See docs/lab/INPUT-DEBUGGING.md and
// createStreamController's sendCharEvent/sendKeyEvent in useStreamControl.ts.
//
// This project's vitest config runs plain Node (no jsdom — see vitest.config.ts),
// and createStreamController's stats poll reaches for `window.setInterval`
// unconditionally. Rather than pull the DOM-heavy environment in for one file,
// stub the couple of timer methods it needs onto a fake `window` and fake the
// clock underneath them, same as any other Node-only timer test.
import { describe, expect, it, vi, beforeEach, afterEach } from 'vitest';
import { createStreamController } from './useStreamControl';
import type { StreamClient } from './streamClient';

vi.mock('../analytics', () => ({ reach: vi.fn() }));
import { reach } from '../analytics';

const noMods = () => false;

beforeEach(() => {
  vi.useFakeTimers();
  vi.stubGlobal('window', {
    setInterval: (...a: Parameters<typeof setInterval>) => setInterval(...a),
    clearInterval: (id: Parameters<typeof clearInterval>[0]) => clearInterval(id),
    setTimeout: (...a: Parameters<typeof setTimeout>) => setTimeout(...a),
  });
  vi.mocked(reach).mockClear();
});

afterEach(() => {
  vi.unstubAllGlobals();
  vi.useRealTimers();
});

function fakeClient() {
  const scancodes: { code: number; down: boolean }[] = [];
  const c = {
    isConnected: () => true,
    getBannerState: () => 'good',
    getExitReason: () => null,
    getFrameStalled: () => false,
    getLastDecodeError: () => null,
    isAudioEnabled: () => false,
    setAudioEnabled: () => {},
    getStats: () => ({}),
    getMetrics: () => null,
    tickStats: () => {},
    sendKeyScancode: (code: number, down: boolean) => { scancodes.push({ code, down }); },
    sendMoveAbs: () => {},
    sendMoveRel: () => {},
    sendRehomeHint: () => {},
    sendButton: () => {},
    sendWheel: () => {},
    moveWireSnapshot: () => ({ sent: 0, rejected: 0, desiredSizeMin: null }),
  } as unknown as StreamClient;
  return { c, scancodes };
}

function makeHandle() {
  const { c, scancodes } = fakeClient();
  const { handle } = createStreamController(c, { getResolution: () => ({ w: 640, h: 480 }) });
  return { handle, scancodes };
}

describe('sendKeyEvent — stuck-key regression (session 6a888f3d)', () => {
  it('releases the SAME scancode the press sent (Shift+/ => "?"), even when ' +
     'the keyup event reports a different character than the keydown did', () => {
    const { handle, scancodes } = makeHandle();

    // Shift down.
    handle.sendKeyEvent({ key: 'Shift', code: 'ShiftLeft', getModifierState: noMods }, true);
    // '/' pressed WHILE Shift is held: the browser resolves e.key to '?'.
    handle.sendKeyEvent({ key: '?', code: 'Slash', getModifierState: noMods }, true);
    // Shift released.
    handle.sendKeyEvent({ key: 'Shift', code: 'ShiftLeft', getModifierState: noMods }, false);
    // '/' released — but by now e.key has already flipped to '=' (Shift is up),
    // exactly the ordering hazard from clientlog.jsonl session 6a888f3d.
    handle.sendKeyEvent({ key: '=', code: 'Slash', getModifierState: noMods }, false);

    expect(scancodes).toEqual([
      { code: 0x2a, down: true },  // Shift make
      { code: 0x35, down: true },  // '/' make (SLASH)
      { code: 0x2a, down: false }, // Shift break
      { code: 0x35, down: false }, // '/' break — the fix: same scancode as the press
    ]);
    // The bug sent a break for '=' (0x0d, EQUALS) instead — must never appear.
    expect(scancodes.some((s) => s.code === 0x0d)).toBe(false);
    // A correctly paired release is not an "orphan".
    expect(reach).not.toHaveBeenCalledWith('station.key.orphanedRelease', 'auto');
  });

  it('still holds a plain letter for repeat/gaming (Shift not involved at all)', () => {
    const { handle, scancodes } = makeHandle();
    handle.sendKeyEvent({ key: 'a', code: 'KeyA', getModifierState: noMods }, true);
    handle.sendKeyEvent({ key: 'a', code: 'KeyA', getModifierState: noMods }, false);
    expect(scancodes).toEqual([
      { code: 0x1e, down: true },
      { code: 0x1e, down: false },
    ]);
  });
});

describe('sendKeyEvent — dead keys / non-ASCII fall back to the positional path', () => {
  it('ä (no ASCII scancode) is forwarded via KeyboardEvent.code, unchanged', () => {
    const { handle, scancodes } = makeHandle();
    // 'Quote' is a real set1-mapped code; the character 'ä' has no ASCII entry,
    // so sendCharEvent must decline and the positional path must take over.
    handle.sendKeyEvent({ key: 'ä', code: 'Quote', getModifierState: noMods }, true);
    handle.sendKeyEvent({ key: 'ä', code: 'Quote', getModifierState: noMods }, false);
    expect(scancodes).toEqual([
      { code: 0x28, down: true },  // Quote
      { code: 0x28, down: false },
    ]);
  });
});

describe('sendKeyEvent — tappedCodes (Shift-toggling symbol taps) unchanged', () => {
  it('a symbol needing a Shift TOGGLE is a self-contained tap; its keyup is swallowed', () => {
    const { handle, scancodes } = makeHandle();
    // '1' held down, no Shift: pressing '!' (Shift+1) must tap Shift, tap '1', restore.
    handle.sendKeyEvent({ key: '!', code: 'Digit1', getModifierState: noMods }, true);
    expect(scancodes).toEqual([
      { code: 0x2a, down: true },  // synthetic Shift make
      { code: 0x02, down: true },  // '1' make
      { code: 0x02, down: false }, // '1' break
      { code: 0x2a, down: false }, // synthetic Shift break
    ]);
    scancodes.length = 0;
    // The paired keyup must be swallowed — no further wire traffic at all.
    handle.sendKeyEvent({ key: '!', code: 'Digit1', getModifierState: noMods }, false);
    expect(scancodes).toEqual([]);
  });
});

describe('sendKeyEvent — suppressedMods (AltGr composing modifiers) unchanged', () => {
  it('swallows AltRight down+up while AltGraph is active', () => {
    const { handle, scancodes } = makeHandle();
    handle.sendKeyEvent({ key: 'Alt', code: 'AltRight', getModifierState: (k) => k === 'AltGraph' }, true);
    handle.sendKeyEvent({ key: 'Alt', code: 'AltRight', getModifierState: (k) => k === 'AltGraph' }, false);
    expect(scancodes).toEqual([]);
  });
});

describe('sendKeyEvent — nothing a visitor pressed stays down', () => {
  type Edge = [code: string, key: string, down: boolean, mods?: string];
  const run = (edges: Edge[]) => {
    const { handle, scancodes } = makeHandle();
    for (const [code, key, down, mods = ''] of edges) {
      handle.sendKeyEvent({ key, code, getModifierState: (m) => mods.split(' ').includes(m) }, down);
    }
    const stuck = new Set<number>();
    for (const s of scancodes) { if (s.down) stuck.add(s.code); else stuck.delete(s.code); }
    return { scancodes, stuck: [...stuck] };
  };

  it('a symbol key that repeats after Shift came up (Finnish Shift+7)', () => {
    expect(run([
      ['ShiftLeft', 'Shift', true], ['Digit7', '/', true], ['ShiftLeft', 'Shift', false],
      ['Digit7', '7', true], ['Digit7', '7', false],
    ]).stuck).toEqual([]);
  });

  it('a held key that Shift turns into a symbol as it repeats', () => {
    expect(run([
      ['Digit7', '7', true], ['ShiftLeft', 'Shift', true], ['Digit7', '/', true],
      ['Digit7', '/', false], ['ShiftLeft', 'Shift', false],
    ]).stuck).toEqual([]);
    expect(run([
      ['Backslash', "'", true], ['ShiftLeft', 'Shift', true], ['Backslash', '*', true],
      ['Backslash', '*', false], ['ShiftLeft', 'Shift', false],
    ]).stuck).toEqual([]);
  });

  it('Ctrl+A on a French keyboard, Ctrl let go of first', () => {
    expect(run([
      ['ControlLeft', 'Control', true, 'Control'], ['KeyQ', 'a', true, 'Control'],
      ['ControlLeft', 'Control', false], ['KeyQ', 'a', false],
    ]).stuck).toEqual([]);
  });

  it("Windows' Ctrl under AltGr, pressed before the AltGraph flag is up", () => {
    expect(run([
      ['ControlLeft', 'Control', true, 'Control'], ['AltRight', 'AltGraph', true, 'AltGraph'],
      ['ControlLeft', 'Control', false, 'AltGraph'], ['AltRight', 'AltGraph', false],
    ]).stuck).toEqual([]);
  });

  it('Cmd+C on a Mac, which never reports the C coming up', () => {
    vi.stubGlobal('navigator', { platform: 'MacIntel' });
    expect(run([
      ['ShiftLeft', 'Shift', true], ['MetaLeft', 'Meta', true, 'Meta'], ['KeyC', 'c', true, 'Meta'],
      ['MetaLeft', 'Meta', false],
    ]).stuck).toEqual([0x2a]); // Shift is still held, and does report
  });

  it("a Mac's Caps Lock: one press of the key when it goes on, one when it goes off", () => {
    vi.stubGlobal('navigator', { platform: 'MacIntel' });
    const press = [{ code: 0x3a, down: true }, { code: 0x3a, down: false }];
    expect(run([['CapsLock', 'CapsLock', true]]).scancodes).toEqual(press);
    expect(run([['CapsLock', 'CapsLock', false]]).scancodes).toEqual(press);
  });

  it("a PC's Caps Lock, which goes down and comes up like any key: one press", () => {
    vi.stubGlobal('navigator', { platform: 'Linux x86_64' });
    expect(run([['CapsLock', 'CapsLock', true], ['CapsLock', 'CapsLock', false]]).scancodes)
      .toEqual([{ code: 0x3a, down: true }, { code: 0x3a, down: false }]);
  });
});

describe('station.key.orphanedRelease probe', () => {
  it('counts a keyup whose physical code was never recorded as pressed', () => {
    const { handle, scancodes } = makeHandle();
    // A bare keyup for a modifier that was never seen down (e.g. focus moved
    // mid-chord) — positional path, no prior keydown recorded anywhere.
    handle.sendKeyEvent({ key: 'Control', code: 'ControlRight', getModifierState: noMods }, false);
    expect(scancodes.length).toBe(1);
    expect(scancodes[0].down).toBe(false);
    expect(reach).toHaveBeenCalledWith('station.key.orphanedRelease', 'auto');
  });
});

describe('station.key.stuckAtSessionEnd probe', () => {
  it('fires when dispose() finds keys still recorded down, and releases them', () => {
    const { handle, scancodes } = makeHandle();
    handle.sendKeyEvent({ key: 'a', code: 'KeyA', getModifierState: noMods }, true);
    // No matching keyup — the tab died mid-chord.
    scancodes.length = 0;
    handle.dispose();
    expect(reach).toHaveBeenCalledWith('station.key.stuckAtSessionEnd', 'auto');
    expect(scancodes).toEqual([{ code: 0x1e, down: false }]); // releaseAllKeys cleaned it up
  });

  it('dispose() lets go of a mouse button that is still down, and only of that', () => {
    const { c } = fakeClient();
    const sent = vi.spyOn(c, 'sendButton');
    const { handle } = createStreamController(c, { getResolution: () => ({ w: 640, h: 480 }) });
    handle.sendMouseButton(0, true, 5, 6);
    handle.sendMouseButton(2, true, 5, 6);
    handle.sendMouseButton(2, false, 5, 6);
    handle.dispose();
    expect(sent.mock.calls.slice(3).map(([button, down]) => [button, down])).toEqual([[0, false]]);
  });

  it('does not fire when every key was released before dispose()', () => {
    const { handle } = makeHandle();
    handle.sendKeyEvent({ key: 'a', code: 'KeyA', getModifierState: noMods }, true);
    handle.sendKeyEvent({ key: 'a', code: 'KeyA', getModifierState: noMods }, false);
    handle.dispose();
    expect(reach).not.toHaveBeenCalledWith('station.key.stuckAtSessionEnd', 'auto');
  });
});

describe('holdKeyboard (a typist is keying into the guest)', () => {
  const key = (code: string, key_: string) => ({ key: key_, code, getModifierState: noMods });
  const SHIFT = 0x2a;

  it('releases keys held at the start, and sends nothing for the visitor during the hold', () => {
    const { handle, scancodes } = makeHandle();
    handle.sendKeyEvent(key('ShiftLeft', 'Shift'), true);
    scancodes.length = 0;
    const resume = handle.holdKeyboard();
    expect(scancodes).toEqual([{ code: SHIFT, down: false }]);
    scancodes.length = 0;
    handle.sendKeyEvent(key('MetaLeft', 'Meta'), true);
    handle.sendKeyEvent(key('KeyS', 's'), true);
    handle.sendKeyEvent(key('KeyS', 's'), false);
    handle.sendKey(0xff0d, true);
    handle.sendKey(0xff0d, false);
    handle.sendKeyEvent(key('Escape', 'Escape'), true);
    expect(scancodes).toEqual([]);
    resume();
  });

  it('resumes after the hold, with no orphan release and no retroactive press', () => {
    const { handle, scancodes } = makeHandle();
    handle.sendKeyEvent(key('ShiftLeft', 'Shift'), true); // held at start
    const resume = handle.holdKeyboard();
    handle.sendKeyEvent(key('MetaLeft', 'Meta'), true);   // pressed during
    scancodes.length = 0;
    resume();
    vi.mocked(reach).mockClear();
    // Both come up after the end, one repeats: all swallowed.
    handle.sendKeyEvent(key('ShiftLeft', 'Shift'), true);
    handle.sendKeyEvent(key('ShiftLeft', 'Shift'), false);
    handle.sendKeyEvent(key('MetaLeft', 'Meta'), false);
    expect(scancodes).toEqual([]);
    expect(reach).not.toHaveBeenCalledWith('station.key.orphanedRelease', 'auto');
    // A fresh press works normally.
    handle.sendKeyEvent(key('KeyA', 'a'), true);
    handle.sendKeyEvent(key('KeyA', 'a'), false);
    expect(scancodes).toEqual([{ code: 0x1e, down: true }, { code: 0x1e, down: false }]);
  });

  it('a key pressed and released inside the hold leaves no trace', () => {
    const { handle, scancodes } = makeHandle();
    const resume = handle.holdKeyboard();
    handle.sendKeyEvent(key('KeyA', 'a'), true);
    handle.sendKeyEvent(key('KeyA', 'a'), false);
    resume();
    handle.sendKeyEvent(key('KeyA', 'a'), true);
    expect(scancodes).toEqual([{ code: 0x1e, down: true }]);
  });

  it('holds nest, and a release function works once', () => {
    const { handle, scancodes } = makeHandle();
    const a = handle.holdKeyboard();
    const b = handle.holdKeyboard();
    a(); a();
    handle.sendKeyEvent(key('KeyA', 'a'), true);
    expect(scancodes).toEqual([]);
    b();
    handle.sendKeyEvent(key('KeyB', 'b'), true);
    expect(scancodes).toEqual([{ code: 0x30, down: true }]);
  });
});
