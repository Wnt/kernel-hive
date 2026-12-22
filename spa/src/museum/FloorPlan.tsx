import { useMemo } from 'react';
import {
  AULA_FRONT,
  AULA_WIDTH,
  DESK,
  ROOM_WIDTH,
  toWorld,
  type Museum,
} from './plan';
import { AULA, placePose, roomPlace } from './visit';

// The building seen from above, drawn with the front door at the bottom. Every
// room and every desk on it is a place to walk to.

export default function FloorPlan({
  museum,
  at,
  onGo,
}: {
  museum: Museum;
  at: string;
  onGo: (at: string) => void;
}) {
  const reach = Math.max(0, ...museum.rooms.map((room) => room.depth)) + AULA_WIDTH / 2;
  const rooms = useMemo(() => museum.rooms.map((room) => {
    const a = toWorld(room, [-ROOM_WIDTH / 2, 0, 0]);
    const b = toWorld(room, [ROOM_WIDTH / 2, 0, -room.depth]);
    return {
      room,
      x: Math.min(a[0], b[0]),
      z: Math.min(a[2], b[2]),
      width: Math.abs(a[0] - b[0]),
      depth: Math.abs(a[2] - b[2]),
    };
  }), [museum]);
  const here = placePose(museum, at, 1.6);
  const heading = -here.yaw * 180 / Math.PI;
  return (
    <svg
      className="museum-plan"
      viewBox={`${-reach - 0.3} ${-museum.length - 0.3} ${reach * 2 + 0.6} ${museum.length + AULA_FRONT + 0.6}`}
      role="group"
      aria-label="Floor plan"
    >
      <rect
        className="museum-plan-aula"
        x={-AULA_WIDTH / 2}
        y={-museum.length}
        width={AULA_WIDTH}
        height={museum.length + AULA_FRONT}
        onClick={() => onGo(AULA)}
      />
      {rooms.map(({ room, x, z, width, depth }) => (
        <g key={room.key} className="museum-plan-room" onClick={() => onGo(roomPlace(room))}>
          <title>{room.label}</title>
          <rect x={x} y={z} width={width} height={depth} />
        </g>
      ))}
      {museum.stops.map((stop) => {
        const lengthwise = Math.abs(Math.cos(stop.rotY)) > 0.5;
        const [w, d] = lengthwise ? [DESK.width, DESK.depth] : [DESK.depth, DESK.width];
        return (
          <rect
            key={stop.key}
            className={`museum-plan-desk${stop.key === at ? ' is-here' : ''}`}
            x={stop.world[0] - w / 2 + 0.06}
            y={stop.world[2] - d / 2 + 0.06}
            width={w - 0.12}
            height={d - 0.12}
            onClick={() => onGo(stop.key)}
          >
            <title>{`${stop.entry.displayName} (${stop.entry.era_year})`}</title>
          </rect>
        );
      })}
      {rooms.map(({ room, x, z, width, depth }) => (
        <text
          key={room.key}
          className="museum-plan-label"
          x={x + width / 2}
          y={z + depth / 2}
          dominantBaseline="middle"
          textAnchor="middle"
        >
          {room.label}
        </text>
      ))}
      <path
        className="museum-plan-you"
        d="M0 -1 L0.72 0.8 L0 0.4 L-0.72 0.8 Z"
        transform={`translate(${here.position[0]} ${here.position[2]}) rotate(${heading})`}
      />
    </svg>
  );
}
