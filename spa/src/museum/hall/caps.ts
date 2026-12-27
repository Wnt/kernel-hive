// Finds the keys of a machine's keyboard in its model. The caps of a keyboard are one
// shape there, but no cap touches the next: each piece that hangs together is a cap, or
// part of one. The page has drawn the same keyboard with its keys where they really
// are (../board), so laying that drawing over the pieces tells which key each one is.
import { Box3, Matrix4, Vector3, type BufferAttribute, type Mesh } from 'three';
import type { BoardKey } from '../board/boardTypes';

/** Metres from one key to the next on most keyboards, and how much closer or wider some stand. */
const PITCH = 0.01905;
const CLOSER = [1, 1.02, 0.98, 0.96, 0.94, 0.9, 1.04, 0.76];
/** How much smaller than its place a cap may be, and how much larger, in pitches. */
const [LESS, MORE] = [0.5, 0.12];
/** Votes for a place of the drawing are counted in squares this large, in metres; so many of them are tried. */
const SQUARE = 0.004;
const TRIED = 5;
/** A piece belongs to a key when its middle is this near the key's, in pitches. */
const NEAR = 0.36;
/** Keys that stand a little beside their place in the drawing are looked for so far off, with a size so different. */
const [ASTRAY, UNLIKE] = [1.15, 0.45];
/** Or else a key is what covers this share of its place, or lies in it with this share of its own. */
const COVER = 0.5;
/** Half-high arrow keys are the lowest there are. */
const LOW = 0.36;
/** The parts of one cap overlap in height, but for so much, in metres. */
const LAYER = 0.002;
/** No cap is as large as this, and none so small. */
const [WIDEST, DEEPEST, LEAST] = [0.26, 0.05, 0.004];
/** The drawing fits when this share of its keys has been found. */
const ENOUGH = 0.8;
/** Rows are level when they rise by less than this from key to key. */
const LEVEL = 0.008;

/** A part of a mesh that hangs together: its triangles, and the room it takes in the frame of the keyboard. */
export interface Piece { mesh: Mesh; triangles: number[]; box: Box3; middle: Vector3 }
/** Where the drawing lies in the model: x and z of a point, from its place on the drawing in pitches. */
interface Fit { x: Flat; z: Flat }
type Flat = readonly [number, number, number];
export interface Found { id: string; pieces: Piece[] }

/** A mesh's points in a frame, and its parts that hang together as triangles. */
function split(mesh: Mesh, frame: Matrix4): { points: Vector3[]; parts: number[][] } {
  const { index, attributes } = mesh.geometry;
  const position = attributes.position as BufferAttribute;
  const into = new Matrix4().multiplyMatrices(frame, mesh.matrixWorld);
  const points = Array.from({ length: position.count }, (_, i) => new Vector3().fromBufferAttribute(position, i).applyMatrix4(into));
  if (!index) return { points, parts: [] };
  // Corners with several normals are several points at one place.
  const same = new Map<string, number>();
  const parent = points.map(({ x, y, z }, i) => {
    const key = `${Math.round(x * 2e4)},${Math.round(y * 2e4)},${Math.round(z * 2e4)}`;
    const first = same.get(key);
    if (first === undefined) same.set(key, i);
    return first ?? i;
  });
  const root = (i: number) => {
    let up = i;
    while (parent[up] !== up) { parent[up] = parent[parent[up]]; up = parent[up]; }
    return up;
  };
  for (let i = 0; i < index.count; i += 3) {
    const a = root(index.getX(i));
    parent[root(index.getX(i + 1))] = a;
    parent[root(index.getX(i + 2))] = a;
  }
  const parts = new Map<number, number[]>();
  for (let i = 0; i < index.count; i += 3) {
    const at = root(index.getX(i));
    const part = parts.get(at);
    if (part) part.push(i / 3); else parts.set(at, [i / 3]);
  }
  return { points, parts: [...parts.values()] };
}

/** What may be a cap among the parts of some meshes, in a frame. `turn`: how far the keyboard stands turned there, in
 *  radians; the pieces are measured along its rows. */
