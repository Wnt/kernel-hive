import { Object3D } from 'three';
import { describe, expect, it, vi } from 'vitest';
import { hurries, likely, RoomsAhead, type Door } from './nextRoom';

// Eight doors in a half circle before the entrance, as in the museum.
const doors: Door[] = [[-25, -5], [-21, -14], [-14, -21], [-5, -25], [5, -25], [14, -21], [21, -14], [25, -5]]
  .map(([x, z], i) => ({ part: i + 1, x, z }));

describe('likely', () => {
  it('takes the doors one walks towards', () => {
    expect(likely(doors, [0, 5], 0, 2).sort()).toEqual([4, 5]);
    expect(likely(doors, [0, 0], Math.PI / 2, 2)[0]).toBe(1); // to the left
    expect(likely(doors, [0, 0], -Math.PI / 2, 2)[0]).toBe(8);
  });

  it('takes the nearest when several are ahead', () => {
    expect(likely(doors, [-15, -10], 0.8, 1)).toEqual([2]);
  });

  it('puts the room one was sent to first', () => {
    expect(likely(doors, [0, 5], 0, 3, 8)[0]).toBe(8);
  });
});

describe('hurries', () => {
  const door = new Object3D();
  door.position.set(10, 1.6, 0);
  const veils = [null, door];
  const nothing = [{}, null];

  it('holds while the room one was sent to, or whose door is right there, is on its way', () => {
    expect(hurries([{}, {}], nothing, veils, [0, 0], 1)).toBe(true);
    expect(hurries([{}, {}], nothing, veils, [7, 0])).toBe(true);
    expect(hurries([{}, {}], nothing, veils, [0, 0])).toBe(false); // made ready ahead
  });

  it('ends when the room is there, or did not come', () => {
    expect(hurries([{}, {}], [{}, {}], veils, [7, 0], 1)).toBe(false);
    expect(hurries([{}, null], nothing, veils, [7, 0], 1)).toBe(false);
  });
});

describe('RoomsAhead', () => {
  const veils = [null, ...doors.map(({ x, z }) => { const veil = new Object3D(); veil.position.set(x, 1.6, z); return veil; })];
  const still = { at: [0, 5] as [number, number], yaw: 0, moving: false };
  const tick = () => new Promise((resolve) => { setTimeout(resolve); });

  const none = () => veils.map((): unknown => null);

  function made() {
    const stopped: number[] = [];
    const asked: string[] = [];
    let release = () => {};
    const walls = vi.fn((part: number, signal: AbortSignal) => new Promise<void>((resolve, reject) => {
      asked.push(`walls ${part}`);
      release = resolve;
      signal.addEventListener('abort', () => { stopped.push(part); reject(new Error('stopped')); });
    }));
    const rest = async (part: number) => { asked.push(`rest ${part}`); };
    const build = vi.fn(async (_: number) => {});
    const wanted = vi.fn();
    return { rooms: new RoomsAhead({ walls, wanted, rest, build, failed: () => {} }), asked, stopped, build, wanted, release: async () => { release(); await tick(); } };
  }

  it('waits for a visitor who stays, then brings three rooms one by one', async () => {
    const { rooms, asked, build, release } = made();
    const coming = none();
    build.mockImplementation(async (part) => { coming[part] = true; });
    rooms.look(1000, still, veils, coming, false);
    rooms.look(8000, still, veils, coming, false);
    expect(asked).toEqual([]);
    for (let i = 0; i < 6; i += 1) {
      rooms.look(9500, still, veils, coming, false);
      rooms.look(9500, still, veils, coming, false);
      await release();
    }
    expect(asked.length).toBe(6); // the walls and the rest of three
    expect(new Set(build.mock.calls.flat()).size).toBe(3);
  });

  it('stops for the room the visitor wants', async () => {
    const { rooms, asked, stopped, build, release } = made();
    rooms.look(1, { ...still, moving: true }, veils, none(), false);
    const first = Number(asked[0].split(' ')[1]);
    const wanted = rooms.walls(8);
    expect(stopped).toEqual([first]);
    await release();
    await wanted;
    expect(asked).toEqual([`walls ${first}`, 'walls 8']);
    expect(build).not.toHaveBeenCalled();
  });

  it('goes on with the same room when it turns out to be the wanted one', async () => {
    const { rooms, asked, stopped, release } = made();
    rooms.look(1, { ...still, moving: true }, veils, none(), false, 8);
    const wanted = rooms.walls(8);
    await release();
    await wanted;
    expect(asked[0]).toBe('walls 8');
    expect(asked.filter((one) => one === 'walls 8').length).toBe(1);
    expect(stopped).toEqual([]);
  });

  it('says at once that a room is waited for, but not of one that has come already', async () => {
    const { rooms, wanted, release } = made();
    rooms.look(1, { ...still, moving: true }, veils, none(), false, 8);
    expect(wanted).not.toHaveBeenCalled(); // only made ready
    const walls = rooms.walls(8);
    expect(wanted.mock.calls).toEqual([[8]]);
    await release();
    await walls;
    await release();
    await rooms.walls(8);
    expect(wanted).toHaveBeenCalledTimes(1);
  });

  it('builds only the room before one, not each that is near', () => {
    const { rooms, build } = made();
    rooms.look(1, { at: [0, -16], yaw: 0.4, moving: true }, veils, none(), false);
    expect(build.mock.calls.flat()).toEqual([4]);
  });

  it('rests after a failure', async () => {
    const fail = vi.fn(() => Promise.reject(new Error('line')));
    const tired = new RoomsAhead({ walls: fail, wanted: () => {}, rest: fail, build: fail, failed: () => {} });
    const now = performance.now();
    for (const later of [0, 100, 200]) { tired.look(now + later, { ...still, moving: true }, veils, none(), false); await tick(); }
    expect(fail).toHaveBeenCalledTimes(1);
    tired.look(now + 30_000, still, veils, none(), false);
    expect(fail).toHaveBeenCalledTimes(2);
  });

  it('rests at a door too, but not for long', async () => {
    const { rooms, build } = made();
    build.mockRejectedValue(new Error('gone'));
    const door = { at: [0, -16] as [number, number], yaw: 0.4, moving: true };
    const now = performance.now();
    for (const later of [0, 100, 200]) { rooms.look(now + later, door, veils, none(), false); await tick(); }
    expect(build).toHaveBeenCalledTimes(1);
    rooms.look(now + 10_000, door, veils, none(), false);
    expect(build).toHaveBeenCalledTimes(2);
  });
});
