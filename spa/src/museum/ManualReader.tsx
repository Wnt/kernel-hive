import { useEffect, useRef, useState } from 'react';
import type { Hall } from './hall/engine';
import { listenAtPapers } from './papersInput';

/** The paper guide of a machine, held up to be read. A press beside it, or Escape, puts it down. */
export default function ManualReader({ hall, canvas, part, station, printed, onLeave }: {
  hall: Hall;
  canvas: HTMLCanvasElement;
  part: number;
  station: string;
  /** Not the guide but what the machine's own printer printed. */
  printed: boolean;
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
    hall.takeManual(part, station, printed).then((taken) => {
      if (left) return;
      if (taken) say();
      else leave.current(false);
    }, (error: unknown) => {
      console.warn('[museum]', error);
      if (!left) leave.current(false);
    });
    const stop = listenAtPapers(canvas, hall, () => ({
      onStep: step,
      // After the last page one is back at the first.
      onSheet: (on) => { if (!step(on || 1)) step(-held.at); },
      onBack: (byKey) => leave.current(byKey),
    }));
    return () => {
      left = true;
      stop();
      hall.putManual();
    };
  }, [canvas, hall, part, printed, station]);

  return <p className="museum-heard" aria-live="polite">{words}</p>;
}
