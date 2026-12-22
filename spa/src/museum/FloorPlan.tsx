import { useMemo } from 'react';
import type { Stop, Tour } from './hall/engine';
import { placed } from './hall/ground';

// The building seen from above, drawn with the front door at the bottom. Every
// room and every machine in it is a place to walk to.

export default function FloorPlan({ tour, stop, part, onGo }: {
  tour: Tour;
  stop: Stop | null;
  part: number;
  onGo: (stop: Stop) => void;
}) {
  const rooms = useMemo(() => tour.parts.map((one) => {
    const outline = one.walk.outline.map(placed(one.place));
    return { outline, points: outline.map(([x, z]) => `${x.toFixed(2)},${z.toFixed(2)}`).join(' ') };
  }), [tour]);
  const box = useMemo(() => {
    const [xs, zs] = [0, 1].map((k) => rooms.flatMap(({ outline }) => outline.map((point) => point[k])));
    const [x, z] = [Math.min(...xs) - 1, Math.min(...zs) - 1];
    return [x, z, Math.max(...xs) + 1 - x, Math.max(...zs) + 1 - z].join(' ');
  }, [rooms]);
  return (
    <svg className="museum-plan" viewBox={box} role="group" aria-label="Floor plan">
      {rooms.map(({ points }, i) => (
        <polygon
          key={tour.parts[i].file}
          className={`museum-plan-room${i === part ? ' is-here' : ''}`}
          points={points}
          fill={tour.parts[i].color ?? '#f6f1e8'}
          onClick={() => onGo(tour.stops.find((one) => one.part === i)!)}
        >
          <title>{tour.parts[i].label}</title>
        </polygon>
      ))}
      {tour.stops.map((one) => one.station && (
        <circle key={one.key} className="museum-plan-desk" cx={one.at[0]} cy={one.at[1]} r={0.65} onClick={() => onGo(one)}>
          <title>{tour.parts[one.part].machines.find(({ id }) => id === one.station)?.name}</title>
        </circle>
      ))}
      {stop && (
        <path
          className="museum-plan-you"
          d="M0 -2.4 L1.7 1.9 L0 1 L-1.7 1.9 Z"
          transform={`translate(${stop.at[0]} ${stop.at[1]}) rotate(${(-stop.view.yaw * 180) / Math.PI})`}
        />
      )}
    </svg>
  );
}
