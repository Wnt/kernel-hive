import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { stationAttrs } from '../analytics/stationAttrs';
import { bindingFromManifest } from '../three/archetypeRegistry';
import { onLamps } from '../three/streamClient/lamps';
import { GONE_MESSAGE } from '../three/streamClient/retryBudget';
import { streamhostSignalFor } from '../three/streamSignal';
import { useLiveStream } from '../three/useLiveStream';
import type { RuntimeVMManifestEntry } from '../types';
import { LOCAL_KEYS_ATTR } from '../ui/grid/StreamView/keyboardLock';
import TurnNotice from '../ui/turn/TurnNotice';
import type { GestureState, Vec2 } from '../ui/grid/StreamView/types';
import { useTouchControl } from '../ui/grid/StreamView/useTouchControl';
import { deviceDrawingFor } from '../ui/device/deviceRegistry';
import { OnScreenKeyboard } from '../ui/keyboard/OnScreenKeyboard';
import { boardFor } from './board';
import MachineKeyboard from './board/MachineKeyboard';
import ManualReader from './ManualReader';
import FullScreenButton from './FullScreen';
import type { Hall } from './hall/engine';
import { useGuideAside } from './guideAside';
import { pressButton } from './buttonKeys';
import { heard } from './hall/liveStream';
import Icon from './icons';
import { modelKeys } from './modelKeys';
import { HOLD_MS, listenAtSeat } from './seatInput';
import SeatCursor from './SeatCursor';
import { taken } from '../three/turnState';
import { useFirstPress } from './useFirstPress';
import { usePicture } from './usePicture';
import Waiting from './Waiting';

const touch = window.matchMedia('(pointer: coarse)').matches;
const LOCAL_KEYS = { [LOCAL_KEYS_ATTR]: '' };
/** Whoever has laid a machine on its side once finds the next one so. */
let onSide = false;
/** The hall enlarges its picture itself (hall/loupe.ts), so to the fingers it is never enlarged. */
const WHOLE = { mode: 'none', s: 1, x: 0, y: 0 } as GestureState;

/**
 * A machine in use where it stands: its stream runs on its own glass, and mouse
 * and keys go to it. The session is the station page's own (useLiveStream), so it
 * wakes a sleeping station and comes back after a lost connection in the same way.
 */
