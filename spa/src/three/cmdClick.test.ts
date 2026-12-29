// Command + click on a Mac is a Unix machine's middle button, and the machine never
// has Command down with it. See cmdClick.ts.
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { MouseChord } from '../input/mouseChord';
import { createStreamController } from './useStreamControl';
import type { StreamClient } from './streamClient';

vi.mock('../analytics', () => ({ reach: vi.fn() }));
import { reach } from '../analytics';

/** The listeners that read every event's modifiers. */
let heard: ((e: unknown) => void)[] = [];

beforeEach(() => {
  vi.useFakeTimers();
  vi.mocked(reach).mockClear();
  heard = [];
  vi.stubGlobal('window', {
    addEventListener: (_: string, listener: (e: unknown) => void) => { heard.push(listener); },
    setInterval: (...a: Parameters<typeof setInterval>) => setInterval(...a),
    clearInterval: (id: Parameters<typeof clearInterval>[0]) => clearInterval(id),
    setTimeout: (...a: Parameters<typeof setTimeout>) => setTimeout(...a),
  });
});
afterEach(() => { vi.unstubAllGlobals(); vi.useRealTimers(); });

const NAMES: Record<number, string> = { 0xe05b: 'Cmd', 0xe05c: 'CmdR', 0x2e: 'C', 0x2a: 'Shift', 0x1e: 'A' };

function sit(osId = 'redhat62', platform = 'MacIntel') {
  vi.stubGlobal('navigator', { platform });
  const sent: string[] = [];
  const client = {
    isConnected: () => true, getBannerState: () => 'good', getExitReason: () => null,
    getFrameStalled: () => false, getLastDecodeError: () => null, isAudioEnabled: () => false,
    getStats: () => ({}), getMetrics: () => null, tickStats: () => {}, sendMoveAbs: () => {},
    sendKeyScancode: (code: number, down: boolean) => { sent.push(`${down ? '+' : '-'}${NAMES[code] ?? code}`); },
    sendButton: (b: number, down: boolean) => { sent.push(`${down ? '+' : '-'}${b}`); },
  } as unknown as StreamClient;
  const { handle } = createStreamController(client, { getResolution: () => ({ w: 640, h: 480 }), osId });
  const mods = new Set<string>();
  let now = 0;
  const key = (code: string, name: string, down: boolean) => {
    if (name === 'Meta' || name === 'Shift') mods[down ? 'add' : 'delete'](name);
    handle.sendKeyEvent({ key: name, code, timeStamp: ++now, getModifierState: (m) => mods.has(m) }, down);
  };
  /** The Mac took the keyboard: the key is up, and the page was never told. */
  const lose = (name: string) => { mods.delete(name); };
  const move = () => {
    now++;
    for (const l of new Set(heard)) l({ isTrusted: true, timeStamp: now, getModifierState: (m: string) => mods.has(m) });
  };
  const cmd = (down: boolean, code = 'MetaLeft') => key(code, 'Meta', down);
  const pressed = new Set<number>();
  const chord = new MouseChord((b, down, x, y) => handle.sendMouseButton(b, down, x, y), pressed);
  const mouse = (down: boolean, button = 0) => {
    const event = { pointerId: 1, button, buttons: down ? [1, 4, 2][button] : 0, type: down ? 'pointerdown' : 'pointerup' };
    if (down) chord.down(event, 5, 5); else chord.up(event, 5, 5);
  };
  const click = (button = 0) => { mouse(true, button); mouse(false, button); };
  return { handle, sent, key, cmd, mouse, click, pressed, lose, move };
}

describe('Command + click', () => {
  it('is the middle button, and the machine never hears of Command', () => {
    const { cmd, click, sent } = sit();
    cmd(true);
    expect(sent).toEqual([]);
    click();
    cmd(false);
    vi.runOnlyPendingTimers();
    expect(sent).toEqual(['+1', '-1']);
    expect(reach).not.toHaveBeenCalled();
  });

  it('works again and again, held or pressed anew, and a plain click after it is the left button', () => {
    const { cmd, click, sent } = sit();
    cmd(true); click(); click(); cmd(false);
    cmd(true, 'MetaRight'); click(); cmd(false, 'MetaRight');
    click();
    expect(sent).toEqual(['+1', '-1', '+1', '-1', '+1', '-1', '+0', '-0']);
  });

  it('comes up as the middle button when Command is let go of first', () => {
    const { cmd, mouse, sent } = sit();
    cmd(true); mouse(true); cmd(false); mouse(false);
    expect(sent).toEqual(['+1', '-1']);
  });

  it('does not turn a left button that is down already into another one', () => {
    const { cmd, mouse, sent } = sit();
    mouse(true); cmd(true); mouse(false); cmd(false);
    expect(sent.slice(0, 2)).toEqual(['+0', '-0']);
  });

  it('leaves the right and the real middle button alone', () => {
    const { cmd, click, sent } = sit();
    cmd(true); click(2); click(1);
    expect(sent).toEqual(['+2', '-2', '+1', '-1']);
  });

  it('comes up when the window loses the keyboard in the middle of it', () => {
    const { cmd, mouse, handle, pressed, sent } = sit();
    cmd(true); mouse(true);
    handle.releaseAllKeys();
    for (const b of pressed) handle.sendMouseButton(b, false);
    pressed.clear();
    cmd(false); mouse(false);
    mouse(true);
    expect(sent).toEqual(['+1', '-1', '+0']);
  });
});

