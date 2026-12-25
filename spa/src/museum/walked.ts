import { useEffect } from 'react';
import { did } from '../data/presence';
import type { Visitor } from './hall/visitor';

/** Nobody runs this many metres in a second: it was a jump to another place. */
const JUMP = 8;

/** Tells how far one walks in the hall, and into which rooms. */
export function useWalked(where: () => Visitor | null, open: boolean, room: string) {
  useEffect(() => {
    if (open) did('room', room.toLowerCase().replace(/[^a-z0-9]+/g, '-'));
  }, [open, room]);
  useEffect(() => {
    if (!open) return undefined;
    let at: number[] | null = null;
    let far = 0;
    const timer = window.setInterval(() => {
      const now = where()?.at;
      if (!now) return;
      const step = at ? Math.hypot(now[0] - at[0], now[1] - at[1]) : 0;
      at = [...now];
      if (step < JUMP) far += step;
      if (far < 5) return;
      did('metres', '', Math.floor(far));
      far %= 1;
    }, 1000);
    return () => window.clearInterval(timer);
  }, [open, where]);
}