export function piecesOf(meshes: Iterable<Mesh>, frame = new Matrix4()): { pieces: Piece[]; turn: number } {
  const halves = [...meshes].map((mesh) => ({ mesh, ...split(mesh, frame) }));
  const make = (turn: number) => {
    const level = new Matrix4().makeRotationY(-turn);
    return halves.flatMap(({ mesh, points, parts }) => {
      const index = mesh.geometry.index!;
      const turned = turn ? points.map((point) => point.clone().applyMatrix4(level)) : points;
      return parts.flatMap((triangles) => {
        const box = new Box3();
        for (const one of triangles) for (let k = 0; k < 3; k += 1) box.expandByPoint(turned[index.getX(one * 3 + k)]);
        const { x, z } = box.getSize(new Vector3());
        if (x > WIDEST || z > DEEPEST || Math.max(x, z) < LEAST) return [];
        return [{ mesh, triangles, box, middle: box.getCenter(new Vector3()) }];
      });
    });
  };
  const pieces = make(0);
  const turn = turnOf(pieces);
  return { pieces: turn ? make(turn) : pieces, turn };
}

/** How far the rows are from level: the way from a key to its neighbour, as most of them have it. */
function turnOf(pieces: Piece[]): number {
  const counts = new Map<number, number[]>();
  for (const { middle } of pieces) {
    for (const other of pieces) {
      const [x, z] = [other.middle.x - middle.x, other.middle.z - middle.z];
      if (x < 0.7 * PITCH || Math.abs(z) > x || Math.hypot(x, z) > 1.04 * PITCH || Math.abs(other.middle.y - middle.y) > 0.004) continue;
      const turn = -Math.atan2(z, x);
      const slot = Math.round(turn * 40);
      counts.set(slot, [...(counts.get(slot) ?? []), turn]);
    }
  }
  const most = [...counts.values()].reduce<number[]>((a, b) => (b.length > a.length ? b : a), []);
  const turn = most.reduce((sum, one) => sum + one, 0) / most.length;
  return most.length < 10 || Math.abs(turn) < LEVEL ? 0 : turn;
}

const middleOf = ({ x, y, w, h }: BoardKey) => [x + w / 2, y + h / 2] as const;
const sizeOf = ({ box: { min, max } }: Piece) => [max.x - min.x, max.z - min.z] as const;
const placed = ({ x, z }: Fit, [u, v]: readonly [number, number]) => [x[0] + x[1] * u + x[2] * v, z[0] + z[1] * u + z[2] * v] as const;
const pitchOf = ({ x, z }: Fit) => Math.hypot(x[1], z[1]);

const alike = (piece: Piece, { w, h }: BoardKey, pitch: number, more = MORE) => {
  const like = (size: number, wanted: number) => size > (wanted - LESS) * pitch && size < (wanted + more) * pitch;
  const [wide, deep] = sizeOf(piece);
  return like(wide, w) && like(deep, h);
};

/** The three numbers of the flat map that comes nearest to these values at these points. */
export function flat(points: (readonly [number, number])[], values: number[]): Flat | null {
  const n = points.length;
  const sum = (of: (x: number, y: number, v: number) => number) => points.reduce((all, [x, y], i) => all + of(x, y, values[i]), 0);
  const [sx, sy, sv] = [sum((x) => x), sum((_, y) => y), sum((_x, _y, v) => v)];
  const [xx, xy, yy] = [sum((x) => x * x) - (sx * sx) / n, sum((x, y) => x * y) - (sx * sy) / n, sum((_, y) => y * y) - (sy * sy) / n];
  const [xv, yv] = [sum((x, _, v) => x * v) - (sx * sv) / n, sum((_, y, v) => y * v) - (sy * sv) / n];
  const det = xx * yy - xy * xy;
  if (n < 4 || Math.abs(det) < 1e-6) return null;
  const [a, b] = [(xv * yy - yv * xy) / det, (yv * xx - xv * xy) / det];
  return [(sv - a * sx - b * sy) / n, a, b];
}

