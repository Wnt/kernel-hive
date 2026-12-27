import { useEffect, useRef, useState } from 'react';
import type { Hall } from './hall/engine';
import Icon from './icons';
import { listenAtPapers } from './papersInput';
import { pocket, type Printout } from './pocket';

/** Papers held up to be read: the guide of a machine, what its own printer printed, or what the visitor carries.
 *  A press beside them, or Escape, puts them down. */
export default function ManualReader({ hall, canvas, part, station, printed, carried, onBack, onFull, onLeave }: {
  hall: Hall;
  canvas: HTMLCanvasElement;
  part: number;
  station: string;
  /** Not the guide but what the machine's own printer printed. */
  printed: boolean;
  /** What the visitor carries, wherever it is from. */
  carried?: Printout;
  onBack: (carried: Printout) => void;
  /** The visitor cannot carry more. */
  onFull: () => void;
  /** byKey: Escape is still held down. */
  onLeave: (byKey: boolean) => void;
}) {
  const [words, setWords] = useState('');
  const leave = useRef(onLeave);
  useEffect(() => { leave.current = onLeave; });

  useEffect(() => {
    let left = false;
    const { held } = hall.manuals;
    const say = () => setWords(held.leaf?.words ?? '');
    const step = (by: number) => {
      if (!held.step(by)) return false;
      hall.unzoom();
      say();
      return true;
    };
    const press = (on: number) => {
      // One reads the front, then the back, then the next sheet, and after the last one the first.
      if (on ? step(on) : held.side === 0 && held.turn()) { hall.redraw(); return; }
      if (step(1) || step(-held.at)) return;
      if (held.turn()) hall.redraw();
    };
    if (carried) hall.read(carried.leaves);
    (carried ? Promise.resolve(true) : hall.takeManual(part, station, printed)).then((taken) => {
      if (left) return;
      if (taken) say();
      else leave.current(false);
    }, (error: unknown) => {
      console.warn('[museum]', error);
      if (!left) leave.current(false);
    });
    const stop = listenAtPapers(canvas, hall, () => ({
      onStep: step,
      onSheet: press,
      onBack: (byKey) => leave.current(byKey),
    }));
    return () => {
      left = true;
      stop();
      hall.putManual();
    };
  }, [canvas, carried, hall, part, printed, station]);

  const take = () => {
    const torn = hall.torn(part, station);
    if (torn && !pocket.take(torn)) onFull();
    leave.current(false);
  };
  return (
    <>
      <p className="museum-heard" aria-live="polite">{words}</p>
      {carried ? <PaperButton back onClick={() => { onBack(carried); leave.current(false); }} />
        : printed && <PaperButton onClick={take} />}
    </>
  );
}

/** Takes the papers in hand along, or puts them back where they are from. */
export function PaperButton({ back = false, onClick }: { back?: boolean; onClick: () => void }) {
  return (
    <button type="button" className="museum-take" onClick={onClick}>
      <Icon name={back ? 'back' : 'bag'} />
      {back ? 'Put it back' : 'Take it along'}
    </button>
  );
}
