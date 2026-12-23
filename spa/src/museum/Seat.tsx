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
import { usePicture } from './usePicture';
import Waiting from './Waiting';

const touch = window.matchMedia('(pointer: coarse)').matches;
const LOCAL_KEYS = { [LOCAL_KEYS_ATTR]: '' };

/**
 * A machine in use where it stands: its stream runs on its own glass, and mouse
 * and keys go to it. The session is the station page's own (useLiveStream), so it
 * wakes a sleeping station and comes back after a lost connection in the same way.
 */
export default function Seat({ hall, canvas, part, vm, paused = false, onInput, onRetry, onLeave, onFull }: {
  hall: Hall;
  /** The hall's picture on the page. */
  canvas: HTMLCanvasElement;
  part: number;
  vm: RuntimeVMManifestEntry;
  /** Something lies over the machine and has the keys and the pointer. */
  paused?: boolean;
  /** Something was done to the machine. */
  onInput?: () => void;
  /** In place of a new connection, when this one is lost for good. */
  onRetry?: () => void;
  /** byKey: Escape is still held down. */
  onLeave: (byKey: boolean) => void;
  /** Goes on to the station's own page. */
  onFull: () => void;
}) {
  const binding = useMemo(() => bindingFromManifest(vm), [vm]);
  const [glass] = useState(() => hall.still(part, vm.id));
  const attrs = useMemo(() => stationAttrs(binding), [binding]);
  const session = useLiveStream(binding, true, { control: true, stationAttrs: attrs });
  const { phase, control, reconnectNow, noteInput } = session;
  const [holding, setHolding] = useState(false);
  const [keyboard, setKeyboard] = useState(false);
  /** The model has keys of its own to tap for a keyboard. */
  const [keyed, setKeyed] = useState(true);
  const live = phase === 'live';

  // The model with its keys may come after one has sat down. A machine with a drawing
  // of its own is used by those keys, and without them needs the page's keyboard.
  useEffect(() => {
    setKeyed(deviceDrawingFor(vm.id) ? hall.keys.ready : hall.seat.keys.length > 0);
  }, [hall, live, vm.id]);

  const latest = useRef({ control, live, onInput, onLeave, onFull, noteInput, paused });
  useEffect(() => { latest.current = { control, live, onInput, onLeave, onFull, noteInput, paused }; });

  useEffect(() => {
    if (!hall.sit(part, vm.id, glass)) latest.current.onFull();
    const keys = modelKeys(vm.id, hall, () => latest.current.control);
    const stop = listenAtSeat(canvas, hall, () => ({
      control: latest.current.control,
      paused: latest.current.paused,
      onInput: () => {
        if (!latest.current.live) return;
        latest.current.noteInput();
        latest.current.onInput?.();
      },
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

  usePicture(hall, glass, session);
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
      {!holding && !paused && <Waiting phase={phase} onRetry={onRetry ?? reconnectNow} />}
      {keyboard && (
        <div ref={keys} className="museum-seat-keys" onPointerDownCapture={() => { if (live) onInput?.(); }}>
          <OnScreenKeyboard handle={control} osId={vm.id} variant="sheet" onRequestClose={() => setKeyboard(false)} />
        </div>
      )}
    </section>
  );
}
