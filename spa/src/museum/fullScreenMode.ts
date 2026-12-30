import { useEffect } from 'react';
import { useFullscreenOn } from '../ui/chromeDock';
import { currentFullscreenElement, enterFullscreen, fullscreenOffered, leaveFullscreen } from '../ui/fullscreen';
import { lockSystemKeys, unlockSystemKeys } from '../ui/grid/StreamView/keyboardLock';

/** Fills the screen with the museum that `inside` belongs to, or gives the screen back. Has to follow a click or a key. */
export function toggleFullScreen(inside: Element): void {
  const museum = inside.closest<HTMLElement>('.museum');
  if (!museum || !fullscreenOffered()) return;
  (currentFullscreenElement() ? leaveFullscreen() : enterFullscreen(museum))
    .catch((error: unknown) => console.warn('[museum] full screen', error));
}

/**
 * In full screen a short Escape comes to the page, where the browser can do that: it lets go
 * of the mouse, or is the machine's. Held down it always leaves full screen. At a machine the
 * keys of the system are the machine's too, as on its own page.
 */
export function useFullScreenKeys(using: boolean): void {
  const on = useFullscreenOn();
  useEffect(() => {
    if (!on) return undefined;
    lockSystemKeys(using ? undefined : ['Escape']);
    return unlockSystemKeys;
  }, [on, using]);
}
