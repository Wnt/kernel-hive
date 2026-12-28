import { useEffect, useRef, useState } from 'react';
import { readingZoom } from './guideAside';
import type { Hall } from './hall/engine';
import Icon from './icons';
import { listenAtPapers } from './papersInput';
import { pocket, type Printout } from './pocket';

/** Papers held up to be read: the guide of a machine, what its own printer printed, or what the visitor carries.
 *  A press beside them, or Escape, puts them down. */
export default function ManualReader({ hall, canvas, part, station, printed = false, carried, onLeft, onFull, onLeave }: {
  hall: Hall;
  canvas: HTMLCanvasElement;
  part: number;
  station: string;
  /** Not the guide but what the machine's own printer printed. */
  printed?: boolean;
  /** What the visitor carries, wherever it is from. */
  carried?: Printout;
  onLeft?: (carried: Printout) => void;
  /** The visitor cannot carry more. */
  onFull?: () => void;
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
    const fit = () => (carried || printed ? 1 : readingZoom(window.innerWidth, window.innerHeight));
    const refit = () => { if (held.open) hall.unzoom(fit()); };
    window.addEventListener('resize', refit);
    const step = (by: number) => {
      if (!held.step(by)) return false;
      hall.unzoom(fit());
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
      if (taken) {
        hall.unzoom(fit());
        say();
      } else leave.current(false);
    }, (error: unknown) => {
      console.warn('[museum]', error);
      if (!left) leave.current(false);
    });
    const stop = listenAtPapers(canvas, hall, () => ({
      onStep: step,
      onSheet: press,
      onBack: (byKey) => leave.current(byKey),
      scrolls: () => fit() > 1 && hall.zoomed < fit() * 1.05,
    }));
    return () => {
      left = true;
      window.removeEventListener('resize', refit);
      stop();
      hall.putManual();
    };
  }, [canvas, carried, hall, part, printed, station]);

  const take = () => {
    const torn = hall.torn(part, station);
    if (torn && !pocket.take(torn)) onFull?.();
    leave.current(false);
  };
  return (
    <>
      <p className="museum-heard" aria-live="polite">{words}</p>
      {carried ? <CarriedButtons onKeep={() => leave.current(false)} onLeave={() => { onLeft?.(carried); leave.current(false); }} />
        : printed && <TakeButton onClick={take} />}
    </>
  );
}

/** Takes the papers in hand along. */
export function TakeButton({ onClick }: { onClick: () => void }) {
  return (
    <div className="museum-takes">
      <button type="button" className="museum-take" onClick={onClick}><Icon name="bag" />Take it along</button>
    </div>
  );
}

/** What becomes of a printout one carries and holds up. A press beside it keeps it, too. */
export function CarriedButtons({ onKeep, onLeave }: { onKeep: () => void; onLeave: () => void }) {
  return (
    <div className="museum-takes">
      <button type="button" className="museum-take is-leave" onClick={onLeave}>Leave it behind</button>
      <button type="button" className="museum-take" onClick={onKeep}><Icon name="bag" />Keep it</button>
    </div>
  );
}