describe('Command without a click', () => {
  it('still makes a chord with a key, and comes up', () => {
    const { cmd, key, sent } = sit();
    cmd(true); key('KeyC', 'c', true); cmd(false); // a Mac never reports the C coming up
    expect(sent).toEqual(['+Cmd', '+C', '-C', '-Cmd']);
    cmd(true); key('KeyC', 'c', true); cmd(false); // and the next one is the same
    expect(sent.slice(4)).toEqual(['+Cmd', '+C', '-C', '-Cmd']);
  });

  it('is let go of in the machine before a click that follows a chord, and is back for the next chord', () => {
    const { cmd, key, click, sent } = sit();
    cmd(true); key('KeyC', 'c', true); key('KeyC', 'c', false); click();
    key('KeyC', 'c', true); cmd(false);
    vi.runOnlyPendingTimers();
    expect(sent).toEqual(['+Cmd', '+C', '-C', '-Cmd', '+1', '-1', '+Cmd', '+C', '-C', '-Cmd']);
  });

  it('is a tap of the key when it is let go of alone', () => {
    const { cmd, sent } = sit();
    cmd(true); cmd(false);
    expect(sent).toEqual(['+Cmd']);
    vi.advanceTimersByTime(100);
    expect(sent).toEqual(['+Cmd', '-Cmd']);
  });

  it('lets a letter go that the Mac did not report', () => {
    const { cmd, key, sent } = sit();
    key('KeyA', 'a', true); cmd(true); cmd(false);
    expect(sent.slice(0, 2)).toEqual(['+A', '-A']);
  });

  it('is forgotten when the window loses the keyboard, as in Command + Tab', () => {
    const { cmd, handle, click, sent } = sit();
    cmd(true); handle.releaseAllKeys(); cmd(false); click();
    vi.runOnlyPendingTimers();
    expect(sent).toEqual(['+0', '-0']);
  });
});

describe('Command + Shift + 5, whose releases a Mac keeps to itself', () => {
  it('leaves nothing down, and the next click is the left button', () => {
    const { cmd, key, click, lose, move, sent } = sit();
    cmd(true); key('ShiftLeft', 'Shift', true); key('Digit5', '5', true);
    lose('Meta'); lose('Shift'); move();
    for (const name of ['Cmd', 'Shift', '6']) expect(sent.filter((s) => s.slice(1) === name)).toEqual([`+${name}`, `-${name}`]);
    sent.length = 0;
    click();
    expect(sent).toEqual(['+0', '-0']);
  });

  it('a Command that waited alone is no tap, and is forgotten', () => {
    const { cmd, click, lose, move, sent } = sit();
    cmd(true); lose('Meta'); move(); click();
    vi.runOnlyPendingTimers();
    expect(sent).toEqual(['+0', '-0']);
  });

  it('a Command that is down stays the middle button while the mouse moves', () => {
    const { cmd, click, move, sent } = sit();
    cmd(true); move(); click();
    expect(sent).toEqual(['+1', '-1']);
  });
});

describe('everywhere else Command + click is what it was', () => {
  it.each([['win98se', 'MacIntel'], ['macosx', 'MacIntel'], ['redhat62', 'Win32']])('%s from %s', (osId, platform) => {
    const { cmd, click, sent } = sit(osId, platform);
    cmd(true); click(); cmd(false);
    expect(sent).toEqual(['+Cmd', '+0', '-0', '-Cmd']);
  });

  it("the Windows key on a machine's own model is not a Mac's Command", () => {
    const { handle, click, sent } = sit();
    handle.sendKeyEvent({ key: 'MetaLeft', code: 'MetaLeft' }, true);
    click();
    handle.sendKeyEvent({ key: 'MetaLeft', code: 'MetaLeft' }, false);
    expect(sent).toEqual(['+Cmd', '+0', '-0', '-Cmd']);
  });
});
