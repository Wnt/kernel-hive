import { useEffect } from 'react';
import { did } from '../data/presence';
import type { Visitor } from './hall/visitor';

/** Tells how far one walks in the hall, and into which rooms. */
export function useWalked(where: () => Visitor | null, open: boolean, room: string) {
  useEffect(() => {
    if (open) did('room', room.toLowerCase().replace(/[^a-z0-9]+/g, '-'));
  }, [open, room]);
  useEffect(() => {
    if (!open) return undefined;
    let before = where()?.walked ?? 0;
    let far = 0;
    const timer = window.setInterval(() => {
      const now = where()?.walked;
      if (now === undefined) return;
      far += Math.max(0, now - before);
      before = now;
      if (far < 5) return;
      did('metres', '', Math.floor(far));
      far %= 1;
    }, 1000);
    return () => window.clearInterval(timer);
  }, [open, where]);
}
