import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import type { Motion } from '../../three/streamClient/drives';
import { MachineDrives } from './machine';
import type { Voice } from './voice';

const seek = (ms: number, from: number, to: number): Motion => ({ ms, drive: 'hd', what: 'seek', from, to });
const words = (...on: string[]) => ({ by: 'qemu', has: ['hd', 'fd0'], on, open: [] });

describe('the drives of a machine', () => {
  let now = 100;
  const voice = { turn: vi.fn(), step: vi.fn(), seek: vi.fn(), tray: vi.fn() };
  const made = () => new MachineDrives(() => now, () => voice as unknown as Voice, () => 0.5);
  const pass = (ms: number) => { now += ms / 1000; vi.advanceTimersByTime(ms); };
  beforeEach(() => {
    vi.useFakeTimers();
    vi.stubGlobal('window', globalThis);
    vi.clearAllMocks();
    now = 100;
  });
  afterEach(() => { vi.useRealTimers(); vi.unstubAllGlobals(); });

  it('keep the rhythm of the machine, also when a record was overtaken', () => {
    const drives = made();
    drives.take([seek(5020, 3, 9), seek(5033, 9, 1)]);
    pass(10);
    drives.take([seek(5000, 0, 3)]);
    pass(40);
    const at = voice.seek.mock.calls.map(([when]) => when as number);
    expect(voice.seek.mock.calls.map(([, from]) => from as number)).toEqual([0, 3, 9]);
    expect(at[1] - at[0]).toBeCloseTo(0.02);
    expect(at[2] - at[1]).toBeCloseTo(0.013);
    pass(500);
    drives.take([seek(5545, 1, 2)]);
    pass(40);
    expect((voice.seek.mock.calls[3][0] as number) - at[0]).toBeCloseTo(0.545);
  });

  it('start anew when the machine was put back to an earlier time', () => {
    const drives = made();
    drives.take([seek(900_000, 0, 3)]);
    pass(40);
    drives.take([seek(20, 3, 0)]);
    pass(40);
    expect(voice.seek.mock.calls[1][0]).toBeCloseTo(now + 0.03);
  });

  it('are heard by their lamps while nobody tells their motions', () => {
    const drives = made();
    drives.show(words());
    expect(voice.turn).toHaveBeenCalledExactlyOnceWith(expect.anything(), true, true);
    drives.show(words('hd'));
    pass(300);
    const heads = voice.seek.mock.calls.length;
    expect(heads).toBeGreaterThan(2);
    drives.show(words());
    pass(300);
    expect(voice.seek).toHaveBeenCalledTimes(heads);
    drives.show(words('hd'));
    drives.take([seek(20, 3, 0)]);
    pass(40);
    voice.seek.mockClear();
    pass(1000);
    expect(voice.seek).not.toHaveBeenCalled();
  });

  it('let a diskette turn on for a moment, and come to rest when one leaves', () => {
    const drives = made();
    drives.show(words('fd0'));
    drives.show(words());
    voice.turn.mockClear();
    pass(1000);
    expect(voice.turn).not.toHaveBeenCalled();
    pass(600);
    expect(voice.turn).toHaveBeenCalledExactlyOnceWith(expect.anything(), false, false);
    drives.show(null);
    expect(voice.turn).toHaveBeenCalledTimes(2);
    pass(5000);
    expect(voice.turn).toHaveBeenCalledTimes(2);
  });

  it('let the tray be heard when it moves, not when it was out already', () => {
    const drives = made();
    const cd = (...open: string[]) => ({ by: 'qemu', has: ['cd'], on: [], open });
    drives.show(cd('cd'));
    expect(voice.tray).not.toHaveBeenCalled();
    drives.show(cd());
    expect(voice.tray).toHaveBeenLastCalledWith(expect.anything(), false);
    drives.show(cd('cd'));
    expect(voice.tray).toHaveBeenLastCalledWith(expect.anything(), true);
    expect(voice.tray).toHaveBeenCalledTimes(2);
  });

  it('take up what turned while the recordings were fetched', () => {
    let there: Voice | null = null;
    const drives = new MachineDrives(() => now, () => there);
    drives.take([{ ms: 0, drive: 'fd0', what: 'motor', on: true }]);
    pass(40);
    there = voice as unknown as Voice;
    drives.arrived('fd0');
    expect(voice.turn).toHaveBeenCalledExactlyOnceWith(expect.anything(), true, true);
  });
});
