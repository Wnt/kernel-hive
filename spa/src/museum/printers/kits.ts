// The recorded printers (docs/lab/PRINTER-SOUNDS.md). Which one a printer is heard with: hall/machinePrinters.ts.
const SOUNDS = import.meta.glob<string>('./kits/*.flac', { eager: true, import: 'default', query: '?url' });
/** The end of a job, played once; the others go on for as long as the printer prints. */
const ONCE: ReadonlySet<string> = new Set(['laser', 'smalllaser']);

export const kitNames = () => Object.keys(SOUNDS).map((path) => path.slice('./kits/'.length, -'.flac'.length));
export const goesOn = (kit: string) => !ONCE.has(kit);

const loaded = new Map<string, Promise<AudioBuffer>>();

export function loadSound(ctx: BaseAudioContext, kit: string): Promise<AudioBuffer> {
  let sound = loaded.get(kit);
  if (!sound) {
    sound = fetch(SOUNDS[`./kits/${kit}.flac`])
      .then((answer) => (answer.ok ? answer.arrayBuffer() : Promise.reject(new Error(`${kit}: ${answer.status}`))))
      .then((bytes) => ctx.decodeAudioData(bytes));
    loaded.set(kit, sound);
    // Offline for a moment: the next one who comes asks again.
    sound.catch(() => loaded.delete(kit));
  }
  return sound;
}
