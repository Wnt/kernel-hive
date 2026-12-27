import { Group, Ray, Vector3 } from 'three';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import type { RuntimeVMManifestEntry } from '../../types';
import type { StreamClientConfig } from '../../three/streamClient/types';
import type { ExactModels } from './exact';
import type { HallMachine } from './place';

const made: Client[] = [];
class Client {
  audioPlayer = { place: vi.fn() };
  setAudioEnabled = vi.fn();
  dispose = vi.fn();
  connect = vi.fn(() => Promise.resolve());
  constructor(readonly cfg: StreamClientConfig) { made.push(this); }
}
vi.mock('../../three/streamClient', () => ({ StreamClient: Client }));
vi.mock('../../three/streamTransportSelect', () => ({ usesWebRtcFallback: () => false }));
vi.mock('../../three/archetypeRegistry', () => ({ bindingFromManifest: () => ({ transport: 'streamhost' }) }));
vi.mock('../../three/streamSignal', () => ({ streamhostSignalFor: () => '/signal/atarist.json' }));

const { heardFrom, listenToStation } = await import('./liveStream');
const { Touch } = await import('./touch');
const vm = { id: 'atarist' } as RuntimeVMManifestEntry;

describe('where a machine is heard from', () => {
  it('is half as loud at twice the distance, and never louder than beside it', () => {
    const at = (far: number) => heardFrom({ far, right: 0 }).level;
    expect(at(0)).toBe(at(1));
    expect(at(8)).toBeCloseTo(at(4) / 2);
  });

  it('is the side of the visitor it stands on', () => {
    const holder = new Group();
    holder.position.set(3, 0, 0);
    const ray = new Ray(new Vector3(), new Vector3(0, 0, -1));
    const middle = (at: [number, number] | null) => { expect(at).toBeNull(); return ray; };
    const touch = new Touch({} as ExactModels, () => ({ holder }) as HallMachine, middle, () => {});
    expect(touch.toMachine(3, 'atarist')).toEqual({ far: 3, right: expect.closeTo(1) });
    ray.direction.set(0, 0, 1);
    expect(touch.toMachine(3, 'atarist')?.right).toBeCloseTo(-1);
  });
});

describe('the sound of a machine in the room', () => {
  let page: EventTarget;
  beforeEach(() => {
    vi.useFakeTimers();
    made.length = 0;
    page = Object.assign(new EventTarget(), { setTimeout, clearTimeout, setInterval, clearInterval });
    vi.stubGlobal('window', page);
    vi.stubGlobal('navigator', {});
  });
  afterEach(() => { vi.useRealTimers(); vi.unstubAllGlobals(); });

  it('starts with the first press, and only watches', () => {
    const stop = listenToStation(vm, () => ({ far: 2, right: 0 }));
    expect(made[0].cfg).toMatchObject({ aside: true, signalEndpoint: '/signal/atarist.json?watch=1' });
    expect(made[0].setAudioEnabled).not.toHaveBeenCalled();
    page.dispatchEvent(new Event('keydown'));
    expect(made[0].setAudioEnabled).toHaveBeenCalledWith(true);
    stop();
    expect(made[0].dispose).toHaveBeenCalled();
  });

  it('is silent while one sits at the machine, on the same session', () => {
    let sits = true;
    const stop = listenToStation(vm, () => (sits ? null : { far: 1, right: 0 }));
    expect(made[0].audioPlayer.place).toHaveBeenLastCalledWith(0, 0);
    sits = false;
    vi.advanceTimersByTime(200);
    expect(made[0].audioPlayer.place).toHaveBeenLastCalledWith(0.8, 0);
    expect(made).toHaveLength(1);
    stop();
  });

  it('comes back after the station was restarted, and not after one has left', () => {
    const stop = listenToStation(vm, () => null);
    made[0].cfg.onState?.(false, 'closed', null);
    expect(made[0].dispose).toHaveBeenCalled();
    vi.advanceTimersByTime(5000);
    expect(made).toHaveLength(2);
    stop();
    made[1].cfg.onState?.(false, 'disposed', null);
    vi.advanceTimersByTime(120_000);
    expect(made).toHaveLength(2);
  });
});