/** The places where most pieces agree with a key of their size, the best first. */
function guesses(pieces: Piece[], keys: BoardKey[], closer: number): Fit[] {
  const pitch = PITCH * closer;
  const votes = new Map<number, number>();
  for (const key of keys) {
    const [u, v] = middleOf(key);
    for (const piece of pieces) {
      if (!alike(piece, key, pitch)) continue;
      const [x, z] = [piece.middle.x - u * pitch, piece.middle.z - v * pitch].map((far) => Math.floor(far / SQUARE) + 4096);
      for (let i = 0; i < 4; i += 1) {
        const name = (x + (i & 1)) * 8192 + z + (i >> 1);
        votes.set(name, (votes.get(name) ?? 0) + 1);
      }
    }
  }
  return [...votes].sort((a, b) => b[1] - a[1]).slice(0, TRIED).map(([name]) => ({
    x: [(Math.floor(name / 8192) - 4096) * SQUARE, pitch, 0], z: [((name % 8192) - 4096) * SQUARE, 0, pitch],
  }));
}

/** Lays the drawing better, on the pieces that are near its keys now. */
function better(fit: Fit, pieces: Piece[], keys: BoardKey[]): { fit: Fit; count: number } {
  let [best, count] = [fit, 0];
  for (let round = 0; round < 6; round += 1) {
    const pitch = pitchOf(best);
    const pairs = keys.flatMap((key) => {
      const [x, z] = placed(best, middleOf(key));
      let [near, far]: [Piece | null, number] = [null, NEAR * pitch];
      for (const piece of pieces) {
        const off = Math.hypot(piece.middle.x - x, piece.middle.z - z);
        if (off < far && alike(piece, key, pitch)) [near, far] = [piece, off];
      }
      return near ? [{ place: middleOf(key), at: near.middle }] : [];
    });
    count = pairs.length;
    const [x, z] = (['x', 'z'] as const).map((axis) => flat(pairs.map(({ place }) => place), pairs.map(({ at }) => at[axis])));
    if (!x || !z) break;
    best = { x, z };
  }
  return { fit: best, count };
}

/** The pieces that lie on a key's place, moved by `by`: one as large as the key, and what is on or in it. */
function under(fit: Fit, key: BoardKey, pieces: Piece[], by: readonly [number, number] = [0, 0], more = MORE): Piece[] {
  const pitch = pitchOf(fit);
  const deep = Math.hypot(fit.x[2], fit.z[2]);
  const [x, z] = placed(fit, middleOf(key));
  const inside = pieces.filter((piece) => {
    const [wide, high] = sizeOf(piece);
    return Math.abs(piece.middle.x - x - by[0]) + wide / 2 < (key.w / 2 + more) * pitch && Math.abs(piece.middle.z - z - by[1]) + high / 2 < (key.h / 2 + more) * deep;
  });
  // The highest one as large as the key is its cap: feet and frames lie lower.
  const cap = inside.filter((piece) => alike(piece, key, pitch, more)).reduce<Piece | null>((a, b) => (a && a.box.max.y > b.box.max.y ? a : b), null);
  return cap ? inside.filter(({ box }) => box.max.y > cap.box.min.y - LAYER && box.min.y < cap.box.max.y + LAYER) : [];
}

/** Rows and blocks that stand a little beside their place in the drawing, such as function keys, found together. */
function astray(fit: Fit, keys: BoardKey[], free: Set<Piece>): Found[] {
  const pitch = pitchOf(fit);
  const rows = new Map<number, BoardKey[]>();
  for (const key of keys) rows.set(key.y, [...(rows.get(key.y) ?? []), key]);
  return [...rows.values()].flatMap((row) => {
    let best: Found[] = [];
    let least = Infinity;
    for (const key of row) {
      const [x, z] = placed(fit, middleOf(key));
      for (const piece of free) {
        const by = [piece.middle.x - x, piece.middle.z - z] as const;
        const far = Math.hypot(...by);
        if (far > ASTRAY * pitch || !alike(piece, key, pitch, UNLIKE)) continue;
        const found = row.map((one) => ({ id: one.id, pieces: under(fit, one, [...free], by, UNLIKE) })).filter(({ pieces }) => pieces.length);
        if (found.length < best.length || (found.length === best.length && far >= least)) continue;
        [best, least] = [found, far];
      }
    }
    for (const { pieces } of best) for (const piece of pieces) free.delete(piece);
    return best;
  });
}

