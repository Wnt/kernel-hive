// The keyup that never came: Command + Shift + 5 on a Mac left Shift down in netbsd14,
// whose window manager then answered no click (2026-12-29). See heldKeys.ts.
import { describe, expect, it } from 'vitest';
import { createHeldKeys } from './heldKeys';

const SHIFT = 0x2a, CTRL = 0x1d;

function hold() {
  const sent: string[] = [];
  const held = createHeldKeys((sc, down) => { sent.push(`${down ? '+' : '-'}${sc}`); });
  const down = (code: string, sc: number, key: string, timeStamp?: number) => {
    held.press(code, sc);
    held.names(code, { key, timeStamp });
  };
  const event = (timeStamp: number, ...mods: string[]) => held.sync({ timeStamp, getModifierState: (m) => mods.includes(m) });
  return { held, sent, down, event };
}

describe('a modifier whose keyup went missing', () => {
  it('comes up with the next event that says it is up, once', () => {
    const { sent, down, event } = hold();
    down('ShiftLeft', SHIFT, 'Shift', 10);
    event(20);
    event(30);
    expect(sent).toEqual([`+${SHIFT}`, `-${SHIFT}`]);
  });

  it('stays down while events say it is down, and for an event older than the press', () => {
    const { sent, down, event } = hold();
    down('ShiftLeft', SHIFT, 'Shift', 10);
    event(9);
    event(20, 'Shift');
    expect(sent).toEqual([`+${SHIFT}`]);
  });

  it('stays down while AltGr is, which hides Ctrl on Windows', () => {
    const { sent, down, event } = hold();
    down('ControlLeft', CTRL, 'Control', 10);
    event(20, 'AltGraph');
    expect(sent).toEqual([`+${CTRL}`]);
  });

  it('leaves the keys on a model and the other keys alone', () => {
    const { sent, down, event } = hold();
    down('ShiftLeft', SHIFT, 'ShiftLeft');
    down('KeyA', 0x1e, 'a', 10);
    event(20);
    expect(sent).toEqual([`+${SHIFT}`, '+30']);
  });

  it('takes the letters of a chord with it when it is Command', () => {
    const { sent, down, event } = hold();
    down('MetaLeft', 0xe05b, 'Meta', 10);
    down('Digit5', 6, '5', 11);
    event(20);
    expect(sent.slice(2)).toEqual(['-6', `-${0xe05b}`]);
  });

  it('is forgotten with a normal release', () => {
    const { held, sent, down, event } = hold();
    down('ShiftLeft', SHIFT, 'Shift', 10);
    held.release('ShiftLeft');
    down('ShiftLeft', SHIFT, 'ShiftLeft');
    event(20);
    expect(sent).toEqual([`+${SHIFT}`, `-${SHIFT}`, `+${SHIFT}`]);
  });
});
