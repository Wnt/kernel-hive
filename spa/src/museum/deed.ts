import type { Thing } from './hall/tour';
import { BATCH_MACHINE } from './ibm7094/useBatchMachine';

/** What a click does with the thing one aims at. */
export interface Deed {
  /** Written beside the middle of the picture or the mouse; null for a thing that speaks for itself. */
  label: string | null;
  /** The label is about a machine, not a button: whoever only walks by sees it too, so it is a quiet one. */
  quiet: boolean;
  /** For those who hear the page. */
  words: string;
}

/** `uses`: whether this visitor can use that station; `units`: in how many parts the machine comes apart. */
export function deedOf(thing: Thing | null, { name, room, units, uses }: {
  name: string;
  room: string;
  units: number;
  uses: (station: string) => boolean;
}): Deed {
  const say = (words: string, label: string | null = null, quiet = false): Deed => ({ label, quiet, words });
  if (!thing) return say('');
  switch (thing.kind) {
    case 'board': return say(`Machines in ${room}`);
    case 'card': return say(`Read about ${name}`);
    case 'manual': return say(`How to use ${name}`);
    case 'paper': return say('Read the printout');
    case 'part': return say(thing.name);
    case 'away': return say('Take this printer away');
    case 'apart': return say(`Take ${name} apart`, units > 1 ? `Take apart: ${thing.unit.name}` : 'Take it apart', thing.body === true);
    default:
      if (!uses(thing.station)) return say(`Read about ${name}`, 'Read about it', true);
      return thing.station === BATCH_MACHINE ? say(`Give ${name} a job`, 'Give it a job', true) : say(`Use ${name}`, 'Use it', true);
  }
}
