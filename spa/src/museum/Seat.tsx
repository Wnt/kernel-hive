import { useEffect, useMemo, useRef, useState } from 'react';
import { stationAttrs } from '../analytics/stationAttrs';
import { bindingFromManifest } from '../three/archetypeRegistry';
import { useLiveStream } from '../three/useLiveStream';
import type { RuntimeVMManifestEntry } from '../types';
import { LOCAL_KEYS_ATTR } from '../ui/grid/StreamView/keyboardLock';
import { deviceDrawingFor } from '../ui/device/deviceRegistry';
import { OnScreenKeyboard } from '../ui/keyboard/OnScreenKeyboard';
import type { Hall } from './hall/engine';
import Icon from './icons';
import { modelKeys } from './modelKeys';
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
  /** The model has keys of its own to tap for a keyboard. */
  const [keyed, setKeyed] = useState(true);
  const live = phase === 'live';
  const [slow, setSlow] = useState(false);
  useEffect(() => {
    setSlow(false);
    if (live) return undefined;
    const timer = window.setTimeout(() => setSlow(true), SLOW_MS);
    return () => window.clearTimeout(timer);
  }, [live]);

  // The model with its keys may come after one has sat down. A machine with a drawing
  // of its own is used by those keys, and without them needs the page's keyboard.
  useEffect(() => {
    setKeyed(deviceDrawingFor(vm.id) ? hall.keys.ready : hall.seat.keys.length > 0);
  }, [hall, live, vm.id]);

  const latest = useRef({ control, live, onLeave, onFull, noteInput });
  useEffect(() => { latest.current = { control, live, onLeave, onFull, noteInput }; });

  useEffect(() => {
    if (!hall.sit(part, vm.id, glass)) latest.current.onFull();
    const keys = modelKeys(vm.id, hall, () => latest.current.control);
    const stop = listenAtSeat(canvas, hall, () => ({
      control: latest.current.control,
      onInput: () => { if (latest.current.live) latest.current.noteInput(); },
      onHold: setHolding,
      onLeave: latest.current.onLeave,
      onKeyboard: () => setKeyboard(true),
      keys,
    }));
    return () => {
      stop();
      hall.rise();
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

  // The machine is drawn above the keyboard.
  const keys = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const measure = () => {
      hall.seat.covered = keys.current ? window.innerHeight - keys.current.getBoundingClientRect().top : 0;
      hall.redraw();
    };
    measure();
    if (!keys.current) return undefined;
    const watching = new ResizeObserver(measure);
    watching.observe(keys.current);
    window.addEventListener('resize', measure);
    return () => {
      watching.disconnect();
      window.removeEventListener('resize', measure);
      hall.seat.covered = 0;
    };
  }, [hall, keyboard]);

  return (
    <section aria-label={`Using ${vm.displayName}`}>
      <div className="museum-corner">
        {touch && !keyed && !keyboard && (
          <button {...LOCAL_KEYS} type="button" className="museum-icon" aria-label="Keyboard" onClick={() => setKeyboard(true)}>
            <Icon name="keyboard" />
          </button>
        )}
        <button {...LOCAL_KEYS} type="button" className="museum-icon" aria-label="Full page" title="Full page" onClick={onFull}>
          <Icon name="full" />
        </button>
      </div>
      {holding && <p className="museum-pill museum-hold" style={{ '--hold': `${HOLD_MS}ms` } as React.CSSProperties}>Hold to step back</p>}
      {phase === 'error' ? (
        <p className="museum-pill" role="alert">
          This machine is not running right now.
          <button {...LOCAL_KEYS} type="button" onClick={reconnectNow}>Try again</button>
        </p>
      ) : !live && !holding && (
        <p className="museum-pill is-waiting" role="status">
          {slow ? 'Still waiting. A sleeping machine can take half a minute.' : 'Waking the machine…'}
        </p>
      )}
      {keyboard && (
        <div ref={keys} className="museum-seat-keys">
          <OnScreenKeyboard handle={control} osId={vm.id} variant="sheet" onRequestClose={() => setKeyboard(false)} />
        </div>
      )}
    </section>
  );
}
