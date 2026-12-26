import { describe, expect, it, vi } from 'vitest';
import type { StreamClient } from '../streamClient';
import { ByteReader } from './byteReader';
import { onLamps, readLamps } from './lamps';

const record = (count: number, words: unknown) => {
  const text = new TextEncoder().encode(typeof words === 'string' ? words : JSON.stringify(words));
  const bytes = new Uint8Array(4 + text.length);
  new DataView(bytes.buffer).setUint32(0, count, true);
  bytes.set(text, 4);
  return ByteReader.of(bytes);
};
const words = (...on: string[]) => ({ by: 'qemu', has: ['hd', 'cd'], on, open: [] });
const client = (signalEndpoint: string) => ({ wt: {}, cfg: { signalEndpoint } }) as unknown as StreamClient;

describe('the lamps of a machine', () => {
  it('are told to who listens at that address, until they stop', async () => {
    const [win95, os2] = [vi.fn(), vi.fn()];
    const stop = onLamps('/s/win95', win95);
    onLamps('/s/os2', os2);
    const watching = client('/s/win95?watch=1');
    await readLamps(watching, record(0, words('hd')));
    expect(win95).toHaveBeenCalledWith(words('hd'));
    expect(os2).not.toHaveBeenCalled();
    stop();
    await readLamps(watching, record(1, words()));
    expect(win95).toHaveBeenCalledTimes(1);
  });

  it('are what was said last, not what arrived last', async () => {
    const heard = vi.fn();
    onLamps('/s/a', heard);
    const one = client('/s/a');
    await readLamps(one, record(3, words('cd')));
    await readLamps(one, record(2, words('hd')));
    expect(heard.mock.calls).toEqual([[words('cd')]]);
    // A new session counts from the start.
    await readLamps(client('/s/a'), record(0, words()));
    expect(heard).toHaveBeenCalledTimes(2);
  });

  it('stay as they are when the words make no sense', async () => {
    const heard = vi.fn();
    onLamps('/s/b', heard);
    for (const odd of ['{', 'null', '{"by":"qemu"}', { ...words(), bits: { acc: '1' } }]) await readLamps(client('/s/b'), record(0, odd));
    await readLamps(client('/s/b'), ByteReader.of(new Uint8Array(2)));
    expect(heard).not.toHaveBeenCalled();
  });
});
