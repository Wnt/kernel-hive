// The keyboards of the workstations (blender/hq: hp_art.py, sgi_art.py, sun.py, ultra20/desk.py;
// blender/hq/machines: o2/keys.py, fuel/keys_art.py, next/kbd.py, nws3260/art.py) and of the FM TOWNS (fmtowns/input.py).
import type { Board, BoardLook } from './boardTypes';
import { ARROWS, half, more, numbers, SIGN_ROW } from './fullPages';
import { homeBoard, typing } from './homeBoard';
import { figures, US, type KeyPrint } from './homeKeys';
import { block, F, grey, HELVETICA, NAV, PAD, pcBoard, SYSTEM } from './pcBoard';
import { DIGITS, LETTER_ROWS, PAD_FIGURES, type Row } from './pcKeys';

const [Q, A, Z] = LETTER_ROWS;
const none = (ids: string[]) => Object.fromEntries(ids.map((id) => [id, []]));

/** The enhanced layout of 1986 with Ctrl and Alt apart, as HP and Silicon Graphics had it. */
const enhanced = (
  look: BoardLook, figuresAt: number, tone: (id: string) => string, f1 = 2, codes = {},
  /** Between Ctrl and Alt, between the fours of function keys, and where the blocks on the right begin. */
  { apart = 1, fours = 0.45, nav = 15.25, pad = 18.5, bottom = [['ControlLeft', 1.5], apart, ['AltLeft', 1.5], ['Space', 9 - 2 * apart], ['AltRight', 1.5], apart, ['ControlRight', 1.5]] as Row } = {},
): Board => pcBoard({
  look, print: { letter: 17, pair: 13, word: 10 }, tone, figures: figuresAt, codes,
  blocks: [
    { at: [0, 0], rows: [['Escape', f1 - 1, ...F(1, 4), fours, ...F(5, 8), fours, ...F(9, 12)]] }, { at: [nav, 0], rows: SYSTEM },
    { at: [0, figuresAt], rows: block(bottom) },
    { at: [nav, figuresAt], rows: NAV }, { at: [pad, figuresAt], rows: PAD },
  ],
  tall: [{ id: 'NumpadAdd', at: [pad + 3, figuresAt + 1] }, { id: 'NumpadEnter', at: [pad + 3, figuresAt + 3] }],
});
export const HP_ENHANCED = enhanced({
  shell: '#cac7bf', well: '#4b4841', tones: { light: '#cbc2ae' }, ink: '#4a4846', font: HELVETICA, weight: 400, slope: { side: 4, back: 2, front: 8 }, round: 5,
}, 1.55, () => 'light');
const SGI: BoardLook = {
  shell: '#b3b6b3', well: '#3d4040', tones: { light: '#d6d2c5', dark: '#9b9f9e' }, ink: '#2f3134', font: HELVETICA, weight: 400, slope: { side: 4, back: 2, front: 8 }, round: 5,
};
export const SGI_AT101 = enhanced(SGI, 2, grey, 1.95);
/** The same on the Indy, whose emulator has no key for three of them. */
export const SGI_INDY = enhanced(SGI, 2, grey, 1.95, none(['CapsLock', 'PrintScreen', 'Pause']));

/** The granite one of the Octane and the O2. */
export const SGI_GRANITE = enhanced({ ...SGI, shell: '#b9bbb2', well: '#4a4d4c', tones: { light: '#e1e1da', dark: '#a0a6a9' }, ink: '#282a30' }, 2, grey, 1.95);
/** The slate one of the Fuel. */
const SLATE: BoardLook = {
  ...SGI, shell: '#45474b', well: '#17181b', tones: { slate: '#2f3139' }, ink: '#e0e6ec', font: `"Helvetica Neue", ${HELVETICA}`, weight: 500, slope: { side: 4, back: 2, front: 7 },
};
export const SGI_SLATE = enhanced(SLATE, 1.5, () => 'slate', 1.93, {}, { apart: 1.25, fours: 0.54, nav: 15.6, pad: 19.14 });
/** That of the 540, which ran Windows. */
export const SGI_540 = enhanced({ ...SLATE, tones: { slate: '#52555d' }, ink: '#e2e5e9' }, 1.64, () => 'slate', 1.95, {}, {
  bottom: [['ControlLeft', 1.25], ['MetaLeft', 1.25], ['AltLeft', 1.25], ['Space', 6.25], ['AltRight', 1.25], ['MetaRight', 1.25], ['ContextMenu', 1.25], ['ControlRight', 1.25]],
});

