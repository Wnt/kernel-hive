import { useEffect, useRef, useState } from 'react';
import { did } from '../data/presence';
import FullScreenButton from './FullScreen';
import type { Hall } from './hall/engine';
import type { KitPart } from './hall/kit';
import type { Unit } from './hall/place';
import Icon from './icons';
import { labelAt } from './labelAt';

/** A machine in all its parts. A tap on one says what it is; a tap beside them all,
 *  or the sign in the corner, puts the machine together again. */
export default function TakeApart({ hall, part, station, name, unit, onClose }: {
  hall: Hall;
  part: number;
  station: string;
  name: string;
  unit: Unit;
  onClose: () => void;
}) {
  const [state, setState] = useState<'coming' | 'open' | 'failed'>('coming');
  const [chosen, setChosen] = useState<KitPart | null>(null);
  useEffect(() => {
    let left = false;
    hall.takeApart(part, station, unit, (one) => {
      if (left) return;
      if (one) did('part', station);
      setChosen(one);
    }).then(
      () => { if (!left) setState('open'); },
      (error: unknown) => {
        console.warn('[museum]', error);
        if (!left) setState('failed');
      },
    );
    return () => {
      left = true;
      hall.bench.close(); // everything goes back in its place
    };
  }, [hall, part, station, unit]);
  return (
    <section aria-label={`Taking apart: ${name}`}>
      <div className="museum-corner">
        {state === 'open' && (
          <button type="button" className="museum-icon" aria-label="The other side" title="The other side" onClick={() => hall.bench.otherSide()}>
            <Icon name="around" />
          </button>
        )}
        <FullScreenButton />
        <button type="button" className="museum-icon" aria-label="Put it together" title="Put it together" onClick={onClose}>
          <Icon name="together" />
        </button>
      </div>
      {state !== 'open' && (
        <p className={`museum-pill${state === 'coming' ? ' is-waiting' : ''}`} role="status">
          {state === 'coming' ? 'Fetching the parts…' : 'The parts did not load.'}
        </p>
      )}
      {state === 'open' && <ApartSlider hall={hall} />}
      {chosen && <PartLabel key={chosen.id} hall={hall} part={chosen} />}
    </section>
  );
}

/** Moves the parts to and fro. It follows them until one takes hold of it. */
function ApartSlider({ hall }: { hall: Hall }) {
  const slider = useRef<HTMLInputElement>(null);
  const held = useRef(false);
  useEffect(() => {
    let next = 0;
    const follow = () => {
      if (held.current || !slider.current) return;
      const { apart } = hall.bench;
      slider.current.value = String(apart);
      if (apart < 1) next = requestAnimationFrame(follow);
    };
    follow();
    return () => cancelAnimationFrame(next);
  }, [hall]);
  return (
    <input
      ref={slider}
      className="museum-apart"
      type="range"
      min={0}
      max={1}
      step="any"
      defaultValue={0}
      aria-label="How far it is taken apart"
      onInput={(event) => {
        held.current = true;
        hall.bench.steer(event.currentTarget.valueAsNumber);
      }}
      // The keys are for the hall again, not for the slider.
      onPointerUp={(event) => event.currentTarget.blur()}
    />
  );
}

/** The name of a part, with a line to where it was touched. */
function PartLabel({ hall, part }: { hall: Hall; part: KitPart }) {
  const frame = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const place = () => {
      const at = hall.partAt();
      const { current: box } = frame;
      const words = box?.querySelector('p');
      if (!at || !box || !words) return;
      const { left, top, end } = labelAt(at, [words.offsetWidth, words.offsetHeight], [box.clientWidth, box.clientHeight]);
      words.style.transform = `translate(${left}px, ${top}px)`;
      const line = { x1: at[0], y1: at[1], x2: end[0], y2: end[1] };
      for (const one of box.querySelectorAll('line')) for (const [key, value] of Object.entries(line)) one.setAttribute(key, String(value));
      box.querySelector('circle')!.setAttribute('transform', `translate(${at.join(' ')})`);
    };
    place();
    hall.onDrawn = place;
    return () => { hall.onDrawn = null; };
  }, [hall, part]);
  return (
    <div ref={frame} className="museum-part">
      <svg aria-hidden="true"><line /><line /><circle r={5} /></svg>
      <p role="status"><b>{part.name}</b>{part.note}</p>
    </div>
  );
}
