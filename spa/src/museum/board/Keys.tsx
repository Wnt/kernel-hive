import type { BoardLook, BoardPage } from './boardTypes';
import { KeyCap } from './KeyCap';

const NONE: ReadonlyMap<string, number> = new Map();

/** The keys of one page, drawn as they stand in their case. */
export function Keys({ page, look, pitch, row, down = NONE }: {
  page: BoardPage;
  look: BoardLook;
  pitch: number;
  row: number;
  /** How far down keys are, from 0 to 1. */
  down?: ReadonlyMap<string, number>;
}) {
  const [w, h] = [page.w * pitch, page.h * row];
  return (
    <svg xmlns="http://www.w3.org/2000/svg" className="key-board" viewBox={`0 0 ${w} ${h}`} width={w} height={h} fontFamily={look.font} fontWeight={look.weight} fontStyle={look.slanted ? 'italic' : undefined}>
      <defs>
        <linearGradient id="key-hollow">
          <stop offset="0" stopColor="#000" stopOpacity="0.1" />
          <stop offset="0.35" stopColor="#fff" stopOpacity="0.05" />
          <stop offset="0.7" stopColor="#fff" stopOpacity="0.13" />
          <stop offset="1" stopColor="#fff" stopOpacity="0" />
        </linearGradient>
      </defs>
      {page.keys.map((item) => <KeyCap key={item.id} item={item} look={look} pitch={pitch} row={row} depth={down.get(item.id) ?? 0} />)}
    </svg>
  );
}