/** The keys on the left of a Sun, and those for the sound: nothing that the hall's line carries. */
const SUN_LEFT = ['Stop', 'Again', 'Props', 'Undo', 'Front', 'Copy', 'Open', 'Paste', 'Find', 'Cut'];
const SOUND = ['sound.1', 'sound.2', 'sound.3', 'sound.4'];
const X = 2.42;
interface Sun { look: BoardLook; figures: number; bottom: Row; words: Record<string, KeyPrint> }
const SUN_PRINT = { one: 15.5, pair: 12.5, word: 9.5, corner: true };
const SUN_KEYS: Record<string, KeyPrint> = {
  ...US, ...ARROWS, Minus: '—|-', ...Object.fromEntries(SUN_LEFT.map((id) => [id, id])), Help: 'Help', blank: { print: '', name: 'Blank' }, Escape: 'Esc', Tab: 'Tab', Backspace: 'Back\nSpace', ControlLeft: 'Control',
  Enter: 'Return', ShiftLeft: 'Shift', ShiftRight: 'Shift', CapsLock: 'Caps\nLock', AltLeft: 'Alt', AltRight: 'Alt\nGraph', ContextMenu: 'Com\npose', MetaLeft: { print: '◆', name: 'Meta' }, MetaRight: { print: '◆', name: 'Meta' },
  Space: '', PrintScreen: 'Print\nScreen', ScrollLock: 'Scroll\nLock', Pause: 'Pause', Insert: 'Insert', Home: 'Home', PageUp: 'Page\nUp', Delete: 'Del', End: 'End', PageDown: 'Page\nDown',
  'sound.1': { print: '◁', name: 'Quieter' }, 'sound.2': { print: '◁)', name: 'Louder' }, 'sound.3': { print: '◁×', name: 'Mute' }, 'sound.4': { print: '☾', name: 'Power' },
  NumLock: 'Num\nLock', NumpadDivide: '/', NumpadMultiply: '*', NumpadSubtract: '-', NumpadAdd: '+', NumpadEnter: 'Enter', Numpad7: '7|Home', Numpad8: '8|^up', Numpad9: '9|Pg Up', Numpad4: '4|^left', Numpad6: '6|^right', Numpad5: '5',
  Numpad1: '1|End', Numpad2: '2|^down', Numpad3: '3|Pg Dn', Numpad0: '0|Ins', NumpadDecimal: '.|Del',
};
const SUN_LATCHES = /^(Shift|Control|Alt|Meta)(Left|Right)$/;
const sun = ({ look, figures: at, bottom, words }: Sun): Board => homeBoard({
  look, type: SUN_PRINT, keys: { ...SUN_KEYS, ...words },
  tone: (id) => (/^(Key|Digit|F\d|Numpad[\dD](?!iv)|Space|Backq|Backsl|Bracket|Minus|Equal|Semi|Quote|Comma|Period|Slash)/.test(id) ? 'light' : 'dark'),
  latches: SUN_LATCHES, codes: { ...PAD_FIGURES, ...none([...SUN_LEFT, ...SOUND, 'Help', 'blank']) },
  blocks: [
    { at: [0, 0], rows: [[['Help', 2], 0.42, 'blank', 1.16, ...F(1, 4), 0.42, ...F(5, 8), 0.42, ...F(9, 12)]] },
    { at: [X + 15.42, 0], rows: [['PrintScreen', 'ScrollLock', 'Pause']] }, { at: [X + 18.84, 0], rows: [SOUND] },
    { at: [0, at], rows: [0, 2, 4, 6, 8].map((i) => SUN_LEFT.slice(i, i + 2)) },
    { at: [X, at], rows: [
      ['Escape', ...DIGITS, 'Minus', 'Equal', 'Backslash', 'Backquote'], [['Tab', 1.5], ...Q, 'BracketLeft', 'BracketRight', ['Backspace', 1.5]], [['ControlLeft', 1.75], ...A, 'Semicolon', 'Quote', ['Enter', 2.25]],
      [['ShiftLeft', 2.25], ...Z, 'Comma', 'Period', 'Slash', ['ShiftRight', 2.75]], bottom,
    ] },
    { at: [X + 15.42, at], rows: NAV }, { at: [X + 18.84, at], rows: PAD },
  ],
  loose: [{ id: 'NumpadAdd', x: X + 21.84, y: at + 1, w: 1, h: 2 }, { id: 'NumpadEnter', x: X + 21.84, y: at + 3, w: 1, h: 2 }],
  main: typing('ShiftLeft', 'Backspace', [['ControlLeft', 1.25], ['MetaLeft', 1.25], ['Space', 3.5], 'Comma', 'Period', ['Enter', 2.5]]),
  more: more('AltLeft'),
  pad: numbers(['NumLock', 'NumpadDivide', 'NumpadMultiply', 'NumpadSubtract'], ['NumpadAdd', ''], [
    'PrintScreen', 'ScrollLock', 'Pause', 'CapsLock', 'ContextMenu', 'AltRight', 'ShiftLeft', 'ControlLeft', 'AltLeft', 'MetaLeft',
  ]),
  middle: [X, X + 15, at],
});
const SUN_TYPE = { ink: '#22242a', font: 'Lato, "Helvetica Neue", Helvetica, Arial, sans-serif', weight: 700, slope: { side: 4, back: 2, front: 7 }, round: 5 };
/** Type 5 of 1992. */
export const SUN_TYPE_5 = sun({
  look: { shell: '#bdb7a9', well: '#47443d', tones: { light: '#cfcbc0', dark: '#b0ab9f' }, ...SUN_TYPE }, figures: 1.9, words: {},
  bottom: [['CapsLock', 1.75], 'AltLeft', 'MetaLeft', ['Space', 8.25], 'MetaRight', 'ContextMenu', 'AltRight'],
});
/** Type 7 of 2006. */
export const SUN_TYPE_7 = sun({
  look: { shell: '#b7bcb9', well: '#414443', tones: { light: '#cbcbc2', dark: '#a7aaa5' }, ...SUN_TYPE }, figures: 1.25, words: { PrintScreen: 'PrtSc\nSysRq', Pause: 'Pause\nBreak' },
  bottom: [['CapsLock', 1.75], 'AltLeft', ['MetaLeft', 1.5], ['Space', 7.25], ['MetaRight', 1.5], 'ContextMenu', 'AltRight'],
});

