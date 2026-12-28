import { describe, expect, it } from 'vitest';
import { kitNames } from './kits';
import { DRIVES_OF } from './machines';

const files = import.meta.glob<string>('./kits/*.flac', { query: '?url' });

describe('the recorded drives', () => {
  it('are there with their sound for every machine that is heard, and none is left over', () => {
    const names = kitNames();
    for (const name of names) expect(files).toHaveProperty([`./kits/${name}.flac`]);
    const used = Object.values(DRIVES_OF).flatMap((drives) => Object.values(drives).map(({ kit }) => kit));
    expect([...new Set(used)].sort()).toEqual([...names].sort());
  });

  it('sound of its own in every type of machine', () => {
    const types = [...new Set(Object.values(DRIVES_OF))];
    const heard = types.flatMap((drives) => [...new Set(Object.values(drives).map((drive) => JSON.stringify(drive)))]);
    expect(new Set(heard).size).toBe(heard.length);
  });
});
