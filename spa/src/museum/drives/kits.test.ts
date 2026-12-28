import { describe, expect, it } from 'vitest';
import { DRIVES_OF, kitNames } from './kits';

const files = import.meta.glob<string>('./kits/*.flac', { query: '?url' });

describe('the recorded drives', () => {
  it('are there with their sound for every machine that is heard', () => {
    const names = kitNames();
    for (const name of names) expect(files).toHaveProperty([`./kits/${name}.flac`]);
    for (const drives of Object.values(DRIVES_OF)) {
      for (const { kit } of Object.values(drives)) expect(names).toContain(kit);
    }
  });
});
