// The lamps of the IBM 7094 as a light panel of the hall (hall/lightPanels.ts): what its emulator has in its registers.
import { computer } from './computer';
import { isLampLit } from './lamps';

/** Where the visitor's system asks for less motion the lamps change this seldom. */
const CALM_S = 2;

export function panelOf7094() {
  const calm = typeof window !== 'undefined' && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  let [seen, waits] = [computer.looks, 0];
  let state = computer.lamps;
  return {
    play: (dt: number) => {
      waits -= dt;
      if (seen === computer.looks || (calm && waits > 0 && computer.lamps)) return false;
      [seen, waits, state] = [computer.looks, CALM_S, computer.lamps];
      return true;
    },
    isLit: (lamp: string) => state !== null && isLampLit(lamp, state),
  };
}