/** The Compact 1 of the SPARCstation Voyager (blender/hq/machines/voyager/layout.py): the figures of the number pad are on the fronts of the letters. */
const SIDE = 0.833;
const narrowKeys = (ids: string[]): Row => ids.map((id) => [id, SIDE]);
const PAD_FRONTS: [ids: string[], fronts: string][] = [
  [['Digit7', 'Digit8', 'Digit9', 'Digit0'], '789*'], [['KeyU', 'KeyI', 'KeyO', 'KeyP'], '456-'], [['KeyJ', 'KeyK', 'KeyL', 'Semicolon'], '123+'], [['KeyM', 'Comma', 'Period', 'Slash'], '0,./'],
];
const fronted = Object.fromEntries(PAD_FRONTS.flatMap(([ids, fronts]) => ids.map((id, i): [string, KeyPrint] => [id, { print: US[id] ?? id.slice(-1), front: fronts[i] }])));
export const SUN_COMPACT_1 = homeBoard({
  look: { shell: '#bdb7a9', well: '#47443d', tones: { light: '#cfcbc0', dark: '#b0ab9f' }, ...SUN_TYPE }, type: SUN_PRINT,
  keys: { ...SUN_KEYS, ...fronted, PrintScreen: { print: 'Print\nScreen', front: 'SysRq' }, Pause: { print: 'Pause', front: 'Break' } },
  tone: (id) => (/^(Key|Digit|Space|Backq|Backsl|Bracket|Minus|Equal|Semi|Quote|Comma|Period|Slash|sound\.4)/.test(id) ? 'light' : 'dark'),
  latches: SUN_LATCHES, codes: none([...SUN_LEFT, ...SOUND, 'Help', 'blank']),
  blocks: [
    { at: [0, 0], rows: [[['Help', 2 * SIDE]]] }, { at: [1.92, 0], rows: [[['blank', SIDE]]] },
    { at: [2.96, 0], rows: [narrowKeys(F(1, 4))] }, { at: [6.51, 0], rows: [narrowKeys(F(5, 8))] }, { at: [10.03, 0], rows: [narrowKeys(F(9, 12))] }, { at: [13.57, 0], rows: [narrowKeys(SOUND)] },
    { at: [17.11, 0], rows: [narrowKeys(['PrintScreen', 'ScrollLock', 'Pause'])] },
    { at: [0, 1.21], rows: [0, 2, 4, 6, 8].map((i) => narrowKeys(SUN_LEFT.slice(i, i + 2))) },
    { at: [1.92, 1.21], rows: [
      ['Escape', ...DIGITS, 'Minus', 'Equal', 'Backslash', 'Backquote'], [['Tab', 1.5], ...Q, 'BracketLeft', 'BracketRight', ['Backspace', 1.5]], [['ControlLeft', 1.75], ...A, 'Semicolon', 'Quote', ['Enter', 2.25]],
      [['ShiftLeft', 2.25], ...Z, 'Comma', 'Period', 'Slash', ['ShiftRight', 1.75], 'AltRight'], [['CapsLock', 1.75], 'AltLeft', ['MetaLeft', 1.5], ['Space', 7.25], ['MetaRight', 1.5], 'ContextMenu', 'NumLock'],
    ] },
    { at: [17.11, 1.5], rows: [narrowKeys(['Insert', 'Home', 'PageUp']), narrowKeys(['Delete', 'End', 'PageDown'])] },
    { at: [17.11 + SIDE, 4.21], rows: [narrowKeys(['ArrowUp'])] }, { at: [17.11, 5.21], rows: [narrowKeys(['ArrowLeft', 'ArrowDown', 'ArrowRight'])] },
  ],
  main: typing('ShiftLeft', 'Backspace', [['ControlLeft', 1.25], ['MetaLeft', 1.25], ['Space', 3.5], 'Comma', 'Period', ['Enter', 2.5]]),
  more: [...more('AltLeft'), ['PrintScreen', 'ScrollLock', 'Pause', 'CapsLock', 'NumLock', 'ContextMenu', 'AltRight']],
  middle: [1.92, 16.92, 1.21],
});

