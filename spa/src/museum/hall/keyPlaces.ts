// Where the keys of a machine are on its model, for machines whose own keys can be
// pressed in the hall. Nothing in the model has a name for it: each keycap is a
// piece of its own there, and keybed.ts finds it by its place.
//
// Places are in the model's own millimetres, x to the right, y up and z towards the
// visitor. Ids are the ids of the station's device drawing (ui/device), so both show
// the same key and send the same thing.

/** Which key a stick is, pushed each way and pressed. */
export interface Stick { up: string; down: string; left: string; right: string; press: string }

export interface KeyPlace {
  key: string | Stick;
  x: [number, number];
  z: [number, number];
}

/** Keys that lie in one plane. */
export interface KeyField {
  /** The way the keys face. */
  up: [number, number, number];
  /** Between which heights their pieces are. */
  y: [number, number];
  /** How far a key goes down. */
  travel: number;
  places: KeyPlace[];
}

export interface KeyPlaces {
  /** The part of the model that has the keys. */
  part: string;
  fields: KeyField[];
}

// The grid of blender/hq/machines/nokia9300_layout.py, moved 12 mm to the right as
// the phone stands: a first column of 9.6 mm, then columns of 9.1 mm.
const column = (i: number) => (i ? -34.4 + 9.1 * (i - 1) : -44);
const row = (keys: [key: string, columns?: number, high?: number][], z: number, deep: number): KeyPlace[] => {
  let at = 0;
  return keys.map(([key, columns = 1, high = 1]) => {
    const from = at;
    at += columns;
    return { key, x: [column(from), column(at)], z: [z, z + deep * high] };
  });
};
const singles = (keys: string) => keys.split(' ').map((key): [string] => [key]);

const APPS = ['app.desk', 'app.tel', 'app.msg', 'app.web', 'app.contacts', 'app.docs', 'app.cal', 'app.own'];
const APP = (column(12) - column(0)) / APPS.length;

const NOKIA_9300: KeyPlaces = {
  part: 'phone',
  fields: [
    {
      up: [0, 0.9996, 0.027],
      y: [10.5, 14],
      travel: 0.7,
      places: [
        ...APPS.map((key, i): KeyPlace => ({ key, x: [column(0) + APP * i, column(0) + APP * (i + 1)], z: [3.7, 9.4] })),
        ...row(singles('esc k1 k2 k3 k4 k5 k6 k7 k8 k9 k0 eq bksp'), 9.4, 6.6),
        ...row([...singles('tab q w e r t y u i o p hash'), ['enter', 1, 2]], 16, 7),
        ...row(singles('caps a s d f g h j k l semi quote'), 23, 7),
        ...row(singles('shift.l z x c v b n m up slash shift.r'), 30, 7.1),
        ...row([['ctrl'], ['chr'], ['comma'], ['period'], ['space', 3], ['left'], ['down'], ['right'], ['menu']], 37.1, 7.4),
        { key: { up: 'joy.u', down: 'joy.d', left: 'joy.l', right: 'joy.r', press: 'joy.c' }, x: [61.8, 69.8], z: [32.8, 40.8] },
      ],
    },
    {
      // Beside the screen, in the lid that leans back.
      up: [0, 0.897, 0.442],
      y: [15, 33],
      travel: 0.6,
      places: [[-39.3, -32], [-32, -24.8], [-24.8, -17.5], [-17.5, -10.6]].map(([far, near], i) => (
        { key: `cba${i + 1}`, x: [67.7, 75.5], z: [far, near] })),
    },
  ],
};

export const KEY_PLACES: Readonly<Record<string, KeyPlaces | undefined>> = { nokia9300: NOKIA_9300 };