export default function Seat({ hall, canvas, part, vm, press, paused = false, onInput, onRetry, onLeave, onFull }: {
  hall: Hall;
  /** The hall's picture on the page. */
  canvas: HTMLCanvasElement;
  part: number;
  vm: RuntimeVMManifestEntry;
  /** The button on its model that brought the visitor here. */
  press?: string;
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
  const { phase, control, reconnectNow, noteInput, turn } = session;
  const [holding, setHolding] = useState(false);
  const [keyboard, setKeyboard] = useState(false);
  /** The model has keys of its own to tap for a keyboard. */
  const [keyed, setKeyed] = useState(true);
  /** In a tall picture it lies on its side, for its keys to be as large as in a wide one. */
  const [turned, setTurned] = useState(onSide);
  const drawing = deviceDrawingFor(vm.id);
  /** A few buttons under a tall screen are large enough as they are. */
  const turnable = Boolean(drawing && !drawing.parts && !drawing.buttons);
  const { hand: guideHand, ...guide } = useGuideAside(hall, part, vm.id);
  /** Something has the page to itself: the keys and the fingers are not the machine's. */
  const covered = paused || guide.over;
  const directTouch = drawing?.touch === 'stream';
  const live = phase === 'live';
  // A copy that was taken back is over at once; behind the wall it may yet become the visitor's.
  const gone = phase === 'error' && session.message === GONE_MESSAGE && !paused;
  useEffect(() => { if (gone) onRetry?.(); }, [gone, onRetry]);

  // The model with its keys may come after one has sat down. A machine with a drawing
  // of its own is used by those keys, and without them needs the page's keyboard.
  useEffect(() => {
    setKeyed(deviceDrawingFor(vm.id) ? hall.keys.ready : hall.seat.keys.length > 0);
  }, [hall, live, vm.id]);

  useEffect(() => {
    onSide = turned;
    hall.seat.turned = turned && turnable;
    hall.redraw();
  }, [hall, turnable, turned]);

  // One finger is the trackpad of the station page. The picture is on the glass, so
  // that is where its size on the page is measured, enlarged as it is.
  /** A keyboard for the thumbs that is the machine's own. */
  const board = boardFor(vm.id);
  const pointed = drawing?.pointer !== 'none';
  const pointerRel = Boolean(binding.pointerRel);
  const controlRef = useRef(control);
  const pressed = useRef(new Set<number>());
  const spot = useRef<Vec2 | null>(null);
  const track = useCallback(() => {
    const [a, b] = [hall.pageOf([0.25, 0.5]), hall.pageOf([0.75, 0.5])];
    const wide = a && b ? 2 * Math.hypot(b[0] - a[0], b[1] - a[1]) : 0;
    return wide ? (controlRef.current?.getResolution().w ?? 0) / wide : 1;
  }, [hall]);
  const fingers = useTouchControl({
    pointerRel, directTouch, controlRef, pressedButtonsRef: pressed, lastGuestRef: spot,
    gestureRef: useRef(WHOLE), stageRef: useRef(null), presentAspect: null, track,
  });
  const { controller, trackpadRef } = fingers;
  const armed = fingers.badge.armMode === 'right-click';

  const latest = useRef({ control, live, onInput, onLeave, onFull, noteInput, paused: covered });
  useEffect(() => {
    controlRef.current = control;
    latest.current = { control, live, onInput, onLeave, onFull, noteInput, paused: covered };
  });

  useEffect(() => {
    if (!hall.sit(part, vm.id, glass)) latest.current.onFull();
    const keys = modelKeys(vm.id, hall, () => latest.current.control);
    const stop = listenAtSeat(canvas, hall, { touch: { controller, trackpadRef }, pressed: pressed.current, spot }, () => ({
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
      hand: { at: (at) => hall.touch.at(part, vm.id, at), click: (id) => {
        hall.touch.click(part, vm.id, id);
        pressButton(vm.id, id, latest.current.control);
      }, nearer: (id, at) => hall.nearer(part, vm.id, id, at) },
      keys,
      guide: guideHand,
    }));
    return () => {
      stop();
      hall.rise();
    };
  }, [canvas, controller, glass, guideHand, hall, part, trackpadRef, vm.id]);

  useFirstPress(vm.id, press, { live, taken: taken(turn.now), control });
  usePicture(hall, glass, session);
  useEffect(() => {
    const deaf = onLamps(streamhostSignalFor(binding), (words) => hall.touch.tell(part, vm.id, heard(vm, words)));
    return () => {
      deaf();
      hall.touch.tell(part, vm.id, null);
    };
  }, [binding, hall, part, vm]);
  useEffect(() => { if (live) control?.setAudioEnabled(true); }, [control, live]);

  // The machine is drawn above the keyboard, and in a tall picture below the buttons:
  // there a screen is as wide as the page. In a wide one they stand beside it.
  const keys = useRef<HTMLDivElement>(null);
  const buttons = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const measure = () => {
      hall.seat.covered = keys.current ? window.innerHeight - keys.current.getBoundingClientRect().top : 0;
      hall.seat.over = buttons.current && window.innerWidth < window.innerHeight ? buttons.current.getBoundingClientRect().bottom : 0;
      hall.seat.bare = Boolean(keys.current && board);
      hall.redraw();
    };
    measure();
    const watching = new ResizeObserver(measure);
    if (keys.current) watching.observe(keys.current);
    window.addEventListener('resize', measure);
    return () => {
      watching.disconnect();
      window.removeEventListener('resize', measure);
      hall.seat.covered = 0;
      hall.seat.over = 0;
      hall.seat.bare = false;
    };
  }, [board, hall, keyboard]);

  return (
    <section aria-label={`Using ${vm.displayName}`}>
      {pointed && fingers.trackpadMode && !pointerRel && !guide.over && (
        <SeatCursor hall={hall} control={control} cursorRef={fingers.cursorRef} heldRef={fingers.heldRef} />
      )}
      <div ref={buttons} className="museum-corner">
        {guide.over ? (
          <button {...LOCAL_KEYS} type="button" className="museum-icon" aria-label="Close the guide" title="Close the guide" onClick={guide.putAway}>
            <Icon name="close" />
          </button>
        ) : (
          <>
            {touch && pointed && !directTouch && (
              <button
                {...LOCAL_KEYS}
                type="button"
                className="museum-icon"
                aria-label="Right-click with the next tap"
                aria-pressed={armed}
                onClick={() => fingers.setArm(armed ? 'none' : 'right-click')}
              >
                <Icon name="right" />
              </button>
            )}
            {touch && turnable && keyed && (
              <button
                {...LOCAL_KEYS}
                type="button"
                className="museum-icon museum-turn"
                aria-label="Turn the machine on its side"
                aria-pressed={turned}
                onClick={() => setTurned(!turned)}
              >
                <Icon name="turn" />
              </button>
            )}
            {touch && !keyed && !keyboard && (
              <button {...LOCAL_KEYS} type="button" className="museum-icon" aria-label="Keyboard" onClick={() => setKeyboard(true)}>
                <Icon name="keyboard" />
              </button>
            )}
            {guide.offered && (
              <button {...LOCAL_KEYS} type="button" className="museum-icon" aria-label="Guide" title="Guide" aria-pressed={guide.shown} onClick={() => guide.toggle(!guide.shown)}>
                <Icon name="guide" />
              </button>
            )}
            <FullScreenButton />
            <button {...LOCAL_KEYS} type="button" className="museum-icon" aria-label="Full page" title="Full page" onClick={onFull}>
              <Icon name="page" />
            </button>
          </>
        )}
      </div>
      {guide.over && <ManualReader hall={hall} canvas={canvas} part={part} station={vm.id} onLeave={guide.putAway} />}
      {guide.words && <p className="museum-heard" aria-live="polite">{guide.words}</p>}
      {holding && <p className="museum-pill museum-hold" style={{ '--hold': `${HOLD_MS}ms` } as React.CSSProperties}>Hold to step back</p>}
      {!paused && <TurnNotice turn={turn} name={vm.displayName} />}
      {!holding && !covered && !turn.blocked && <Waiting phase={phase} onRetry={onRetry ?? reconnectNow} />}
      {keyboard && (
        <div ref={keys} className="museum-seat-keys" style={guide.over ? { visibility: 'hidden' } : undefined} onPointerDownCapture={() => { if (live) onInput?.(); }}>
          {board ? <MachineKeyboard board={board} control={control} onClose={() => setKeyboard(false)} />
            : <OnScreenKeyboard handle={control} osId={vm.id} variant="sheet" onRequestClose={() => setKeyboard(false)} />}
        </div>
      )}
    </section>
  );
}
