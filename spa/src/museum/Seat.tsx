import { useEffect, useMemo, useRef, useState } from 'react';
import { stationAttrs } from '../analytics/stationAttrs';
import { bindingFromManifest } from '../three/archetypeRegistry';
import { useLiveStream } from '../three/useLiveStream';
import type { RuntimeVMManifestEntry } from '../types';
import { LOCAL_KEYS_ATTR } from '../ui/grid/StreamView/keyboardLock';
import { OnScreenKeyboard } from '../ui/keyboard/OnScreenKeyboard';
import type { Hall } from './hall/engine';
import { HOLD_MS, listenAtSeat } from './seatInput';

const touch = window.matchMedia('(pointer: coarse)').matches;
/** A sleeping machine wakes sooner than this. */
const SLOW_MS = 8000;
const LOCAL_KEYS = { [LOCAL_KEYS_ATTR]: '' };

/**
 * A machine in use where it stands: its stream runs on its own glass, and mouse
 * and keys go to it. The session is the station page's own (useLiveStream), so it
 * wakes a sleeping station and comes back after a lost connection in the same way.
 */
export default function Seat({ hall, canvas, part, vm, onLeave, onFull }: {
  hall: Hall;
  /** The hall's picture on the page. */
  canvas: HTMLCanvasElement;
  part: number;
  vm: RuntimeVMManifestEntry;
  /** byKey: Escape is still held down. */
  onLeave: (byKey: boolean) => void;
  /** Goes on to the station's own page. */
  onFull: () => void;
}) {
  const binding = useMemo(() => bindingFromManifest(vm), [vm]);
  const [glass] = useState(() => hall.still(part, vm.id));
  const attrs = useMemo(() => stationAttrs(binding), [binding]);
  const session = useLiveStream(binding, true, { control: true, stationAttrs: attrs });
  const { phase, control, stream, registerPaintCanvas, reconnectNow, noteInput, frameEpoch } = session;
  const [holding, setHolding] = useState(false);
  const [keyboard, setKeyboard] = useState(false);
  const live = phase === 'live';
  const [slow, setSlow] = useState(false);
  useEffect(() => {
    setSlow(false);
    if (live) return undefined;
    const timer = window.setTimeout(() => setSlow(true), SLOW_MS);
    return () => window.clearTimeout(timer);
  }, [live]);

  const latest = useRef({ control, live, onLeave, onFull, noteInput });
  useEffect(() => { latest.current = { control, live, onLeave, onFull, noteInput }; });

  useEffect(() => {
    if (!hall.sit(part, vm.id, glass)) latest.current.onFull();
    const stop = listenAtSeat(canvas, hall, () => ({
      control: latest.current.control,
      onInput: () => { if (latest.current.live) latest.current.noteInput(); },
      onHold: setHolding,
      onLeave: latest.current.onLeave,
    }));
    return () => {
      stop();
      hall.seat.rise();
    };
  }, [canvas, glass, hall, part, vm.id]);

  // The session paints each decoded frame on the canvas, and the hall sends the
  // newest one to the glass. A browser without WebCodecs gets a stream instead.
  useEffect(() => {
    registerPaintCanvas?.(glass);
    return () => registerPaintCanvas?.(null);
  }, [glass, registerPaintCanvas]);
  useEffect(() => {
    let video: HTMLVideoElement | null = null;
    if (stream) {
      video = document.createElement('video');
      Object.assign(video, { muted: true, playsInline: true, srcObject: stream });
      video.play().catch((error: unknown) => console.warn('[museum]', error));
    }
    let seen = -1;
    let next = 0;
    const look = () => {
      next = requestAnimationFrame(look);
      if (video && video.readyState >= 2 && video.videoWidth) {
        if (glass.width !== video.videoWidth || glass.height !== video.videoHeight) {
          [glass.width, glass.height] = [video.videoWidth, video.videoHeight];
        }
        glass.getContext('2d')!.drawImage(video, 0, 0);
        hall.repaint();
      } else if (frameEpoch && frameEpoch.current !== seen) {
        seen = frameEpoch.current;
        hall.repaint();
      }
    };
    look();
    return () => {
      cancelAnimationFrame(next);
      if (video) video.srcObject = null;
    };
  }, [frameEpoch, glass, hall, stream]);

  useEffect(() => { if (live) control?.setAudioEnabled(true); }, [control, live]);

  // The machine is drawn between the bar and the keyboard.
  const bar = useRef<HTMLElement>(null);
  const keys = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const measure = () => {
      if (!bar.current) return; // one is getting up
      hall.seat.covered = {
        top: bar.current.getBoundingClientRect().bottom,
        bottom: keys.current ? window.innerHeight - keys.current.getBoundingClientRect().top : 0,
      };
      hall.redraw();
    };
    const watching = new ResizeObserver(measure);
    watching.observe(bar.current!);
    if (keys.current) watching.observe(keys.current);
    window.addEventListener('resize', measure);
    return () => {
      watching.disconnect();
      window.removeEventListener('resize', measure);
    };
  }, [hall, keyboard]);

  return (
    <>
      <section ref={bar} className="museum-seat" aria-label={`Using ${vm.displayName}`}>
        <h1>{vm.displayName}</h1>
        <p aria-live="polite" className={holding ? 'is-holding' : undefined} style={{ '--hold': `${HOLD_MS}ms` } as React.CSSProperties}>
          {phase === 'error' ? 'This machine is not running right now. Step back and try another one.'
            : touch ? 'Tap the screen to use it, or beside it to step back.'
              : <><kbd>Esc</kbd> held down, or a click beside the screen, steps back</>}
        </p>
        <span>
          {phase === 'error' && <button {...LOCAL_KEYS} type="button" className="museum-button" onClick={reconnectNow}>Try again</button>}
          {touch && (
            <button {...LOCAL_KEYS} type="button" className="museum-button" aria-pressed={keyboard} onClick={() => setKeyboard(!keyboard)}>
              Keyboard
            </button>
          )}
          <button {...LOCAL_KEYS} type="button" className="museum-button" onClick={onFull}>Full page</button>
          <button {...LOCAL_KEYS} type="button" className="museum-button" onClick={() => onLeave(false)}>Step back</button>
        </span>
      </section>
      {!live && phase !== 'error' && (
        <p className="museum-seat-wait" role="status">
          {slow ? 'Still waiting. A sleeping machine can take half a minute.' : 'Waking the machine…'}
        </p>
      )}
      {keyboard && (
        <div ref={keys} className="museum-seat-keys">
          <OnScreenKeyboard handle={control} osId={vm.id} variant="sheet" onRequestClose={() => setKeyboard(false)} />
        </div>
      )}
    </>
  );
}
