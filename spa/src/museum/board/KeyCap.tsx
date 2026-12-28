import { memo } from 'react';
import { GlyphMark } from '../../ui/device/glyphs';
import type { BoardKey, BoardLook, Mark } from './boardTypes';
import { darker, lighter } from './shade';
import { Petscii } from './petscii';
import { Sign } from './signs';

type Point = [number, number];
/** The print is made for keys this wide. */
const PRINTED_AT = 36;
/** How far a key goes down on the page. */
const TRAVEL = 4;

/** An outline with its corners rounded off. */
function rounded(points: Point[], round: number): string {
  return `${points.map((at, i) => {
    const near = (other: Point): Point => {
      const [dx, dy] = [other[0] - at[0], other[1] - at[1]];
      const share = Math.min(0.5, round / Math.hypot(dx, dy));
      return [at[0] + dx * share, at[1] + dy * share];
    };
    const [from, to] = [near(points[(i || points.length) - 1]), near(points[(i + 1) % points.length])];
    return `${i ? 'L' : 'M'}${from.map((n) => n.toFixed(1))}Q${at.map((n) => n.toFixed(1))} ${to.map((n) => n.toFixed(1))}`;
  }).join('')}Z`;
}

/** The foot of a key and its top, clockwise from the upper left. */
function outlines(key: BoardKey, pitch: number, row: number, { side, back, front }: BoardLook['slope'], gap: number, plate: number) {
  const [w, h] = [key.w * pitch - gap, key.h * row - gap - plate];
  const [a, b] = key.notch ? [key.notch.w * pitch, key.notch.h * row] : [0, 0];
  const foot: Point[] = key.notch ? [[a, 0], [w, 0], [w, h], [0, h], [0, b], [a, b]] : [[0, 0], [w, 0], [w, h], [0, h]];
  const inward = ([x0, y0]: Point, [x1, y1]: Point): Point => (y0 === y1 ? [0, x1 > x0 ? back : -front] : [y1 > y0 ? -side : side, 0]);
  const top = foot.map((at, i): Point => {
    const [one, two] = [inward(foot[(i || foot.length) - 1], at), inward(at, foot[(i + 1) % foot.length])];
    return [at[0] + one[0] + two[0], at[1] + one[1] + two[1]];
  });
  return { foot, top, w, h };
}

type Box = [x: number, y: number, w: number, h: number];

function Print({ mark, box: [x0, y0, w, h], front, look, scale }: { mark: Mark; box: Box; front: number; look: BoardLook; scale: number }) {
  const ink = mark.ink ?? look.ink;
  // A word stays on its key, however narrow, and is as large as the others on such keys.
  const size = Math.min(mark.size * scale, mark.text && mark.text.length > 1 ? (w * 0.84) / (Math.max(mark.text.length, /..\D$/.test(mark.text) ? 6 : 3) * 0.54) : Infinity);
  const onFront = mark.front || (mark.signs && !mark.top);
  // Print in the corner of a wide key is as near the edge as on the others.
  const at = { x: x0 + mark.x * (mark.x < 0.4 ? Math.min(w, PRINTED_AT * scale) : w), y: onFront ? y0 + h + front / 2 : y0 + mark.y * h, size };
  if (mark.signs) return <Petscii {...at} signs={mark.signs} ink={ink} />;
  if (mark.sign) return <Sign {...at} sign={mark.sign} ink={ink} />;
  if (mark.glyph) return <GlyphMark {...at} name={mark.glyph} color={ink} width={0.14} />;
  // Half of a capital's height below the middle: 'central' is not the same everywhere.
  return <text x={at.x} y={at.y + size * 0.36} fontSize={size} fill={ink} textAnchor={mark.anchor ?? 'start'}>{mark.text}</text>;
}

/** One key, seen from above and a little from the front, as one sees one's own keyboard. */
export const KeyCap = memo(function KeyCap({ item, look, pitch, row, depth }: {
  item: BoardKey;
  look: BoardLook;
  pitch: number;
  row: number;
  /** 0 up, 1 pressed. */
  depth: number;
}) {
  const scale = Math.max(0.72, Math.min(1.35, Math.min(pitch, row * 0.9) / PRINTED_AT)) * (item.h < 0.7 ? 0.75 : 1);
  const gap = look.gap ?? 1.5;
  const plate = (look.plate ?? 0) * scale;
  const slope = { side: look.slope.side * scale, back: look.slope.back * scale, front: look.slope.front * scale };
  const { foot, top } = outlines(item, pitch, row, slope, gap, plate);
  const tone = look.tones[item.tone];
  const cap = rounded(top, look.round * scale);
  // The print of an L stands on its wide part.
  const [x0, y0] = top[0];
  const box: Box = [x0, y0, top[1][0] - x0, top[2][1] - y0];
  const lower: Box = item.notch ? [top[3][0], top[4][1], top[2][0] - top[3][0], top[2][1] - top[4][1]] : box;
  return (
    <g role="button" aria-label={item.name} transform={`translate(${(item.x * pitch + gap / 2).toFixed(1)} ${(item.y * row + gap / 2 + plate).toFixed(1)})`}>
      {item.marks.filter((mark) => mark.plate).map((mark) => <Print key={mark.text} mark={mark} box={[0, -plate, item.w * pitch - gap, plate]} front={0} look={look} scale={scale} />)}
      <g className="key-cap" style={{ transform: `translateY(${depth * TRAVEL}px)` }}>
        <path d={rounded(foot, look.foot ?? 3)} fill={darker(tone, 0.28)} />
        {!look.foot && foot.map((from, i) => {
          const next = (i + 1) % foot.length;
          const to = foot[next];
          const shade = from[1] === to[1] ? (to[0] > from[0] ? lighter(tone, 0.18) : darker(tone, 0.34)) : darker(tone, to[1] > from[1] ? 0.24 : 0.12);
          return <path key={i} d={`M${[from, to, top[next], top[i]].map((at) => at.map((n) => n.toFixed(1))).join('L')}Z`} fill={shade} />;
        })}
        <path d={cap} fill={tone} />
        <path d={cap} fill="url(#key-hollow)" />
        {depth > 0 && <path d={cap} fill="#7fa9dc" opacity={0.25 + 0.35 * depth} />}
        {item.marks.map((mark, i) => !mark.plate && <Print key={i} mark={mark} box={mark.foot ? lower : box} front={slope.front} look={look} scale={scale} />)}
      </g>
    </g>
  );
});