/** For keys of another shape than in the drawing, as on the model of another country: the cap that covers most of
 *  their place, or else the nearest one left. An Enter key of two rows goes before the small one beside it. */
function covering(fit: Fit, keys: BoardKey[], found: Found[], free: Set<Piece>): Found[] {
  const pitch = pitchOf(fit);
  const caps = found.map(({ pieces }) => Math.max(...pieces.map(({ box }) => box.max.y))).sort((a, b) => a - b);
  const [low, high] = [caps[0] - 2 * LAYER, caps[caps.length - 1] + 2 * LAYER];
  const left = [...free].filter((piece) => {
    const [w, d] = sizeOf(piece);
    return piece.box.max.y > low && piece.box.max.y < high && Math.min(w, d) > LOW * pitch;
  });
  const take = (key: BoardKey, worth: (piece: Piece, x: number, z: number) => number): Found[] => {
    const [x, z] = placed(fit, middleOf(key));
    let [cap, most]: [Piece | null, number] = [null, 0];
    for (const piece of left) {
      const [w, d] = sizeOf(piece);
      if (!free.has(piece) || w > (key.w + 1) * pitch || d > (key.h + 1.1) * pitch) continue;
      const is = worth(piece, x, z);
      if (is > most) [cap, most] = [piece, is];
    }
    if (cap) free.delete(cap);
    return cap ? [{ id: key.id, pieces: [cap] }] : [];
  };
  const covers = ({ w, h }: BoardKey) => (piece: Piece, x: number, z: number) => {
    const { box: { min, max } } = piece;
    const [wide, deep] = [w * pitch, h * pitch];
    const over = Math.max(0, Math.min(max.x, x + wide / 2) - Math.max(min.x, x - wide / 2)) * Math.max(0, Math.min(max.z, z + deep / 2) - Math.max(min.z, z - deep / 2));
    const [pw, pd] = sizeOf(piece);
    return over / Math.min(pw * pd, wide * deep) > COVER ? over : 0;
  };
  const nearest = ({ middle }: Piece, x: number, z: number) => ASTRAY * 1.4 * pitch - Math.hypot(middle.x - x, middle.z - z);
  const done = [...keys].sort((a, b) => Number(b.id === 'Enter') - Number(a.id === 'Enter')).flatMap((key) => take(key, covers(key)));
  const still = keys.filter(({ id }) => !done.some((one) => one.id === id));
  return [...done, ...still.flatMap((key) => take(key, nearest))];
}

/** Lays the drawing over the pieces and tells which of them each key is made of; null when it does not fit. */
export function findKeys(pieces: Piece[], keys: BoardKey[]): Found[] | null {
  let best: { fit: Fit; count: number } | null = null;
  for (const closer of CLOSER) {
    for (const guess of guesses(pieces, keys, closer)) {
      const tried = better(guess, pieces, keys);
      if (tried.count > (best?.count ?? 0)) best = tried;
    }
    if (best && best.count > 0.95 * keys.length) break;
  }
  if (!best) return null;
  const { fit } = best;
  const found = keys.map((key) => ({ id: key.id, pieces: under(fit, key, pieces) })).filter((one) => one.pieces.length);
  const free = new Set(pieces);
  for (const one of found) for (const piece of one.pieces) free.delete(piece);
  const missing = () => { const have = new Set(found.map(({ id }) => id)); return keys.filter(({ id }) => !have.has(id)); };
  found.push(...astray(fit, missing(), free));
  if (found.length) found.push(...covering(fit, missing(), found, free));
  return found.length < ENOUGH * keys.length ? null : found;
}
