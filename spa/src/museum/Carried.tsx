import { useEffect, useRef, useState, useSyncExternalStore, type PointerEvent as Pointed } from 'react';
import { nameOf, pocket, written, type Printout } from './pocket';

const CLICK_PX = 7;
/** The paper as it is drawn, for a screen with two dots to the pixel. */
const [WIDE, HIGH] = [104, 147];

type Point = [number, number];

/** The printouts one carries, as they stick out at the edge of the picture: a press holds one up, and at the
 *  office printer it can be drawn onto the scanner. */
export default function Carried({ away, onOpen, onDrag, onDrop }: {
  /** Those that lie in the scanner. */
  away?: (printout: Printout) => boolean;
  onOpen: (printout: Printout) => void;
  /** One is drawn over the picture, or no longer. */
  onDrag?: (at: Point | null) => void;
  onDrop?: (printout: Printout, at: Point) => void;
}) {
  const printouts = useSyncExternalStore(pocket.subscribe, pocket.snapshot);
  if (!printouts.length) return null;
  return (
    <div className="museum-pocket" role="group" aria-label="Printouts you carry">
      {printouts.map((printout, i) => (
        <Paper key={printout.id} printout={printout} number={i + 1} away={away?.(printout) ?? false} onOpen={onOpen} onDrag={onDrag} onDrop={onDrop} />
      ))}
    </div>
  );
}

const UNDO_MS = 20_000;

/** Says that a printout was left behind, and gives it back. */
export function LeftBehind() {
  const left = useSyncExternalStore(pocket.subscribe, pocket.leftBehind);
  useEffect(() => {
    if (!left) return undefined;
    const timer = window.setTimeout(() => pocket.forget(), UNDO_MS);
    return () => window.clearTimeout(timer);
  }, [left]);
  return left && (
    <p className="museum-pill is-low" role="status">
      Left behind
      <button type="button" onClick={() => pocket.takeBack()}>Take it back</button>
    </p>
  );
}

function Paper({ printout, number, away, onOpen, onDrag, onDrop }: {
  printout: Printout;
  number: number;
  away: boolean;
  onOpen: (printout: Printout) => void;
  onDrag?: (at: Point | null) => void;
  onDrop?: (printout: Printout, at: Point) => void;
}) {
  const picture = useRef<HTMLCanvasElement>(null);
  const grip = useRef<{ from: Point; far: boolean } | null>(null);
  /** The click that ends a drag is none. */
  const dragged = useRef(false);
  const [drawn, setDrawn] = useState<Point | null>(null);
  useEffect(() => {
    let left = false;
    const [page] = written(printout.leaves[0]).pages;
    if (typeof page === 'string') return undefined;
    void Promise.resolve(page(WIDE * 3)).then((sheet) => {
      const pen = left ? null : picture.current?.getContext('2d');
      if (!pen) return;
      pen.imageSmoothingQuality = 'high';
      pen.drawImage(sheet, 0, 0, WIDE, HIGH);
    }, (error: unknown) => console.warn('[museum]', error));
    return () => { left = true; };
  }, [printout]);

  const move = (event: Pointed) => {
    const { current: held } = grip;
    if (!held || !onDrop || away) return;
    const by: Point = [event.clientX - held.from[0], event.clientY - held.from[1]];
    held.far ||= Math.hypot(...by) > CLICK_PX;
    if (!held.far) return;
    setDrawn(by);
    onDrag?.([event.clientX, event.clientY]);
  };
  const lift = (event: Pointed) => {
    const far = grip.current?.far;
    grip.current = null;
    if (!far) return;
    dragged.current = true;
    setDrawn(null);
    onDrag?.(null);
    if (event.type === 'pointerup') onDrop?.(printout, [event.clientX, event.clientY]);
  };
  const name = nameOf(printout);
  return (
    <button
      type="button"
      className={`museum-carried${printout.leaves.length > 1 ? ' is-many' : ''}${away ? ' is-away' : ''}${drawn ? ' is-drawn' : ''}`}
      style={drawn ? { transform: `translate(${drawn[0]}px, ${drawn[1]}px)` } : undefined}
      aria-label={name}
      title={name}
      onPointerDown={(event) => {
        event.currentTarget.setPointerCapture(event.pointerId);
        grip.current = { from: [event.clientX, event.clientY], far: false };
        dragged.current = false;
      }}
      onPointerMove={move}
      onPointerUp={lift}
      onPointerCancel={lift}
      onClick={() => { if (!dragged.current) onOpen(printout); }}
    >
      <canvas ref={picture} width={WIDE} height={HIGH} />
      <kbd aria-hidden="true">{number}</kbd>
    </button>
  );
}