const GREEN = '#46a07a';
/** The NeXTstation's: Command where a PC has its Windows key, green, and no Caps Lock at all. */
export const NEXT = homeBoard({
  look: {
    shell: '#25262a', well: '#0f1012', tones: { key: '#2d2e30' }, ink: '#cecdc0', font: HELVETICA, weight: 400, slope: { side: 4, back: 2, front: 7 }, round: 4,
  },
  type: { one: 14.5, pair: 12, word: 9.5, corner: true },
  keys: {
    ...US, ...ARROWS, Minus: '—|-', Escape: 'Esc', Backspace: '^backspace', Tab: '^tab', ControlLeft: 'Control', Enter: '^enter', ShiftLeft: '^shift', ShiftRight: '^shift', AltLeft: 'Alternate', AltRight: 'Alternate',
    MetaLeft: { print: 'Command', ink: GREEN }, MetaRight: { print: 'Command', ink: GREEN }, Space: '', 'vol.up': { print: '◁)', name: 'Louder' }, 'vol.down': { print: '◁', name: 'Quieter' }, power: 'Power',
    'sun.up': { print: '☼', name: 'Brighter' }, 'sun.down': { print: '☼', name: 'Darker' }, NumpadDivide: '\\|/', NumpadMultiply: '*', NumpadSubtract: '-', NumpadAdd: '+', NumpadDecimal: '.', NumpadEnter: 'Enter',
  },
  latches: /^(Shift|Control|Alt|Meta)(Left|Right)$/, codes: none(['vol.up', 'vol.down', 'power', 'sun.up', 'sun.down']),
  blocks: [
    { at: [0, 0], rows: [
      ['Escape', ...DIGITS, 'Minus', 'Equal', ['Backspace', 1.5]], [['Tab', 1.5], ...Q, 'BracketLeft', 'BracketRight'], [['ControlLeft', 1.75], ...A, 'Semicolon', 'Quote'],
      [['ShiftLeft', 2.25], ...Z, 'Comma', 'Period', 'Slash', ['ShiftRight', 2.25]], [['AltLeft', 1.5], ['MetaLeft', 1.5], ['Space', 8.5], ['MetaRight', 1.5], ['AltRight', 1.5]],
    ] },
    { at: [14.92, 0], rows: [['vol.up', 'power', 'sun.up'], ['vol.down', 1, 'sun.down'], [], [1, 'ArrowUp'], ['ArrowLeft', 'ArrowDown', 'ArrowRight']] },
    { at: [18.3, 0], rows: [
      ['Backquote', 'Backslash', 'NumpadDivide', 'NumpadMultiply'], ['Numpad7', 'Numpad8', 'Numpad9', 'NumpadSubtract'], ['Numpad4', 'Numpad5', 'Numpad6', 'NumpadAdd'], ['Numpad1', 'Numpad2', 'Numpad3'],
      [['Numpad0', 2], 'NumpadDecimal'],
    ] },
  ],
  loose: [{ id: 'Enter', x: 12.75, y: 1, w: 1.75, h: 2, notch: { w: 0.75, h: 1 } }, { id: 'NumpadEnter', x: 21.3, y: 3, w: 1, h: 2 }],
  main: typing('ShiftLeft', 'Backspace', [['ControlLeft', 1.25], ['MetaLeft', 1.5], ['Space', 3.25], 'Comma', 'Period', ['Enter', 2.5]]),
  more: [SIGN_ROW, ['Escape', 'Tab', 2.25, 'ArrowUp', 1].map((one) => (typeof one === 'string' ? half(one) : one)), [half('ShiftLeft'), half('ControlLeft'), half('AltLeft'), 'ArrowLeft', 'ArrowDown', 'ArrowRight']],
  pad: [
    ['Numpad7', 'Numpad8', 'Numpad9', 'NumpadSubtract'], ['Numpad4', 'Numpad5', 'Numpad6', 'NumpadAdd'], ['Numpad1', 'Numpad2', 'Numpad3', 'NumpadMultiply'], ['Numpad0', 'NumpadDecimal', 'NumpadDivide', 'NumpadEnter'],
  ],
  middle: [0, 14.5],
});

