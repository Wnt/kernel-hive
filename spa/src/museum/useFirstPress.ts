import { useEffect, useRef } from 'react';
import type { StreamControlHandle } from '../three/useStreamControl';
import { pressButton } from './buttonKeys';

/** The server's word on whose turn it is may come just after the picture. */
const SETTLE_MS = 500;

/**
 * Presses in the machine what the visitor clicked on its model before they sat
 * down: once, when the connection is there. Whoever finds the machine in use by
 * somebody else has not pressed anything, also not when their turn comes.
 */
export function useFirstPress(station: string, part: string | undefined, { live, blocked, control }: {
  live: boolean;
  blocked: boolean;
  control: Pick<StreamControlHandle, 'sendKey'> | null;
}) {
  const left = useRef(part);
  useEffect(() => {
    if (blocked) left.current = undefined;
    if (!left.current || !live || !control) return undefined;
    const timer = setTimeout(() => {
      if (left.current) pressButton(station, left.current, control);
      left.current = undefined;
    }, SETTLE_MS);
    return () => clearTimeout(timer);
  }, [blocked, control, live, station]);
}
