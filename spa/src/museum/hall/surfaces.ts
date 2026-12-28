// One stream can carry the pictures of several things that stand in the hall, such as a terminal's
// paper and the tube beside it. The station keeps them always in the same places of its one window,
// which the flat page shows whole; here each is laid on the part of the model that it belongs to.
import type { Mesh, Texture } from 'three';

/** Left, top, width and height, as shares of the picture. */
export type Area = [number, number, number, number];
interface Surface {
  area: Area;
  /** Print on something that has the light of the room, not a picture that shines by itself. */
  print?: true;
  /** How strongly the glass mirrors the hall while the machine is in use, if not as other screens do (exact.ts). */
  glare?: number;
}
interface Place {
  at: string;
  /** The lamp word (LampWords.on) that sends the eye there, or that keeps it away. */
  when?: string;
  unless?: string;
  /** How much of its height one looks at, from the foot, and from how far above it, in radians: print is too small to read with all of it and the keys in sight. */
  low: number;
  down: number;
  /** For a panel without a picture, which has no name of its own in the model: what is on it. */
  parts?: RegExp;
}
interface Window {
  /** Only a picture of this size is laid out so: one of before the change fills the screen as it did. */
  size: [number, number];
  /** By the name of the node in the model, or in one that stands with it. */
  on: Record<string, Surface>;
  /** Where one sits, if not at the `screen`: the first of these that the machine asks for. */
  seats?: Place[];
}

/** An area in pixels, as in the source of the station's window. */
const cut = ([wide, high]: [number, number], [left, top, w, h]: Area): Area => [left / wide, top / high, w / wide, h / high];
const FULL_HD: [number, number] = [1920, 1080];
const PDP1: [number, number] = [1920, 1088];
const has = (table: object, key: string) => Object.prototype.hasOwnProperty.call(table, key);

const WINDOWS: Record<string, Window> = {
  // scripts/pdp7/glass/glass.c: the paper is 840 wide down to the carriage (BASE), the display a square of 1080.
  // A few pixels less of each, or the edge of the one would shine through at the edge of the other.
  // Its tube leans back under the lamps of the ceiling, and is black but for thin letters.
  pdp7: {
    size: FULL_HD,
    on: { screen: { area: cut(FULL_HD, [846, 6, 1068, 1068]), glare: 0.01 }, paper: { area: cut(FULL_HD, [0, 0, 836, 966]), print: true } },
    seats: [{ at: 'paper', unless: 'scope', low: 0.62, down: 0.36 }],
  },
  // scripts/pdp1/src/pdp1view.c: the glass of the tube is a square of 1088 (WIN), the typewriter's paper 832 wide.
  // The operator's console is the model's own, and the key C goes there and back.
  pdp1: {
    size: PDP1,
    on: { screen: { area: cut(PDP1, [0, 0, 1086, 1088]) }, paper: { area: cut(PDP1, [1092, 4, 824, 1082]), print: true } },
    seats: [
      { at: 'console', when: 'console', low: 1, down: 0.2, parts: /^(lever_|button_|lamp_pc_)/ },
      { at: 'paper', when: 'typewriter', low: 0.62, down: 0.36 },
    ],
  },
};

const sizeOf = ({ image }: Texture) => {
  const { width, height, videoWidth, videoHeight, displayWidth, displayHeight } = image as Partial<HTMLVideoElement & VideoFrame> ?? {};
  return [displayWidth || videoWidth || width || 0, displayHeight || videoHeight || height || 0];
};

/** What of a picture belongs on a part of a machine; null when the picture is for the screen alone.
 *  Posters are smaller copies of the window, so only the shape has to be the same. */
export function surfaceOf(id: string, name: string, picture: Texture | null | undefined): Surface | null {
  const window = has(WINDOWS, id) ? WINDOWS[id] : null;
  if (!window || !picture) return null;
  const [wide, high] = sizeOf(picture);
  if (!wide || !high || Math.abs((wide / high) * (window.size[1] / window.size[0]) - 1) > 0.01) return null;
  return has(window.on, name) ? window.on[name] : null;
}

/** The name under which a mesh may have a picture: its own, or that of the group it is in. */
export const surfaceName = (id: string, { name, parent }: Mesh): string | null => {
  const on = has(WINDOWS, id) ? WINDOWS[id].on : { screen: null };
  return [name, parent?.name ?? ''].find((one) => has(on, one)) ?? null;
};

/** What whoever sits at the machine looks at. */
export function seatedAt(id: string, picture: Texture | null, on: readonly string[]): string {
  if (!surfaceOf(id, 'screen', picture)) return 'screen';
  return WINDOWS[id].seats?.find(({ when, unless }) => (!when || on.includes(when)) && !(unless && on.includes(unless)))?.at ?? 'screen';
}

/** How close one comes to that. */
export const closeUp = (id: string, name: string) => (has(WINDOWS, id) && WINDOWS[id].seats?.find(({ at }) => at === name)) || null;

const pieces = new WeakMap<Texture, Map<string, Texture>>();

/** The same picture with a place of its own on it. It is one image on the graphics card however many surfaces
 *  show it, and goes when the picture does. */
export function pieceOf(picture: Texture, name: string, [left, top, width, height]: Area): Texture {
  let all = pieces.get(picture);
  if (!all) {
    const made = new Map<string, Texture>();
    all = made;
    pieces.set(picture, made);
    const end = () => {
      picture.removeEventListener('dispose', end);
      pieces.delete(picture);
      for (const piece of made.values()) piece.dispose();
    };
    picture.addEventListener('dispose', end);
  }
  let piece = all.get(name);
  if (!piece) {
    piece = picture.clone();
    // A new frame is told to the picture alone, so its pieces go by the count of that.
    Object.defineProperty(piece, 'version', { get: () => picture.version, set: () => {} });
    all.set(name, piece);
  }
  piece.offset.set(left, top);
  piece.repeat.set(width, height);
  return piece;
}