const NEWS_DEAF = ['kana', 'nonconvert', 'convert', 'under', 'do'];
/** Sony's NWS-3260, a workstation to fold up; the kana on its keys are left out, for the machine writes none. */
export const NEWS = homeBoard({
  look: {
    shell: '#626467', well: '#232427', tones: { light: '#d9d8d1', dark: '#929290' }, ink: '#343332', font: HELVETICA, weight: 400, slope: { side: 3, back: 2, front: 5 }, round: 4,
  },
  type: { one: 14.5, pair: 12, word: 9.5, corner: true },
  keys: {
    ...US, ...ARROWS, Minus: '—|-', Escape: 'Esc', Backspace: 'Bs', Tab: '^tab', ControlLeft: 'Ctrl', Enter: '^enter', ShiftLeft: '^shift', ShiftRight: '^shift', AltLeft: 'Alt', CapsLock: 'Caps', Delete: 'Del', Space: '',
    kana: { print: 'かな\n英数', name: 'Kana' }, nonconvert: { print: '無変換', name: 'Not converted' }, convert: { print: '変換', name: 'Convert' }, under: { print: '_', name: 'Underline' }, do: { print: '実行', name: 'Execute' },
  },
  tone: (id) => (/^(F\d|Esc|Backspace|Tab|Control|Enter|Shift|Alt|Caps|Delete|Arrow|kana|do)/.test(id) ? 'dark' : undefined),
  codes: none(NEWS_DEAF),
  blocks: [
    { at: [1.94, 0], rows: [F(1, 5).map((id) => [id, 1.25])] }, { at: [8.7, 0], rows: [F(6, 10).map((id) => [id, 1.25])] },
    { at: [0, 1.42], rows: [
      ['Escape', ...DIGITS, 'Minus', 'Equal', 'Backslash', ['Backspace', 1.5]], [['Tab', 1.5], ...Q, 'BracketLeft', 'BracketRight', 'Delete'], [['ControlLeft', 1.75], ...A, 'Semicolon', 'Quote', 'Backquote'],
      [['ShiftLeft', 2.25], ...Z, 'Comma', 'Period', 'Slash', 'under', ['ShiftRight', 2.25]],
      [['AltLeft', 1.25], 'kana', 'CapsLock', ['nonconvert', 1.25], ['Space', 4.5], ['convert', 1.25], 'ArrowLeft', 'ArrowDown', 'ArrowUp', 'ArrowRight', ['do', 1.25]],
    ] },
  ],
  loose: [{ id: 'Enter', x: 13.75, y: 2.42, w: 1.75, h: 2, notch: { w: 0.75, h: 1 } }],
  main: typing('ShiftLeft', 'Backspace', [['ControlLeft', 1.25], ['AltLeft', 1.25], ['Space', 3.5], 'Comma', 'Period', ['Enter', 2.5]]),
  more: [
    F(1, 5), F(6, 10), [...SIGN_ROW, 'Delete'], [half('Escape'), half('Tab'), half('CapsLock'), 3, 'ArrowUp', 1.5], [half('ShiftLeft'), half('ControlLeft'), half('AltLeft'), half('ArrowLeft'), half('ArrowDown'), half('ArrowRight')],
  ],
  middle: [0, 15.5, 1.42],
});

