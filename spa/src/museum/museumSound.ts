import { useLayoutEffect, useSyncExternalStore } from 'react';
import { hush } from '../three/hush';

const KEPT = 'museum-sound';
const listeners = new Set<() => void>();
const read = () => { try { return localStorage.getItem(KEPT) !== 'off'; } catch { return true; } };
let on = read();
const subscribe = (listener: () => void) => { listeners.add(listener); return () => { listeners.delete(listener); }; };

/** Turns all sounds of the museum on or off; the visitor's choice is kept. */
export function turnSound(next: boolean) {
  on = next;
  try { localStorage.setItem(KEPT, next ? 'on' : 'off'); } catch { /* for this visit only */ }
  listeners.forEach((listener) => listener());
}

export const useMuseumSound = () => useSyncExternalStore(subscribe, () => on);

/** Keeps the page as silent as the visitor wants it, for as long as one is in the hall: the pages outside have no such button. */
export function useHush() {
  const heard = useMuseumSound();
  useLayoutEffect(() => {
    hush(!heard);
    return () => hush(false);
  }, [heard]);
}
