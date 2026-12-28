// The IBM 7094, its card reader and its printer as light panels of the hall (hall/lightPanels.ts): lamps and turning
// parts show what its emulator has in its registers and on its tapes.
import { computer } from './computer';
import { isLampLit, isReaderLit, isPrinterLit } from './lamps';
import { cards, platen, reels } from './turns';

/** Where the visitor's system asks for less motion the lamps change this seldom, and nothing turns. */
const CALM_S = 2;

interface Turns {
  look: (state: Uint32Array) => void;
  go: (dt: number) => void;
  turnOf: (part: string) => number | null;
  loopsOf?: (part: string) => [number, number] | null;
}

function panel(lit: (lamp: string, state: Uint32Array) => boolean, turns: Turns) {
  const calm = typeof window !== 'undefined' && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  let [seen, waits] = [computer.looks, 0];
  let state = computer.lamps;
  return {
    play: (dt: number) => {
      waits -= dt;
      const looked = seen !== computer.looks && !(calm && waits > 0 && computer.lamps);
      if (looked) {
        [seen, waits, state] = [computer.looks, CALM_S, computer.lamps];
        if (state) turns.look(state);
      }
      if (state) turns.go(dt);
      return looked;
    },
    isLit: (lamp: string) => state !== null && lit(lamp, state),
    turnOf: (part: string) => (calm ? null : turns.turnOf(part)),
    loopsOf: (part: string) => (calm ? null : turns.loopsOf?.(part) ?? null),
  };
}

export const panelOf7094 = () => panel(isLampLit, reels());
export const panelOf711 = () => panel(isReaderLit, cards());
export const panelOf716 = () => panel(isPrinterLit, platen(() => computer.lines));