const PF = Object.fromEntries(Array.from({ length: 20 }, (_, i): [string, string] => [i < 12 ? `F${i + 1}` : `pf.${i + 1}`, `PF${i + 1}`]));
const SMALL = { 'pad.divide': '/', 'pad.plus': '+', 'pad.minus': '-', 'pad.equals': '=', 'pad.zeros': '000' };
const TOWNS_DEAF = [
  'Break', 'Copy', 'dictionary', 'word.erase', 'word.enter', 'line.before', 'line.next', 'width', 'katakana', 'cancel', 'nonconvert', 'convert', 'do', 'under', ...Object.keys(PF).filter((id) => id.startsWith('pf.')), ...Object.keys(SMALL),
];
const at = (id: string, u: number, v: number, w = 1, h = 1) => ({ id, x: u - w / 2, y: v + 1.54 - h / 2, w, h });
/** The FM TOWNS of 1989, a home computer with the keyboard of an office one. */
export const FM_TOWNS = homeBoard({
  look: {
    shell: '#77766f', well: '#1b1b1d', tones: { light: '#585856', dark: '#242527' }, ink: '#e8e8e2', font: HELVETICA, weight: 400, slope: { side: 3, back: 2, front: 6 }, round: 4,
  },
  type: { one: 14.5, pair: 12, word: 9.5, corner: true },
  keys: {
    ...PF, ...ARROWS, ...SMALL, ...figures(['!', '"', '#', '$', '%', '&', "'", '(', ')', '']), Break: 'BREAK', Copy: 'COPY', dictionary: { print: '漢字\n辞書', name: 'Kanji dictionary' },
    'word.erase': { print: '単語\n抹消', name: 'Erase word' }, 'word.enter': { print: '単語\n登録', name: 'Enter word' }, 'line.before': { print: '前行', name: 'Previous line' }, 'line.next': { print: '次行', name: 'Next line' }, Home: 'HOME',
    width: { print: '半角\n全角', name: 'Width' }, Delete: { print: '削除', name: 'Delete' }, Insert: { print: '挿入', name: 'Insert' }, Escape: 'ESC', Minus: '=|-', Equal: '‾|^', Backslash: '||¥', Backspace: '^backspace', Tab: 'TAB',
    BracketLeft: '`|@', BracketRight: '{|[', ControlLeft: 'CTRL', Semicolon: '+|;', Quote: '*|:', Backquote: '}|]', ShiftLeft: 'SHIFT', ShiftRight: 'SHIFT', Comma: '<|,', Period: '>|.', Slash: '?|/', under: { print: '_', name: 'Underline' },
    Enter: '^enter', ControlRight: { print: 'ひらがな', name: 'Hiragana' }, CapsLock: 'CAP', Space: '', AltRight: { print: 'かな\n漢字', name: 'Kana, kanji' }, katakana: { print: 'カタカナ', name: 'Katakana' }, cancel: { print: '取消', name: 'Cancel' },
    nonconvert: { print: '無変換', name: 'Not converted' }, convert: { print: '変換', name: 'Convert' }, do: { print: '実行', name: 'Execute' }, NumpadMultiply: '*', NumpadDecimal: '.', NumpadEnter: '^enter',
  },
  tone: (id) => (/^(Key|Digit|Minus|Equal|Back(slash|quote)|Bracket|Semi|Quote|Comma|Period|Slash|under|Numpad[\dMD]|pad)/.test(id) ? 'light' : 'dark'),
  latches: /^Shift(Left|Right)$|^ControlLeft$/,
  codes: { ...none(TOWNS_DEAF), NumpadEnter: ['Enter'], NumpadDecimal: ['Period'], ...Object.fromEntries([...'0123456789'].map((n) => [`Numpad${n}`, [`Digit${n}`]])) },
  blocks: [
    { at: [0, 0], rows: [['Break', 0.25, 'Copy', 0.25, ...F(1, 5), 0.2, ...F(6, 10), 0.3, 'F11', 'F12']] }, { at: [15.5, 0], rows: [['dictionary', 'word.erase', 'word.enter'], ['line.before', 'Home', 'line.next'], ['width', 'Delete', 'Insert']] },
    { at: [19, 0], rows: [['pf.13', 'pf.14', 'pf.15', 'pf.16'], ['pf.17', 'pf.18', 'pf.19', 'pf.20']] },
    { at: [0, 1.54], rows: [
      ['Escape', ...DIGITS, 'Minus', 'Equal', 'Backslash', 'Backspace'], [['Tab', 1.5], ...Q, 'BracketLeft', 'BracketRight'], [['ControlLeft', 1.75], ...A, 'Semicolon', 'Quote', 'Backquote'],
      [['ShiftLeft', 2.25], ...Z, 'Comma', 'Period', 'Slash', 'under', ['ShiftRight', 1.75]],
    ] },
    { at: [18.95, 2.54], rows: [['NumpadMultiply', 'pad.divide', 'pad.plus', 'pad.minus'], ['Numpad7', 'Numpad8', 'Numpad9', 'pad.equals'], ['Numpad4', 'Numpad5', 'Numpad6', 'NumpadDecimal'], ['Numpad1', 'Numpad2', 'Numpad3']] },
  ],
  loose: [
    { id: 'Enter', x: 13.5, y: 2.54, w: 1.5, h: 2, notch: { w: 0.25, h: 1 } }, at('ControlRight', 1.125, 4.5, 2.25), at('CapsLock', 3.4, 4.5, 2.2), at('Space', 7.075, 4.5, 4.95), at('AltRight', 10.425, 4.5, 1.75), at('katakana', 12.35, 4.5, 2.1),
    at('cancel', 14.2, 4.5, 1.6), at('nonconvert', 6.15, 5.5, 1.3), at('convert', 7.5, 5.5, 1.3), at('do', 16.9, 5.5, 3), at('ArrowUp', 16.95, 2.5), at('ArrowLeft', 15.95, 3), at('ArrowRight', 17.95, 3), at('ArrowDown', 16.95, 3.5),
    at('NumpadEnter', 22.45, 5, 1, 2), at('Numpad0', 19.95, 5.5, 2), at('pad.zeros', 21.45, 5.5),
  ],
  main: typing('ShiftLeft', 'Backspace', [['ControlLeft', 1.25], ['Escape', 1.25], ['Space', 3.5], 'Comma', 'Period', ['Enter', 2.5]]),
  more: [
    F(1, 6).map(half), F(7, 12).map(half), ['Minus', 'Equal', 'Backslash', 'BracketLeft', 'BracketRight', 'Semicolon', 'Quote', 'Backquote', 'Slash'],
    [half('Escape'), half('Tab'), half('Home'), half('Insert'), 'ArrowUp', 1, half('Delete')], [half('ShiftLeft'), half('ControlLeft'), half('CapsLock'), 'ArrowLeft', 'ArrowDown', 'ArrowRight', half('AltRight')],
  ],
  pad: [['Numpad7', 'Numpad8', 'Numpad9', 'NumpadMultiply'], ['Numpad4', 'Numpad5', 'Numpad6', 'NumpadDecimal'], ['Numpad1', 'Numpad2', 'Numpad3', 'ControlRight'], [['Numpad0', 3], 'NumpadEnter']],
  middle: [0, 15.2, 1.54],
});
