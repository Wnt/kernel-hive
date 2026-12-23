import { describe, expect, it, vi } from 'vitest';
import { HallMissing, patiently } from './files';

describe('fetching the hall', () => {
  it('tries again when the line drops', async () => {
    const fetchIt = vi.fn().mockRejectedValueOnce(new TypeError('Failed to fetch')).mockResolvedValue('here');
    await expect(patiently(fetchIt, [0, 0])).resolves.toBe('here');
    expect(fetchIt).toHaveBeenCalledTimes(2);
  });

  it('gives up in the end, and at once when there is no such file', async () => {
    const dropped = vi.fn().mockRejectedValue(new TypeError('Failed to fetch'));
    await expect(patiently(dropped, [0, 0])).rejects.toThrow('Failed to fetch');
    expect(dropped).toHaveBeenCalledTimes(3);
    const missing = vi.fn().mockRejectedValue(new HallMissing('no'));
    await expect(patiently(missing, [0, 0])).rejects.toThrow(HallMissing);
    expect(missing).toHaveBeenCalledOnce();
  });
});
