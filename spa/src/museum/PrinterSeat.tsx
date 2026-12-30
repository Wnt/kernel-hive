import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { stationAttrs } from '../analytics/stationAttrs';
import { bindingFromManifest } from '../three/archetypeRegistry';
import { useLiveStream } from '../three/useLiveStream';
import type { RuntimeVMManifestEntry } from '../types';
import { LOCAL_KEYS_ATTR } from '../ui/grid/StreamView/keyboardLock';
import FullScreenButton from './FullScreen';
import type { Hall } from './hall/engine';
import { PEN_WORDS } from './hall/pens';
import type { Scanned } from './hall/printer';
import type { Leaf } from './hall/sheet';
import type { Aimed } from './hall/printers';
import Icon from './icons';
import { listenAtPrinter, type Under } from './printerInput';
import { callsOf, offerOf } from './printouts';
import { usePicture } from './usePicture';
import Carried from './Carried';
import { CarriedButtons, TakeButton } from './ManualReader';
import { pocket, written, type Printout } from './pocket';
import { FEED, type HallPrinter } from './usePrinters';
import TurnNotice from '../ui/turn/TurnNotice';
import Waiting from './Waiting';

/** Why sheets are held: to read them, or to choose what goes on the glass or into the feeder. */
type Held = 'read' | 'glass' | 'feeder';
/** What the panel's close view is for; a press anywhere else steps back from it. */
const NEAR_PANEL = new Set(['panel', 'back', 'home', 'help']);

/**
 * The office printer in use where it stands. Its doors, trays, buttons and paper
 * are used on the model itself, its panel is the live screen, and its sheets are
 * held up to be read. Every step back is a click beside, or Escape.
 */
