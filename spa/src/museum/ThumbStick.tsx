import { useRef, useState, type PointerEvent } from 'react';

const REACH = 44;

/** Walking by thumb: how far the knob is pulled says how fast, and to the rim one runs. */
export default function ThumbStick({ onPush }: { onPush: (push: { ahead: number; right: number; run: boolean }) => void }) {
  const middle = useRef<[number, number] | null>(null);
  const [knob, setKnob] = useState<[number, number]>([0, 0]);
  const move = ({ clientX, clientY }: PointerEvent) => {
    if (!middle.current) return;
    const [dx, dy] = [clientX - middle.current[0], clientY - middle.current[1]];
    const far = Math.hypot(dx, dy) || 1;
    const share = Math.min(1, REACH / far);
    setKnob([dx * share, dy * share]);
    const pull = Math.min(1, far / REACH);
    // The first few pixels do nothing, so that a resting thumb stands still.
    const speed = pull < 0.15 ? 0 : pull;
    onPush({ ahead: (-dy / far) * speed, right: (dx / far) * speed, run: far > REACH * 1.5 });
  };
  const end = () => {
    middle.current = null;
    setKnob([0, 0]);
    onPush({ ahead: 0, right: 0, run: false });
  };
  return (
    <div
      className="museum-stick"
      role="application"
      aria-label="Walk: pull the knob"
      onPointerDown={(event) => {
        const box = event.currentTarget.getBoundingClientRect();
        event.currentTarget.setPointerCapture(event.pointerId);
        middle.current = [box.left + box.width / 2, box.top + box.height / 2];
        move(event);
      }}
      onPointerMove={move}
      onPointerUp={end}
      onPointerCancel={end}
    >
      <span style={{ transform: `translate(${knob[0]}px, ${knob[1]}px)` }} />
    </div>
  );
}
