import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { MACHINE_PRINTERS } from '../hall/machinePrinters';
import { RoomPrinters, type Printing } from './hear';
import { goesOn, kitNames } from './kits';

const param = () => ({ value: 0, setValueAtTime: vi.fn(), setTargetAtTime: vi.fn(), linearRampToValueAtTime: vi.fn() });
const sources: { loop: boolean; start: ReturnType<typeof vi.fn>; stop: ReturnType<typeof vi.fn>; playbackRate: { value: number } }[] = [];
const contexts: FakeContext[] = [];
class FakeContext {
  state = 'running';
  currentTime = 0;
  destination = {};
  panners: { pan: ReturnType<typeof param> }[] = [];
  constructor() { contexts.push(this); }
  private node = <T extends object>(more: T) => Object.assign({ connect: (to: unknown) => to }, more);
  createGain() { return this.node({ gain: param() }); }
  createStereoPanner() { const one = this.node({ pan: param() }); this.panners.push(one); return one; }
  createBiquadFilter() { return this.node({ type: '', frequency: param() }); }
  createBufferSource() {
    const one = this.node({ loop: false, start: vi.fn(), stop: vi.fn(), playbackRate: param() });
    sources.push(one);
    return one;
  }
  decodeAudioData() { return Promise.resolve({}); }
  close() { this.state = 'closed'; return Promise.resolve(); }
}

const printer = (station: string) => MACHINE_PRINTERS.filter((one) => one.station === station);

describe('a printer that prints', () => {
  let at: ReturnType<Printing> = null;
  let room: RoomPrinters;
  const stand = (station: string) => { room = new RoomPrinters(printer(station), () => at); };
  beforeEach(() => {
    vi.useFakeTimers();
    [sources.length, contexts.length, at] = [0, 0, null];
    vi.stubGlobal('window', { setInterval, clearInterval });
    vi.stubGlobal('AudioContext', FakeContext);
    vi.stubGlobal('fetch', () => Promise.resolve({ ok: true, arrayBuffer: () => Promise.resolve(new ArrayBuffer(0)) }));
  });
  afterEach(() => { room.end(); vi.useRealTimers(); vi.unstubAllGlobals(); });

  it('is heard from its place for as long as its paper moves', async () => {
    stand('cbm8032');
    room.press();
    await vi.advanceTimersByTimeAsync(300);
    expect(sources).toHaveLength(0);
    at = { far: 2, right: 1 };
    await vi.advanceTimersByTimeAsync(300);
    expect(sources).toHaveLength(1);
    expect(sources[0].loop).toBe(true);
    expect(sources[0].start).toHaveBeenCalled();
    expect(contexts[0].panners[0].pan.setTargetAtTime).toHaveBeenLastCalledWith(0.8, 0, expect.anything());
    at = null;
    await vi.advanceTimersByTimeAsync(300);
    expect(sources[0].stop).toHaveBeenCalled();
  });

  it('makes no sound before something was pressed', async () => {
    stand('cbm8032');
    at = { far: 2, right: 0 };
    await vi.advanceTimersByTimeAsync(1000);
    expect(contexts).toHaveLength(0);
  });

  it('is cut off when the sound is turned off or the room is left', async () => {
    stand('cbm8032');
    room.press();
    at = { far: 2, right: 0 };
    await vi.advanceTimersByTimeAsync(300);
    room.end();
    expect(contexts[0].state).toBe('closed');
    await vi.advanceTimersByTimeAsync(1000);
    expect(sources).toHaveLength(1);
  });

  it('runs down by itself after the last sheet of a laser printer', async () => {
    stand('star');
    room.press();
    at = { far: 2, right: 0 };
    await vi.advanceTimersByTimeAsync(300);
    at = null;
    await vi.advanceTimersByTimeAsync(1000);
    expect(sources).toHaveLength(1);
    expect(sources[0].loop).toBe(false);
    expect(sources[0].stop).not.toHaveBeenCalled();
  });
});

describe('the recordings', () => {
  it('are there for every printer, and none is left over', () => {
    expect([...new Set(MACHINE_PRINTERS.map(({ sound }) => sound.kit))].sort()).toEqual(kitNames().sort());
  });
  it('let no two printers sound the same', () => {
    const sounds = MACHINE_PRINTERS.map(({ sound }) => `${sound.kit} ${sound.rate ?? 1}`);
    expect(new Set(sounds).size).toBe(sounds.length);
  });
  it('go on where the paper runs, and end by themselves where a sheet falls', () => {
    for (const { kind, sound } of MACHINE_PRINTERS) expect(goesOn(sound.kit)).toBe(kind !== 'tray');
  });
});
