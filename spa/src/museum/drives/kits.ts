// The recorded drives (docs/lab/DRIVE-SOUNDS.md). Which one a machine is heard with: machines.ts.
import type { Kit } from './voice';

const JSONS = import.meta.glob<Kit>('./kits/*.json', { eager: true, import: 'default' });
const SOUNDS = import.meta.glob<string>('./kits/*.flac', { eager: true, import: 'default', query: '?url' });

export const kitNames = () => Object.keys(JSONS).map((path) => path.slice('./kits/'.length, -'.json'.length));

const loaded = new Map<string, Promise<{ kit: Kit; buffer: AudioBuffer }>>();

export function loadKit(ctx: BaseAudioContext, name: string) {
  let kit = loaded.get(name);
  if (!kit) {
    kit = fetch(SOUNDS[`./kits/${name}.flac`])
      .then((answer) => (answer.ok ? answer.arrayBuffer() : Promise.reject(new Error(`${name}: ${answer.status}`))))
      .then((bytes) => ctx.decodeAudioData(bytes))
      .then((buffer) => ({ kit: JSONS[`./kits/${name}.json`], buffer }));
    loaded.set(name, kit);
    // Offline for a moment: the next one who comes asks again.
    kit.catch(() => loaded.delete(name));
  }
  return kit;
}
