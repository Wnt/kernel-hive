import { describe, expect, it, vi } from 'vitest';
import type { StreamClient } from '../streamClient';
import { ByteReader } from './byteReader';
import { onDrives, readDrives } from './drives';

const client = (signalEndpoint: string) => ({ cfg: { signalEndpoint } }) as unknown as StreamClient;
/** The bytes that drives_tests.rs of the daemon writes, and three more motions. */
const record = (...motions: number[][]) => ByteReader.of(new Uint8Array([7, 0, 0, 0, ...motions.flat()]));

describe('the drives of a machine', () => {
  it('are told to who listens at that address, until they stop', async () => {
    const heard = vi.fn();
    const stop = onDrives('/s/ps2m80', heard);
    const watching = client('/s/ps2m80?watch=1');
    await readDrives(watching, record(
      [1, 0, 0, 0, 8, 3, 12, 0, 102, 2],
      [2, 1, 0, 0, 0, 1, 1, 0, 0, 0],
      [3, 1, 0, 0, 1, 2, 36, 0, 255, 255],
    ));
    expect(heard.mock.calls).toEqual([[[
      { ms: 1, drive: 'hd', what: 'seek', from: 12, to: 614 },
      { ms: 258, drive: 'fd0', what: 'motor', on: true },
      { ms: 259, drive: 'fd1', what: 'step', half: 36, way: -1 },
    ]]]);
    await readDrives(client('/s/os2'), record([1, 0, 0, 0, 0, 1, 1, 0, 0, 0]));
    stop();
    await readDrives(watching, record([1, 0, 0, 0, 0, 1, 1, 0, 0, 0]));
    expect(heard).toHaveBeenCalledTimes(1);
  });

  it('say nothing in a record that is cut short or of a newer daemon', async () => {
    const heard = vi.fn();
    onDrives('/s/c64', heard);
    await readDrives(client('/s/c64'), record([1, 0, 0]));
    await readDrives(client('/s/c64'), record([1, 0, 0, 0, 5, 1, 1, 0, 0, 0], [1, 0, 0, 0, 0, 9, 1, 0, 0, 0]));
    await readDrives(client('/s/c64'), ByteReader.of(new Uint8Array(2)));
    expect(heard).not.toHaveBeenCalled();
  });
});
