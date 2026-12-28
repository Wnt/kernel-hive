import type { StreamControlHandle } from '../../three/useStreamControl';
import type { Glyph } from '../../ui/device/deviceTypes';

/** Something printed on a key. Places are shares of its top, sizes pixels on a key as wide as a thumb needs. */
export interface Mark {
  text?: string;
  glyph?: Glyph;
  /** A sign that only computer keyboards have (signs.tsx). */
  sign?: 'win' | 'menu' | 'cbm' | 'amiga' | 'amigaOpen' | 'apple' | 'appleOpen' | 'command' | 'upLeft' | 'upRight' | 'downLeft' | 'downRight';
  /** One or two graphic signs of a Commodore, on the front of the key if not `top` (petscii.tsx). */
  signs?: string;
  x: number;
  /** The middle of the print. */
  y: number;
  size: number;
  anchor?: 'start' | 'middle' | 'end';
  /** On the side towards the typist, not on top. */
  front?: boolean;
  /** Above the key, on the plate that the keys come through. */
  plate?: boolean;
  /** On the lower part of an L-shaped key, which is wider. */
  foot?: boolean;
  /** Graphic signs on top of the key. */
  top?: boolean;
  /** In place of the board's ink. */
  ink?: string;
}

/** A key of the real keyboard, in key pitches from the upper left corner. */
export interface BoardKey {
  id: string;
  /** What a screen reader says. */
  name: string;
  x: number;
  y: number;
  w: number;
  h: number;
  tone: string;
  marks: Mark[];
  /** The upper left corner that an L-shaped Enter key lacks. */
  notch?: { w: number; h: number };
}

/** A part of the keyboard that is shown at a time. */
export interface BoardPage {
  id: 'all' | 'main' | 'more' | 'pad';
  w: number;
  h: number;
  keys: BoardKey[];
}

/** How the keys of one keyboard are made. */
export interface BoardLook {
  /** The case round the keys, and the well they stand in. */
  shell: string;
  well: string;
  tones: Record<string, string>;
  ink: string;
  font: string;
  weight: number;
  slanted?: boolean;
  /** How far the top of a key lies inside its foot, in pixels: at the sides, behind, and towards the typist. */
  slope: { side: number; back: number; front: number };
  round: number;
  /** The corners of its foot, and the space from key to key, if they are not those of a keyboard with high keys. */
  foot?: number;
  gap?: number;
  /** The print above each key, on the plate they come through: how high it is. */
  plate?: number;
}

export interface BoardSender {
  press: (id: string) => void;
  release: (id: string) => void;
  /** How far down each key is, from 0 to 1. The same map until something changes. */
  snapshot: () => ReadonlyMap<string, number>;
  subscribe: (changed: () => void) => () => void;
  /** Nothing stays pressed. */
  releaseAll: () => void;
  /** The keys of a PC that a key stands for, where the machine is told such. */
  codesOf?: (id: string) => string[];
}

export interface Board {
  look: BoardLook;
  /** The whole keyboard with its keys where they really are. */
  full: BoardPage;
  /** Its middle block alone, for a page that is wide but not wide enough. */
  middle?: (tall: boolean) => BoardPage;
  /** Keys that the machine's program wants and the real keyboard lacks, behind the whole one. */
  beyond?: BoardPage;
  /** The same keys closed up for the width of a phone; the first is the one to type on. */
  narrow: BoardPage[];
  sender: (control: () => StreamControlHandle | null) => BoardSender;
}
