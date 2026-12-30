// The keyboards of the terminals (blender/hq/machines: vt100/art.py, vt52/art.py, vip7801/art.py, ibm3033/art.py).
// The hall's VT100 is an xterm; the others send the characters on their keys, for theirs stand where no PC has them.
import type { Board } from './boardTypes';
import { ARROWS, half, SIGN_ROW } from './fullPages';
import { homeBoard, typing } from './homeBoard';
import { char, chord, held, named, US, type HomeKey, type KeyPrint } from './homeKeys';
import { HELVETICA } from './pcBoard';
import { DIGITS, LETTER_ROWS } from './pcKeys';

const [Q, A, Z] = LETTER_ROWS;
/** The letters DEC cut into its keys: thin and even. */
const STROKES = '"DIN 1451", "Barlow", "Roboto Condensed", Helvetica, Arial, sans-serif';
const CTRL = 0xffe3;
const ALT = 0xffe9;
const [BACKSPACE, TAB, RETURN, ESCAPE, HOME, END, INSERT, DELETE] = [0xff08, 0xff09, 0xff0d, 0xff1b, 0xff50, 0xff57, 0xff63, 0xffff];
const [UP, DOWN, LEFT, RIGHT] = [0xff52, 0xff54, 0xff51, 0xff53];
const letter = (c: string) => c.charCodeAt(0);