export default function PrinterSeat({ hall, canvas, part, vm, printer, onLeave, onFull, onAway }: {
  hall: Hall;
  canvas: HTMLCanvasElement;
  part: number;
  vm: RuntimeVMManifestEntry;
  printer: HallPrinter;
  /** byKey: Escape is still held down. */
  onLeave: (byKey: boolean) => void;
  onFull: () => void;
  /** The sign on the table was pressed: this printer is not needed any more. */
  onAway: () => void;
}) {
  const { hardware } = printer;
  const binding = useMemo(() => bindingFromManifest(vm), [vm]);
  const [glass] = useState(() => hall.still(part, vm.id));
  const attrs = useMemo(() => stationAttrs(binding), [binding]);
  const session = useLiveStream(binding, true, { control: true, stationAttrs: attrs });
  const { phase, control, reconnectNow, noteInput } = session;
  usePicture(hall, glass, session);
  const [flags, setFlags] = useState(hardware.snapshot);
  const [words, setWords] = useState('');
  const [close, setClose] = useState(false);
  const held = useRef<Held | null>(null);
  /** What is held to be read: the printer's sheets, or a printout one carries. */
  const [reads, setReads] = useState<'sheets' | Printout | null>(null);
  const [holds, setHolds] = useState(false);
  const live = phase === 'live';

  useEffect(() => hardware.subscribe(() => setFlags(hardware.snapshot())), [hardware]);
  // Until one has scanned something, a line round the feeder shows where what one carries can go.
  useEffect(() => {
    const call = () => hall.printers.call([...callsOf(flags), ...(pocket.waits ? ['feeder'] : [])]);
    call();
    return pocket.subscribe(call);
  }, [flags, hall]);
  useEffect(() => { if (live) control?.setAudioEnabled(true); }, [control, live]);

  const hold = useCallback((why: Held, leaves: Leaf[], carried?: Printout) => {
    const rig = hall.printers.rig;
    if (!rig || !leaves.length) return;
    held.current = why;
    setHolds(true);
    setReads(why === 'read' ? carried ?? 'sheets' : null);
    hall.unzoom();
    setWords(rig.pickUp(leaves, why === 'read').words);
  }, [hall]);
  const putDown = useCallback(() => {
    held.current = null;
    setHolds(false);
    setReads(null);
    hall.unzoom();
    hall.printers.rig?.putDown();
    // With what was written on them, and the last one on top.
    printer.tell();
    hardware.sheets.close();
    setWords('');
  }, [hall, hardware, printer]);

  /** The last sheet was drawn out of the bin by hand, and lies on the table. */
  const drawn = useRef(false);
  // The printer answers a take with the sheets it gave.
  useEffect(() => hardware.sheets.subscribe(() => {
    const { viewer } = hardware.sheets.snapshot();
    if (!viewer || held.current) return;
    if (drawn.current) {
      drawn.current = false;
      hardware.sheets.close();
      return;
    }
    const keys = new Set(viewer.sheets.map(({ key }) => key));
    const { bin, taken } = printer.sheets();
    hold('read', [...bin, ...taken].filter(({ key }) => keys.has(key)));
    hardware.sheets.close();
  }), [hardware, hold, printer]);

  const lay = (key: string, on: Scanned, side: number) => { drawn.current = printer.lay(key, on, side) || drawn.current; };
  /** Only one sheet lies on the glass, whole printouts go into the feeder. */
  const lying = (printout: Printout, why: 'glass' | 'feeder') => why === 'feeder' || printout.leaves.length === 1;
  const choose = useCallback((why: 'glass' | 'feeder') => {
    const { library } = hardware.scanner.snapshot();
    const carried = pocket.snapshot().filter((one) => !printer.onScanner(one));
    const fit = carried.filter((one) => lying(one, why));
    if (fit.length < carried.length) printer.say(FEED);
    // What one carries comes first, by its first sheet, then the printed sheets here, and then the documents that are always there.
    const { bin, taken } = printer.sheets();
    hold(why, [...fit.map((one) => ({ ...written(one.leaves[0]), key: one.id })), ...taken, ...bin, ...library.map(({ name, title, preview }) => ({ key: name, pages: [preview], words: title }))]);
  }, [hardware, hold, printer]);

  /** What was written on it when it was picked up. */
  const before = useRef('');
  const read = (printout: Printout) => {
    before.current = pocket.markedAs(printout.leaves);
    hold('read', printout.leaves.map(written), printout);
  };
  const putCarried = () => {
    putDown();
    // Its picture at the edge shows what was written on it.
    if (reads && reads !== 'sheets') pocket.settle(reads, before.current);
  };

  const lookClose = () => {
    hall.unzoom();
    hall.printers.rig?.look('panel');
    setClose(true);
  };
  const takeOut = (bin: Leaf[]) => {
    // The printer in its own room answers with the sheets; the one that came along has them already.
    if (hall.printers.beside) hold('read', bin);
    printer.take();
  };

  const besidePanel = (aimed: Aimed) => close && (typeof aimed === 'string' || !NEAR_PANEL.has(aimed.name));
  /** What using a place on the printer does, and what it is called. */
  const actOn = (aimed: Aimed): { label: string; run: () => void } | null => {
    if (besidePanel(aimed)) return null;
    if (aimed === 'sign') return { label: 'Take this printer away', run: onAway };
    if (aimed === 'pile') return { label: 'Look at the printed sheets', run: () => hold('read', printer.sheets().taken) };
    if (aimed.name === 'ball' || aimed.name === 'marker') {
      const { name } = aimed;
      const { taken } = printer.sheets();
      const [carried] = pocket.snapshot();
      if (!taken.length && !carried) return null;
      return {
        label: `${PEN_WORDS[name]}: write on the printed sheets`,
        run: () => {
          if (taken.length) hold('read', taken);
          else read(carried);
          hall.printers.rig?.writer.take(name);
        },
      };
    }
    // The keys are too small to press from where one sees the whole printer.
    if (!close && NEAR_PANEL.has(aimed.name)) return { label: 'Touch panel', run: lookClose };
    const { ready, glass: onGlass } = hardware.scanner.snapshot();
    if (aimed.name === 'glass' && ready) {
      return onGlass ? { label: 'Take the document off the glass', run: printer.lift }
        : { label: 'Put a document on the glass', run: () => choose('glass') };
    }
    if (aimed.name === 'bin') {
      const { bin } = printer.sheets();
      return bin.length ? { label: 'Take the printed sheets', run: () => takeOut(bin) } : null;
    }
    const offer = offerOf(aimed.parts, flags);
    if (!offer) return null;
    return {
      label: offer.label,
      run: () => {
        hall.printers.rig?.press(aimed);
        if (offer.action.call === 'feeder' && Number(offer.action.body?.sheets) > 0 && ready) { choose('feeder'); return; }
        hardware.act(offer.action);
        // Documents are chosen by touching the glass, not in the station page's own dialog.
        if (offer.action.call === 'ui') hardware.scanner.close();
      },
    };
  };

  const click = (under: Under) => {
    if (under.on === 'printer') {
      if (besidePanel(under.aimed)) { back(false); return; }
      actOn(under.aimed)?.run();
      // What was aimed at has moved or changed; the next move of the mouse says what is there now.
      hall.printers.aim(null);
      return;
    }
    const row = hall.printers.rig?.held;
    if (under.on === 'pen') {
      hall.printers.rig?.writer.take(under.pen);
      setWords(hall.printers.rig?.writer.pen ? PEN_WORDS[under.pen] : row?.leaf?.words ?? '');
      return;
    }
    if (under.on !== 'sheet' || !row) return;
    if (under.index !== row.at) { step(under.index - row.at); return; }
    const { current: why } = held;
    // One reads the front, then the back, then the next sheet.
    if (why === 'read' || !row.leaf) { if (row.side === 1 ? !step(1) : !row.turn() && !step(1)) turn(); return; }
    const { leaf: { key }, side } = row;
    const { bin, taken } = printer.sheets();
    putDown();
    const carried = pocket.snapshot().find(({ id }) => id === key);
    if (carried) printer.layCarried(carried, why === 'glass' ? 'glass' : 'feeder');
    else if ([...bin, ...taken].some((sheet) => sheet.key === key)) lay(key, why === 'glass' ? 'glass' : 'feeder', side);
    else if (why === 'glass') void hardware.scanner.putOnGlass(key);
    else void hardware.scanner.loadFeeder([{ front: key }]);
  };
  const step = (by: number) => {
    const row = hall.printers.rig?.held;
    if (!row?.step(by)) return false;
    hall.unzoom();
    setWords(row.leaf?.words ?? '');
    return true;
  };
  const turn = () => { if (hall.printers.rig?.held.turn()) hall.redraw(); };
  const back = (byKey: boolean) => {
    const writer = hall.printers.rig?.writer;
    if (writer?.pen) writer.take(null);
    else if (held.current) putCarried();
    else if (close) {
      hall.unzoom();
      hall.printers.rig?.look('whole');
      setClose(false);
    } else onLeave(byKey);
  };
  const hover = (under: Under) => {
    const use = under.on === 'printer' ? actOn(under.aimed) : null;
    hall.printers.aim(use && under.on === 'printer' ? under.aimed : null);
    canvas.dataset.over = under.on === 'glass' ? 'screen' : under.on === 'page' ? 'page' : use || under.on === 'pen' || under.on === 'sheet' ? 'part' : under.on === 'printer' && !besidePanel(under.aimed) ? 'case' : 'room';
    canvas.title = use?.label ?? (under.on === 'pen' ? PEN_WORDS[under.pen] : '');
    if (!held.current) setWords(use?.label ?? '');
  };

  const starting = Boolean(flags.panelStarting && !flags.panelResponsive);
  const asked = {
    control: live ? control : null,
    touches: close && !starting,
    onClick: click, onHover: hover, onPull: (key: string) => { drawn.current = printer.pull(key); },
    onLay: lay, onLift: printer.lift, onStep: (by: number) => { step(by); }, onTurn: turn, onBack: back,
    onInput: () => { if (live) noteInput(); },
  };
  const latest = useRef({ asked, onFull });
  useEffect(() => { latest.current = { asked, onFull }; });
  useEffect(() => {
    if (!hall.sit(part, vm.id, glass)) latest.current.onFull();
    const stop = listenAtPrinter(canvas, hall, () => ({ ...latest.current.asked, sheets: held.current !== null }));
    return () => {
      stop();
      canvas.title = '';
      hall.rise();
    };
  }, [canvas, glass, hall, part, vm.id]);

  return (
    <section aria-label={`Using ${vm.displayName}`}>
      <div className="museum-corner">
        <FullScreenButton />
        <button {...{ [LOCAL_KEYS_ATTR]: '' }} type="button" className="museum-icon" aria-label="Full page" title="Full page" onClick={onFull}>
          <Icon name="page" />
        </button>
      </div>
      {reads === 'sheets' && (
        <TakeButton
          onClick={() => {
            const key = hall.printers.rig?.held.leaf?.key;
            putDown();
            if (key) drawn.current = printer.carry(key) || drawn.current;
          }}
        />
      )}
      {reads && reads !== 'sheets' && <CarriedButtons onKeep={putCarried} onLeave={() => { putDown(); printer.leave(reads); }} />}
      {!holds && !close && (
        <Carried
          away={printer.onScanner}
          onOpen={read}
          onDrag={(at) => hall.printers.aim((at && hall.printers.rig?.scannerUnder(hall.rayAt(at))) ?? null)}
          onDrop={(printout, at) => {
            const over = hall.printers.rig?.scannerUnder(hall.rayAt(at))?.name;
            if (over) printer.layCarried(printout, over as Scanned);
          }}
        />
      )}
      <p className="museum-heard" aria-live="polite">{words}</p>
      {close && (session.turn.blocked ? <TurnNotice turn={session.turn} name={vm.displayName} />
        : starting ? <p className="museum-pill is-waiting is-low" role="status">The printer is starting…</p>
        : <Waiting phase={phase} onRetry={reconnectNow} />)}
    </section>
  );
}