/** The VT100 of 1978. Its pad sends figures as the row above the letters does. */
const vt100 = {
  look: {
    shell: '#d8d0ba', well: '#1c1c1d', tones: { key: '#2b2b2d' }, ink: '#e4e0ce', font: STROKES, weight: 400, slope: { side: 5, back: 3, front: 8 }, round: 5,
  },
  type: { one: 16.5, pair: 13, word: 9 },
  keys: {
    ...US, ...ARROWS, setup: 'SET-UP', F1: 'PF1', F2: 'PF2', F3: 'PF3', F4: 'PF4', Escape: 'ESC', back: 'BACK\nSPACE', Break: 'BREAK', Tab: 'TAB', Backspace: 'DELETE', ControlLeft: 'CTRL', CapsLock: 'CAPS\nLOCK', KeyG: 'BELL\nG', Enter: 'RETURN',
    scroll: 'NO\nSCROLL', ShiftLeft: 'SHIFT', ShiftRight: 'SHIFT', feed: 'LINE\nFEED', Space: '', NumpadSubtract: '-', 'pad.comma': ',', NumpadDecimal: '.', NumpadEnter: 'ENTER',
  },
  codes: {
    setup: [], Break: [], scroll: [], back: ['ControlLeft', 'KeyH'], feed: ['ControlLeft', 'KeyJ'], NumpadSubtract: ['Minus'], 'pad.comma': ['Comma'], NumpadDecimal: ['Period'],
    ...Object.fromEntries([...'0123456789'].map((n) => [`Numpad${n}`, [`Digit${n}`]])),
  },
  blocks: [
    { at: [0.75, 0], rows: [[['setup', 1.5], 9.5, 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight']] }, { at: [17.75, 0], rows: [['F1', 'F2', 'F3', 'F4']] },
    { at: [0.75, 1], rows: [['Escape', ...DIGITS, 'Minus', 'Equal', 'Backquote', 'back', 'Break'], [['Tab', 1.5], ...Q, 'BracketLeft', 'BracketRight', 1, 'Backspace']] },
    { at: [0, 3], rows: [
      ['ControlLeft', ['CapsLock', 1.5], ...A, 'Semicolon', 'Quote', 1.75, 'Backslash'], ['scroll', ['ShiftLeft', 2], ...Z, 'Comma', 'Period', 'Slash', ['ShiftRight', 2], 'feed'], [3.55, ['Space', 8.75]],
    ] },
    { at: [17.75, 1], rows: [['Numpad7', 'Numpad8', 'Numpad9', 'NumpadSubtract'], ['Numpad4', 'Numpad5', 'Numpad6', 'pad.comma'], ['Numpad1', 'Numpad2', 'Numpad3'], [['Numpad0', 2], 'NumpadDecimal']] },
  ],
  loose: [{ id: 'Enter', x: 13.5, y: 2, w: 1.75, h: 2, notch: { w: 0.75, h: 1 } }, { id: 'NumpadEnter', x: 20.75, y: 3, w: 1, h: 2 }],
  main: typing('ShiftLeft', 'Backspace', [['ControlLeft', 1.25], ['Escape', 1.25], ['Space', 3.25], 'Comma', 'Period', ['Enter', 2.75]]),
  more: [
    ['Escape', 'F1', 'F2', 'F3', 'F4', 'back', 'feed'].map(half), ['Tab', 'CapsLock'].map(half).concat([['ArrowUp', 1.875], ['ArrowDown', 1.875], ['ArrowLeft', 1.875], ['ArrowRight', 1.875]]),
    SIGN_ROW, [half('ShiftLeft'), half('ControlLeft'), ['Backspace', 2], ['Enter', 2.5]],
  ],
  pad: [
    ['Numpad7', 'Numpad8', 'Numpad9', 'NumpadSubtract'], ['Numpad4', 'Numpad5', 'Numpad6', 'pad.comma'], ['Numpad1', 'Numpad2', 'Numpad3', 'NumpadDecimal'], [['Numpad0', 2], ['NumpadEnter', 2]],
  ],
  middle: [0, 17],
} satisfies Parameters<typeof homeBoard>[0];
export const VT100 = homeBoard(vt100);
/** The same beside the PDP-11 with three disk packs: a phone, which has no F5, F6 and F7, changes them here. */
export const VT100_PACKS = homeBoard({
  ...vt100, beyond: true, keys: { ...vt100.keys, F5: 'RT-11', F6: 'RSX-11M', F7: 'RSTS/E' }, more: [[['F5', 3.5], ['F6', 3.5], ['F7', 3.5]], ...vt100.more],
});

/** The characters of a US keyboard, sent as such. */
const CHARS = Object.fromEntries(Object.entries(US).map(([id, print]): [string, HomeKey] => [id, { print, sent: char(print.slice(-1), print[0]) }]));
const pad = (ink?: string) => Object.fromEntries([...'0123456789'].map((n): [string, HomeKey] => [`Numpad${n}`, { print: n, name: `${n} on the number pad`, ink, sent: char(n) }]));
const HELD = {
  ShiftLeft: { print: 'SHIFT', sent: held(0xffe1) }, ShiftRight: { print: 'SHIFT', sent: held(0xffe2) }, Space: { print: '', sent: named(0x20) }, Tab: { print: 'TAB', sent: named(TAB) }, Enter: { print: 'RETURN', sent: named(RETURN) },
};
const WAYS: Record<string, KeyPrint> = {
  ArrowUp: { print: '^up', sent: named(UP) }, ArrowDown: { print: '^down', sent: named(DOWN) }, ArrowLeft: { print: '^left', sent: named(LEFT) }, ArrowRight: { print: '^right', sent: named(RIGHT) },
};
const MODS = { ShiftLeft: 'shift', ShiftRight: 'shift', ControlLeft: 'ctrl' } as const;
/** A key that the machine behind the line knows nothing of. */
const nothing = (print: string, name?: string): HomeKey => ({ print, name, sent: chord() });

/** The VT52 of 1975, on the PDP-10 with ITS. */
export const VT52 = homeBoard({
  look: {
    shell: '#d9d1bd', well: '#1b1b1d', tones: { black: '#232429', blue: '#18528e', red: '#cb3536' }, ink: '#e8e7e2', font: STROKES, weight: 400, slope: { side: 5, back: 3, front: 8 }, round: 5,
  },
  type: { one: 16.5, pair: 13, word: 9 }, mods: MODS,
  tone: (id) => (/^(Escape|Break|ControlLeft|scroll|copy|blank\.2)$/.test(id) ? 'red' : /^(back|Tab|feed|Backspace|CapsLock|Enter|Shift\w+|repeat|Space|blank\.1)$/.test(id) ? 'blue' : undefined),
  keys: {
    ...CHARS, ...HELD, ...WAYS, ...pad(), Escape: { print: 'ESC\n(SEL)', name: 'Escape', sent: named(ESCAPE) }, back: { print: 'BACK\nSPACE', sent: chord(CTRL, letter('h')) }, Break: nothing('BREAK'), BracketLeft: { print: ']|[', sent: char('[', ']') },
    Backslash: { print: '¦|\\', sent: char('\\', '|') }, feed: { print: 'LINE\nFEED', sent: chord(CTRL, letter('j')) }, Backspace: { print: 'DELETE', sent: named(BACKSPACE) }, ControlLeft: { print: 'CTRL', sent: held(CTRL) },
    CapsLock: { print: 'CAPS\nLOCK', sent: named(0xffe5) }, KeyG: { print: 'BELL\nG', name: 'G', sent: char('g', 'G') }, brace: { print: '}|{', sent: char('{', '}') }, scroll: nothing('SCROLL'), repeat: nothing('REPEAT'), copy: nothing('COPY'),
    'blank.1': nothing('', 'Blue blank key'), 'blank.2': nothing('', 'Red blank key'), 'blank.3': nothing('', 'Blank key'), 'pad.point': { print: '.', sent: char('.') }, 'pad.enter': { print: 'ENTER', sent: named(RETURN) },
  },
  blocks: [
    { at: [0.25, 0], rows: [['Escape', ...DIGITS, 'Minus', 'Equal', 'Backquote', 'back', 'Break'], [['Tab', 1.5], ...Q, 'BracketLeft', 'Backslash', 'feed', 'Backspace']] },
    { at: [0, 2], rows: [
      ['ControlLeft', 'CapsLock', ...A, 'Semicolon', 'Quote', 'brace', ['Enter', 2]], ['scroll', ['ShiftLeft', 1.5], ...Z, 'Comma', 'Period', 'Slash', ['ShiftRight', 1.5], 'repeat', 'copy'], [2.78, ['Space', 9]],
    ] },
    { at: [16.9, 0], rows: [
      ['blank.1', 'blank.2', 'blank.3', 'ArrowUp'], ['Numpad7', 'Numpad8', 'Numpad9', 'ArrowDown'], ['Numpad4', 'Numpad5', 'Numpad6', 'ArrowRight'], ['Numpad1', 'Numpad2', 'Numpad3', 'ArrowLeft'], [['Numpad0', 2], 'pad.point', 'pad.enter'],
    ] },
  ],
  main: typing('ShiftLeft', 'Backspace', [['ControlLeft', 1.25], ['Escape', 1.25], ['Space', 3.25], 'Comma', 'Period', ['Enter', 2.75]]),
  more: [
    ['Escape', 'Tab', 'CapsLock', 'back', 'feed', 'Backspace'], ['Backquote', 'Minus', 'Equal', 'BracketLeft', 'brace', 'Backslash', 'Semicolon', 'Quote', 'Slash'], ['ShiftLeft', 'ControlLeft', 'ArrowLeft', 'ArrowDown', 'ArrowUp', 'ArrowRight'],
  ],
  pad: [
    ['Numpad7', 'Numpad8', 'Numpad9'], ['Numpad4', 'Numpad5', 'Numpad6'], ['Numpad1', 'Numpad2', 'Numpad3'], ['Numpad0', 'pad.point', 'pad.enter'],
  ],
  middle: [0, 16.25],
});

const DEAD_ROW: Record<string, string> = {
  clear: 'CLEAR\nRESET', transmit: 'TRANS-\nMIT', print: 'PRINT', 'auto.lf': 'AUTO\nLF', local: 'LOCAL', 'erase.page': 'ERASE\nEOF', 'tab.set': 'TAB\nSET', 'char.edit': 'CHAR\nINS', 'line.edit': 'LINE\nINS', 'seg.down': 'SEG↓\nSCROL',
  'seg.up': 'SEG↑\nSCROL', text: 'TEXT\nFORM', attribute: 'ATTRB',
};
const BLANKS = ['blank.1', 'blank.2', 'blank.3', 'blank.4', 'blank.5', 'blank.6'];
const LIGHT = '#e8e6de';
/** Honeywell's VIP7801 of 1980, on Multics, which takes back a character with # and a line with @. */
export const VIP7801: Board = homeBoard({
  look: {
    shell: '#ddd8ca', well: '#2c2c2d', tones: { light: '#dedace', grey: '#44474c', black: '#22242a', red: '#961a2a' }, ink: '#222226', font: HELVETICA, weight: 500, slope: { side: 4, back: 2, front: 8 }, round: 4,
  },
  type: { one: 16, pair: 13, word: 9 }, mods: MODS,
  tone: (id) => (/^(clear|transmit|blank\.5)$/.test(id) ? 'red' : /^(Numpad|pad)/.test(id) ? 'black' : /^(Key|Digit|Minus|Equal|Backsl|at$|Brack|under|Semi|Quote|Comma|Period|Slash|Space)/.test(id) ? undefined : 'grey'),
  keys: {
    ...CHARS, ...pad(LIGHT), ...Object.fromEntries(Object.entries(DEAD_ROW).map(([id, print]) => [id, { ...nothing(print), ink: LIGHT }])), ...Object.fromEntries(BLANKS.map((id) => [id, nothing('', 'Blank key')])),
    ...Object.fromEntries(Object.entries({ ...HELD, ...WAYS } as Record<string, HomeKey>).map(([id, key]) => [id, { ...key, ink: LIGHT }])),
    ...Object.fromEntries(Array.from({ length: 12 }, (_, i) => [`F${i + 1}`, { ...nothing(`F${i + 1}`), ink: LIGHT }])),
    ...Object.fromEntries([...'!"#$%&\'()'].map((sign, i) => [`Digit${i + 1}`, { print: `${sign}|${i + 1}`, sent: char(`${i + 1}`, sign) }])), Digit0: { print: '0', sent: char('0', '0') },
    Minus: { print: '=|-', sent: char('-', '=') }, Equal: { print: '~|^', sent: char('^', '~') }, Backslash: { print: '¦|\\', sent: char('\\', '|') }, back: { print: 'BACK\nSPACE', ink: LIGHT, sent: chord(CTRL, letter('h')) },
    at: { print: '`|@', sent: char('@', '`') }, BracketLeft: { print: '{|[', sent: char('[', '{') }, under: { print: '_', sent: char('_', '_') }, 'tab.right': { print: 'TAB', ink: LIGHT, sent: named(TAB) },
    CapsLock: { print: 'CAPS\nLOCK', ink: LIGHT, sent: named(0xffe5) }, Semicolon: { print: '+|;', sent: char(';', '+') }, Quote: { print: '*|:', sent: char(':', '*') }, BracketRight: { print: '}|]', sent: char(']', '}') },
    ControlLeft: { print: 'CTL', name: 'Control', ink: LIGHT, sent: held(CTRL) }, Escape: { print: 'ESC', ink: LIGHT, sent: named(ESCAPE) }, feed: { print: 'LF', name: 'Line feed', ink: LIGHT, sent: chord(CTRL, letter('j')) },
    'pad.minus': { print: '-', ink: LIGHT, sent: char('-') }, 'pad.plus': { print: '+', ink: LIGHT, sent: char('+') }, 'pad.point': { print: '.', ink: LIGHT, sent: char('.') }, Home: { print: 'HOME', ink: LIGHT, sent: named(HOME) },
    hash: { print: '#', name: 'Erase the last character', ink: LIGHT, sent: char('#') },
  },
  blocks: [
    { at: [0, 0], rows: [[['clear', 1.5], 'F1', 'F2', 'F3', 'F4', 'F5', 'F6', 0.5, 'F7', 'F8', 'F9', 'F10', 'F11', 'F12', ['transmit', 1.5]]] }, { at: [16, 0], rows: [['blank.1', 'blank.2', 'blank.3']] }, { at: [19.5, 0], rows: [['print', 'auto.lf', 'local']] },
    { at: [0, 2.07], rows: [
      ['blank.4', ...DIGITS, 'Minus', 'Equal', 'Backslash', ['back', 1.5]], [['Tab', 1.5], ...Q, 'at', 'BracketLeft', 'under', 'tab.right'], [['CapsLock', 1.75], ...A, 'Semicolon', 'Quote', 'BracketRight', ['Enter', 1.75]],
      ['ControlLeft', ['ShiftLeft', 1.25], ...Z, 'Comma', 'Period', 'Slash', ['ShiftRight', 1.25], 'Escape', 'feed'], [3.25, ['Space', 8]],
    ] },
    { at: [16, 2.07], rows: [[['pad.minus', 1.5], ['pad.plus', 1.5]], ['Numpad7', 'Numpad8', 'Numpad9'], ['Numpad4', 'Numpad5', 'Numpad6'], ['Numpad1', 'Numpad2', 'Numpad3'], [['Numpad0', 2], 'pad.point']] },
    { at: [19.5, 2.07], rows: [
      ['erase.page', 'tab.set', 'blank.5'], ['char.edit', 'ArrowUp', 'line.edit'], ['ArrowLeft', 'Home', 'ArrowRight'], ['seg.down', 'ArrowDown', 'seg.up'], ['text', 'blank.6', 'attribute'],
    ] },
  ],
  main: typing('ShiftLeft', 'hash', [['ControlLeft', 1.25], ['at', 1.25], ['Space', 3.25], 'Comma', 'Period', ['Enter', 2.75]]),
  more: [
    ['Escape', 'Tab', 'CapsLock', 'back', 'feed', 'Home'], ['Minus', 'Equal', 'Backslash', 'at', 'BracketLeft', 'BracketRight', 'under', 'Semicolon', 'Quote', 'Slash'], ['ShiftLeft', 'ControlLeft', 'ArrowLeft', 'ArrowDown', 'ArrowUp', 'ArrowRight'],
  ],
  pad: [['Numpad7', 'Numpad8', 'Numpad9', 'pad.minus'], ['Numpad4', 'Numpad5', 'Numpad6', 'pad.plus'], ['Numpad1', 'Numpad2', 'Numpad3', 'Enter'], [['Numpad0', 2], ['pad.point', 2]]],
  middle: [0, 15.5, 2.07],
});

const CREAM = '#e8e0c6';
/** Below: what the key does together with ALT, as it says on its front. */
const alt = (print: string, front: string, plain: number[], withAlt: number[], name?: string): HomeKey => ({ print, name, front, ink: CREAM, sent: { ...chord(...plain), chrChord: withAlt } });
const program = (n: number) => 0xffbd + n;
const FIGURES = ['|1', '@2', '#3', '$4', '%5', '^6', '&7', '*8', '(9', ')0', '_-', '+='];
const dark = (print: string, sent: HomeKey['sent'], name?: string): HomeKey => ({ print, name, ink: CREAM, sent });
/** The typewriter keyboard of an IBM 3278, on MVS. The PF keys are the figures with ALT; a phone has them by themselves as well. */
export const IBM3278 = homeBoard({
  look: {
    shell: '#d6d0bd', well: '#26272a', tones: { white: '#e9e7df', dark: '#303236' }, ink: '#1c202e', font: STROKES, weight: 500, slope: { side: 5, back: 3, front: 11 }, round: 4,
  },
  type: { one: 16.5, pair: 13, word: 8.5 }, mods: { ShiftLeft: 'shift', ShiftRight: 'shift', alt: 'chr' },
  tone: (id) => (/^(Key|Digit|Minus|Equal|Back(quote|slash)|cent|Semi|Quote|brace|angle|Comma|Period|Slash|Space)/.test(id) ? undefined : 'dark'),
  keys: {
    ...CHARS, ...Object.fromEntries([...DIGITS, 'Minus', 'Equal'].map((id, i) => [id, {
      print: id === 'Digit6' ? '¬|6' : `${FIGURES[i][0]}|${FIGURES[i][1]}`, front: `PF${i + 1}`, sent: { ...char(FIGURES[i][1], FIGURES[i][0]), chrChord: [program(i + 1)] },
    }])),
    ...Object.fromEntries(Array.from({ length: 12 }, (_, i) => [`F${i + 1}`, dark(`PF${i + 1}`, named(program(i + 1)))])),
    Backspace: dark('^left', named(BACKSPACE), 'Backspace'), Tab: dark('^tab', named(TAB)), cent: { print: '!', sent: char('!', '!') }, Backslash: { print: '¦|\\', sent: char('\\', '|') },
    backtab: { print: '|←', name: 'Tab back', front: 'HOME', ink: CREAM, sent: { ...chord(0xffe1, TAB), chrChord: [HOME] } }, CapsLock: dark('LOCK', named(0xffe5)), brace: { print: '}|{', sent: char('{', '}') },
    Enter: dark('^enter', named(RETURN)), ShiftLeft: dark('^shift', held(0xffe1)), ShiftRight: dark('^shift', held(0xffe2)), angle: { print: '>|<', sent: char('<', '>') }, Comma: { print: ',', sent: char(',', ',') }, Period: { print: '.', sent: char('.', '.') },
    reset: alt('RESET', 'DEV CNCL', [ESCAPE], [ESCAPE]), Space: { print: '', sent: named(0x20) }, alt: dark('ALT', held(ALT)), send: dark('ENTER', named(RETURN)),
    attention: alt('ATTN', 'SYS REQ', [CTRL, letter('a')], [CTRL, letter('s')], 'Attention'), clear: alt('CURSR\nSEL', 'CLEAR', [ALT, letter('c')], [ALT, letter('c')], 'Clear'), 'blank.1': nothing('', 'Blank key'),
    'erase.input': { print: '', name: 'Erase input', front: 'ERASE INPUT', ink: CREAM, sent: chord(ALT, letter('e')) }, blink: { ...nothing('CURSR\nBLINK'), ink: CREAM }, 'erase.eof': dark('ERASE\nEOF', named(END)),
    ident: { ...nothing('IDENT'), ink: CREAM }, click: { ...nothing('CLICK'), ink: CREAM }, dup: alt('DUP', 'PA1', [CTRL, letter('d')], [ALT, letter('1')]), mark: alt('FIELD\nMARK', 'PA2', [CTRL, letter('f')], [ALT, letter('2')]),
    Insert: dark('â', named(INSERT), 'Insert'), Delete: dark('a̸', named(DELETE), 'Delete'), ArrowUp: dark('^up', named(UP)), ArrowDown: dark('^down', named(DOWN)), ArrowLeft: dark('⇇', named(LEFT), 'Left'), ArrowRight: dark('⇉', named(RIGHT), 'Right'),
    pa1: dark('PA1', chord(ALT, letter('1'))), pa2: dark('PA2', chord(ALT, letter('2'))), clr: dark('CLEAR', chord(ALT, letter('c'))),
  },
  blocks: [
    { at: [0, 0], rows: [['attention', 'clear'], ['blank.1', 'erase.input'], ['blink', 'erase.eof'], ['ident', 'click']] },
    { at: [2.75, 0], rows: [
      ['Backquote', ...DIGITS, 'Minus', 'Equal', ['Backspace', 1.75]], [['Tab', 1.5], ...Q, 'cent', 'Backslash', ['backtab', 1.25]], [['CapsLock', 1.75], ...A, 'Semicolon', 'Quote', 'brace'],
      [['ShiftLeft', 1.25], 'angle', ...Z, 'Comma', 'Period', 'Slash', ['ShiftRight', 1.5]], [0.12, ['reset', 2.24], ['Space', 8.9], ['alt', 1.06], 0.9, ['send', 1.4]],
    ] },
    { at: [18.02, 0], rows: [['dup', 'mark'], ['Insert', 'Delete'], ['ArrowUp', 'ArrowDown'], ['ArrowLeft', 'ArrowRight']] },
  ],
  loose: [{ id: 'Enter', x: 16.5, y: 2, w: 1, h: 2 }],
  main: typing('ShiftLeft', 'Backspace', [['reset', 1.25], ['clr', 1.25], ['Space', 3.25], 'Comma', 'Period', ['send', 2.75]]),
  more: [
    ['F1', 'F2', 'F3', 'F4', 'F5', 'F6', ['clear', 1.5]], ['F7', 'F8', 'F9', 'F10', 'F11', 'F12', ['pa1', 1.5]],
    ['Backquote', 'Minus', 'Equal', 'cent', 'Backslash', 'Semicolon', 'Quote', 'brace', 'angle', 'Slash'], ['attention', 'dup', 'mark', 'erase.input', 'erase.eof', 'Insert', 'Delete', 'pa2'],
    ['ShiftLeft', 'CapsLock', 'alt', 'Tab', 'backtab', 'ArrowLeft', 'ArrowDown', 'ArrowUp', 'ArrowRight', 'Enter'],
  ],
  middle: [2.75, 17.5],
});
