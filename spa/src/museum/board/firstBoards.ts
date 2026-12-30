// The keyboards of the big and the early machines: the terminals of the Cray and the BESM-6 (blender/hq/machines: dialogue80/layout.py,
// vt340/art.py), the console of the CDC 6600 (cdc6600/console.py), the typewriters of the PDP-1 and the PDP-7 (pdp1/typewriter.py,
// pdp7/layout.py), and the TRS-80 (trs80m3/art.py). All send the characters on their keys, for those stand where no PC has them.
import type { Board, BoardKey } from './boardTypes';
import { half } from './fullPages';
import { homeBoard, typing } from './homeBoard';
import { char, chord, held, named, type HomeKey } from './homeKeys';
import { HELVETICA } from './pcBoard';
import { DIGITS, LETTER_ROWS } from './pcKeys';

const [Q, A, Z] = LETTER_ROWS;
const NARROW = '"DIN 1451", "Barlow", "Roboto Condensed", Helvetica, Arial, sans-serif';
const CTRL = 0xffe3;
const [BACKSPACE, TAB, RETURN, ESCAPE, HOME, PAGE_UP, PAGE_DOWN] = [0xff08, 0xff09, 0xff0d, 0xff1b, 0xff50, 0xff55, 0xff56];
const F = (n: number) => 0xffbd + n;
const SHIFTS = { ShiftLeft: 'shift', ShiftRight: 'shift' } as const;
const MODS = { ...SHIFTS, ControlLeft: 'ctrl' } as const;
/** Two keys that may be down at once: a ship turns and flies. */
const GAME = /^(Key|Arrow|Space)/;

type Prints = Record<string, HomeKey>;
/** Keys by what they send: a character, and another with Shift. */
const signs = (all: Record<string, [plain: string, shifted?: string]>): Prints => Object.fromEntries(Object.entries(all).map(([id, [plain, shifted]]) => (
  [id, { print: shifted ? `${shifted}|${plain}` : plain, sent: char(plain, shifted ?? plain) }])));
/** The figures from 1 to 0, with the sign over each. */
const row = (upper: string) => signs(Object.fromEntries(DIGITS.map((id, i) => [id, [id.slice(-1), upper[i]] as [string, string?]])));
const word = (print: string, keysym: number, name?: string): HomeKey => ({ print, name, sent: named(keysym) });
/** Keys that the program behind the line knows nothing of. */
const nothing = (all: Record<string, string>): Prints => Object.fromEntries(Object.entries(all).map(([id, print]) => [id, { print, name: print ? undefined : 'Blank key', sent: chord() }]));
const WAYS: Prints = { ArrowUp: word('^up', 0xff52), ArrowDown: word('^down', 0xff54), ArrowLeft: word('^left', 0xff51), ArrowRight: word('^right', 0xff53) };
const pad = (): Prints => Object.fromEntries([...'0123456789'].map((n) => [`Numpad${n}`, { print: n, name: `${n} on the number pad`, sent: char(n) }]));
const shift = (print = 'SHIFT', right = print): Prints => ({ ShiftLeft: { print, name: 'Shift', sent: held(0xffe1) }, ShiftRight: { print: right, name: 'Shift', sent: held(0xffe2) } });
const ctrl = { print: 'CTRL', sent: held(CTRL) };
const Space = { print: '', sent: named(0x20) };
const at = (id: string, x: number, y: number, w = 1, h = 1): Pick<BoardKey, 'id' | 'x' | 'y' | 'w' | 'h'> => ({ id, x, y, w, h });

const EDITS = {
  print: 'PRINT', 'send.line': 'SEND\nLINE', 'send.page': 'SEND\nPAGE', 'back.tab': 'BACK\nTAB', 'tab.set': 'TAB\nSET', 'tab.clear': 'TAB\nCLEAR', 'line.erase': 'LINE\nERASE', 'page.erase': 'PAGE\nERASE', clear: 'CLEAR',
  'line.ins': 'LINE\nINS', 'line.del': 'LINE\nDEL', 'char.ins': 'CHAR\nINS', 'char.del': 'CHAR\nDEL', protect: 'PROT\nMODE', block: 'BLOCK\nCONV', 'write.protect': 'WRITE\nPROT', blank: '', 'prog.a': 'PROG A', 'prog.b': 'PROG B',
};
/** The Ampex Dialogue 80, of which the Cray X-MP has two. The Cray takes its commands in capitals only, so the letters are always those and CAPS LOCK has nothing to do. */
export const DIALOGUE_80 = homeBoard({
  look: { shell: '#d9d2bd', well: '#17181a', tones: { grey: '#6f6b64', blue: '#252b35' }, ink: '#e6e0ce', font: NARROW, weight: 500, slope: { side: 5, back: 3, front: 8 }, round: 5 },
  type: { one: 16.5, pair: 13, word: 8.5 }, mods: MODS,
  tone: (id) => (id in EDITS ? 'blue' : undefined),
  keys: {
    ...row('!"#$%&\'()_'), ...pad(), ...WAYS, ...shift(), ...nothing(EDITS), ...nothing({ Break: 'BREAK', CapsLock: 'CAPS\nLOCK' }), ControlLeft: ctrl, Space,
    ...Object.fromEntries(LETTER_ROWS.flat().map((id) => [id, { print: id.slice(-1), sent: { ...char(id.slice(-1), id.slice(-1)), keysym: id.slice(-1).toLowerCase().charCodeAt(0) } }])),
    ...signs({ Backslash: ['\\', '|'], Quote: [':', '*'], Minus: ['-', '='], at: ['@', '`'], caret: ['^', '~'], Semicolon: [';', '+'], BracketLeft: ['[', '{'], BracketRight: [']', '}'], Comma: [',', '<'], Period: ['.', '>'], Slash: ['/', '?'], 'pad.minus': ['-'], 'pad.comma': [','], 'pad.point': ['.'] }),
    Tab: word('TAB', TAB), 'pad.tab': word('TAB', TAB), Escape: word('ESC', ESCAPE), Enter: word('RETURN', RETURN), 'pad.enter': word('ENTER', RETURN), 'new.line': word('NEW\nLINE', RETURN), Backspace: word('DEL', BACKSPACE), Home: word('HOME', HOME),
    feed: { print: 'LINE\nFEED', sent: chord(CTRL, 0x6a) },
  },
  blocks: [
    { at: [0, 1.5], rows: [
      [['Backslash', 1.25], ...DIGITS, 'Quote', 'Minus', 'at', 'Tab'], [['Escape', 1.75], ...Q, 'caret', 'feed', ['Enter', 1.5]], ['CapsLock', 'ControlLeft', ...A, 'Semicolon', 'BracketLeft', 'BracketRight', ['new.line', 1.25]],
      ['Break', ['ShiftLeft', 1.5], ...Z, 'Comma', 'Period', 'Slash', ['ShiftRight', 1.5], ['Backspace', 1.25]], [1.75, ['prog.a', 1.75], ['Space', 8], ['prog.b', 1.75]],
    ] },
    { at: [15.75, 0], rows: [['print', 'send.line', 'send.page']] }, { at: [15.75, 1.5], rows: [['back.tab', 'tab.set', 'tab.clear'], ['line.erase', 'page.erase', 'clear'], ['line.ins', 'ArrowUp', 'line.del'], ['ArrowLeft', 'Home', 'ArrowRight'], ['char.ins', 'ArrowDown', 'char.del']] },
    { at: [19.25, 1.5], rows: [['protect', 'block', 'write.protect', 'blank'], ['Numpad7', 'Numpad8', 'Numpad9', 'pad.minus'], ['Numpad4', 'Numpad5', 'Numpad6', 'pad.tab'], ['Numpad1', 'Numpad2', 'Numpad3'], ['pad.comma', 'Numpad0', 'pad.point']] },
  ],
  loose: [at('pad.enter', 22.25, 4.5, 1, 2)],
  main: typing('ShiftLeft', 'Backspace', [['ControlLeft', 1.25], ['Slash', 1.25], ['Space', 3.25], 'Comma', 'Period', ['Enter', 2.75]]),
  more: [
    ['Escape', 'Tab', 'feed', 'Home', 'new.line'], ['Quote', 'Minus', 'at', 'caret', 'Backslash', 'Semicolon', 'BracketLeft', 'BracketRight', 'Slash'], [half('ShiftLeft'), half('ControlLeft'), ...['ArrowLeft', 'ArrowDown', 'ArrowUp', 'ArrowRight'].map(half)],
  ],
  pad: [['Numpad7', 'Numpad8', 'Numpad9', 'pad.minus'], ['Numpad4', 'Numpad5', 'Numpad6', 'pad.tab'], ['Numpad1', 'Numpad2', 'Numpad3', 'pad.comma'], [['Numpad0', 2], 'pad.point', 'pad.enter']],
  middle: [0, 15.25, 1.5],
});

const LINE = { off: 'OFF\nLINE', on: 'ON\nLINE', print: 'PRINT', mp: 'MP\nON', par: 'PAR\nERR', ul: 'UL', blink: 'CTRL\nBLINK', erase: 'ERASE', dl: 'DL', il: 'IL', dc: 'DC', ic: 'IC', etx: 'ETX', repeat: 'REPT', lock: 'SHIFT\nLOCK', Home: 'HOME' };
const IVORY = '#26282c';
const ivory = (keys: Prints): Prints => Object.fromEntries(Object.entries(keys).map(([id, key]) => [id, { ...key, ink: IVORY, tone: 'ivory' }]));
/**
 * The Videoton VT-340 of the BESM-6. SEND hands the job in, as F2 does, and ROLL turns the paper back. A phone has the keys
 * of the machine's desk as well, and TAB changes to Russian letters.
 */
export const VT340 = homeBoard({
  look: { shell: '#5187a0', well: '#1c1c1f', tones: { grey: '#6e716f', ivory: '#d4cfb8' }, ink: '#e9dfca', font: NARROW, weight: 500, slope: { side: 5, back: 3, front: 8 }, round: 5 },
  type: { one: 16.5, pair: 13, word: 8.5 }, mods: MODS, beyond: true,
  keys: {
    ...nothing(LINE), ...WAYS, ...shift(), ControlLeft: ctrl,
    ...ivory({
      ...row('!"#$%&\'()'), ...Object.fromEntries(LETTER_ROWS.flat().map((id) => [id, { print: id.slice(-1), sent: char(id.slice(-1).toLowerCase(), id.slice(-1)) }])), Space,
      ...signs({ Quote: [':', '*'], Minus: ['-', '='], Semicolon: [';', '+'], Comma: [',', '<'], Period: ['.', '>'], Slash: ['/', '?'] }),
      ...Object.fromEntries([...'O_P@K[L\\N^M]'].flatMap((c, i, all) => (i % 2 ? [] : [[`Key${c}`, { print: `${all[i + 1]}|${c}`, name: c, sent: char(c.toLowerCase(), all[i + 1]) }]]))),
    }),
    send: word('SEND', F(2), 'Send, F2'), roll: word('ROLL', PAGE_UP, 'Roll, Page Up'), Tab: word('TAB', TAB), Escape: word('ALT\nMODE', ESCAPE, 'Alt mode, Esc'), feed: word('LINE\nFEED', RETURN), Enter: word('RE-\nTURN', RETURN, 'Return'), Backspace: word('DEL', BACKSPACE),
    escape: word('ESC', ESCAPE), F2: word('F2', F(2)), F5: word('F5', F(5)), F6: word('F6', F(6)), F7: word('F7', F(7)), PageUp: word('PAGE\nUP', PAGE_UP), PageDown: word('PAGE\nDOWN', PAGE_DOWN),
  },
  blocks: [{ at: [0, 0], rows: [
    ['off', 'on', 'print', 'send', 1, 'mp', 'par', 'roll', 'ul', 'blink', 1, 'erase', 1, 'dl', 'il', 'dc', 'ic'], [], [0.5, ...DIGITS, 'Quote', 'Minus', 'Tab', 2, 'Home'], ['Escape', ...Q, 'feed', 'Enter', 'etx'],
    [0.25, 'ControlLeft', ...A, 'Semicolon', 'Backspace', 'repeat', 2.25, 'ArrowUp'], [0.75, 'ShiftLeft', ...Z, 'Comma', 'Period', 'Slash', 'ShiftRight', 'lock', 1.25, 'ArrowLeft', 'ArrowRight'], [2.75, ['Space', 8], 4.75, 'ArrowDown'],
  ] }],
  main: typing('ShiftLeft', 'Backspace', [['Escape', 1.25], ['Tab', 1.25], ['Space', 3.25], 'Comma', 'Period', ['Enter', 2.75]]),
  more: [
    ['escape', 'F2', 'F5', 'F6', 'F7'], ['Quote', 'Semicolon', 'Minus', 'Slash', 'Tab', 'PageUp', 'ArrowUp', 'PageDown'], ['ShiftLeft', 'ControlLeft', 'send', 'roll', 'feed', 'ArrowLeft', 'ArrowDown', 'ArrowRight'],
  ],
  middle: [0, 15, 2],
});

/** The console of the CDC 6600. Of its two blank keys the first erases the line, the second turns the left tube to its next display. */
export const CDC6600 = homeBoard({
  look: { shell: '#2a2e36', well: '#0b0c10', tones: { key: '#696b6e' }, ink: '#f0f0ec', font: HELVETICA, weight: 500, slope: { side: 5, back: 3, front: 8 }, round: 4 },
  type: { one: 16.5, pair: 13, word: 8.5 }, mods: {},
  keys: {
    ...row(''), ...signs({ Equal: ['='], NumpadAdd: ['+'], Minus: ['-'], NumpadMultiply: ['*'], Slash: ['/'], Comma: [','], Period: ['.'], open: ['('], close: [')'] }), Space,
    'blank.1': { print: '', name: 'Blank key, erases the line', sent: named(ESCAPE) }, 'blank.2': { print: '', name: 'Blank key, next display', sent: char(']') },
    Backspace: { print: 'BKSP', name: 'Backspace', ink: '#1d1c1f', sent: named(BACKSPACE) }, Enter: { print: 'CR', name: 'Return', ink: '#1d1c1f', sent: named(RETURN) },
  },
  blocks: [{ at: [0.25, 0], rows: [['Digit0', ...DIGITS.slice(0, 9), 'blank.1', 'Equal', 'blank.2'], [0.5, ...Q, 'NumpadAdd', 'Minus']] }, { at: [0, 2], rows: [['Backspace', ...A, 'NumpadMultiply', 'Slash'], [0.5, 'Enter', ...Z, 'Comma', 'Period', 'open', 'close'], [2, ['Space', 8.9]]] }],
  main: [DIGITS, [0.5, ...Q], [0.75, ...A], [['NumpadAdd', 1.25], ...Z, ['Backspace', 2.25]], [['Space', 4], ['Comma', 1.5], ['Period', 2], ['Enter', 3]]],
  more: [['NumpadAdd', 'Minus', 'NumpadMultiply', 'Slash', 'open', 'close'], [2, 'blank.1', 'Equal', 'blank.2', 2]],
});

/**
 * The PDP-1's typewriter. Its own signs go as those that the museum's program takes for them. A phone has the keys that
 * choose a tape as well.
 */
export const SOROBAN = homeBoard({
  look: { shell: '#c8c3b5', well: '#232a30', tones: { key: '#67645e' }, ink: '#e6e3d8', font: '"Futura", "Century Gothic", "Jost", Helvetica, Arial, sans-serif', weight: 500, slope: { side: 4, back: 2, front: 7 }, round: 9 },
  type: { one: 15.5, pair: 13, word: 8 }, mods: SHIFTS, together: GAME, beyond: true,
  keys: {
    ...signs({ Digit1: ['1', '"'], Digit2: ['2', "'"], Digit3: ['3', '~'], Digit7: ['7', '<'], Digit8: ['8', '>'], open: ['(', '['], close: [')', ']'], under: ['_', '|'], Minus: ['-', '+'], Comma: [',', '='], Slash: ['/', '?'] }),
    Digit4: { print: '⊃|4', sent: char('4', '#') }, Digit5: { print: '∨|5', sent: char('5', '!') }, Digit6: { print: '∧|6', sent: char('6', '&') }, Digit9: { print: '↑|9', sent: char('9', '^') }, Digit0: { print: '→|0', sent: char('0', '\\') },
    over: { print: '‾|·', name: 'Middle dot', sent: char('@', '@') }, Period: { print: '×|.', sent: char('.', '*') }, ...WAYS, ...shift('SHIFT\n↑', 'SHIFT\n↓'), Space, ...nothing({ 'margin.l': 'MAR\nREL', 'margin.r': 'MAR\nSET' }),
    Tab: word('TAB\nKEY', TAB, 'Tab'), Backspace: word('BACK\nSPACE', BACKSPACE), Enter: word('RETURN', RETURN), Escape: word('ESC', ESCAPE), F1: word('SPACE\nWAR!', F(1), 'Spacewar!, F1'), F2: word('MINSKY\nTRON', F(2), 'Minskytron, F2'), F3: word('SNOW\nFLAKE', F(3), 'Snowflake, F3'), F4: word('TYPE\nWRITER', F(4), 'Expensive Typewriter, F4'),
  },
  blocks: [
    { at: [1.155, 0.7], rows: [[...DIGITS, 'open', 'close']] }, { at: [1.59, 1.7], rows: [[...Q, 'under']] }, { at: [1.806, 2.7], rows: [[...A, 'Minus', 'over']] }, { at: [2.283, 3.7], rows: [[...Z, 'Comma', 'Period', 'Slash']] },
  ],
  loose: [
    at('margin.l', 0.3, 0, 0.85, 0.8), at('Tab', 0, 0.85, 1.1, 1.15), at('ShiftLeft', 0.63, 3.65, 1.1, 1.05), at('margin.r', 13.18, 0, 0.85, 0.8), at('Backspace', 13.2, 0.95, 0.9, 0.85), at('Enter', 13.18, 1.85, 1.31, 1.6),
    at('ShiftRight', 13.18, 3.65, 1.1, 1.05), at('Space', 3.94, 4.75, 6.35, 0.8),
  ],
  main: typing('ShiftLeft', 'Backspace', [['Escape', 1.25], ['Space', 4.25], ['Comma', 1.25], ['Period', 1.25], ['Enter', 2.5]]),
  more: [['Escape', 'F1', 'F2', 'F3', 'F4'], ['open', 'close', 'under', 'Minus', 'over', 'Slash', 'Tab'], [half('ShiftLeft'), ...['ArrowLeft', 'ArrowUp', 'ArrowDown', 'ArrowRight'].map(half)]],
});

/**
 * The Teletype Model 33 of the PDP-7. RUB OUT takes the last character back, which this Unix does with #. A phone has the
 * keys that go from the paper to the scope and fly in Space Travel as well.
 */
export const TELETYPE_33 = homeBoard({
  look: { shell: '#d0cab9', well: '#1f1f21', tones: { key: '#77776f' }, ink: '#f2f0e8', font: NARROW, weight: 500, slope: { side: 4, back: 3, front: 6 }, round: 12, foot: 13, gap: 4 },
  type: { one: 16, pair: 12.5, word: 7.5 }, mods: MODS, together: GAME, beyond: true,
  keys: {
    ...row('!"#$%&\'()'), ...signs({ Quote: [':', '*'], Minus: ['-', '='], Semicolon: [';', '+'], Comma: [',', '<'], Period: ['.', '>'], Slash: ['/', '?'] }), ...nothing({ here: 'HERE\nIS', repeat: 'REPT', Break: 'BREAK' }), ...shift(), ...WAYS, ControlLeft: ctrl, Space,
    KeyO: { print: '←|O', name: 'O', sent: char('o', '_') }, KeyP: { print: '@|P', name: 'P', sent: char('p', '@') }, KeyN: { print: '↑|N', name: 'N', sent: char('n', '^') }, KeyG: { print: 'BELL|G', name: 'G', sent: char('g', 'G') }, KeyI: { print: 'TAB|I', name: 'I', sent: char('i', 'I') },
    Escape: word('ALT\nMODE', ESCAPE, 'Alt mode, Esc'), feed: word('LINE\nFEED', RETURN), Enter: word('RE-\nTURN', RETURN, 'Return'), Backspace: word('RUB\nOUT', BACKSPACE),
    Tab: word('TAB', TAB), F2: word('F2', F(2)), PageUp: word('PAGE\nUP', PAGE_UP), PageDown: word('PAGE\nDOWN', PAGE_DOWN), plus: { print: '+', sent: char('+') }, minus: { print: '-', sent: char('-') },
  },
  blocks: [
    { at: [0.6, 0], rows: [[...DIGITS, 'Quote', 'Minus', 'here']] }, { at: [0.075, 1], rows: [['Escape', ...Q, 'feed', 'Enter']] },
    { at: [0, 2], rows: [[['ControlLeft', 1.23], ...A, 'Semicolon', 'Backspace', 0.4, 'repeat', 'Break']] }, { at: [0.52, 3], rows: [[['ShiftLeft', 1.23], ...Z, 'Comma', 'Period', 'Slash', ['ShiftRight', 1.25]]] },
  ],
  loose: [at('Space', 4.88, 4, 4.25)],
  main: typing('ShiftLeft', 'Backspace', [['ControlLeft', 1.25], ['Slash', 1.25], ['Space', 3.25], 'Minus', 'Period', ['Enter', 2.75]]),
  more: [['Escape', 'Tab', 'F2', 'PageUp', 'PageDown', 'feed'], ['Quote', 'Semicolon', 'Comma', 'Slash', 'minus', 'plus', 'ArrowUp', 1], ['ShiftLeft', 'ControlLeft', 'KeyQ', 'KeyR', 'Space', 'ArrowLeft', 'ArrowDown', 'ArrowRight']],
});

/** The TRS-80 Model III. RESET is the orange button beside its keys, and SHIFT with 0 changes to small letters. */
export const TRS80: Board = homeBoard({
  look: { shell: '#8b8d8c', well: '#141517', tones: { black: '#232427', cream: '#e2dac0', orange: '#ee6a1c' }, ink: '#e8e2cd', font: NARROW, weight: 500, slope: { side: 5, back: 3, front: 9 }, round: 4 },
  type: { one: 16.5, pair: 13, word: 9 }, mods: SHIFTS, together: GAME, beyond: true,
  keys: {
    ...row('!"#$%&\'()'), ...signs({ Quote: [':', '*'], Minus: ['-', '='], at: ['@'], Semicolon: [';', '+'], Comma: [',', '<'], Period: ['.', '>'], Slash: ['/', '?'], 'pad.point': ['.'] }), ...pad(), ...WAYS, ...shift(), Space,
    Escape: word('BREAK', ESCAPE), clear: word('CLEAR', HOME), Enter: { ...word('ENTER', RETURN), tone: 'cream', ink: '#161514' }, 'pad.enter': { ...word('ENTER', RETURN), tone: 'cream', ink: '#161514' },
    small: word('SHIFT\n0', F(6), 'Small letters'), reset: { ...word('RESET', F(10)), tone: 'orange', ink: '#161514' },
  },
  blocks: [
    { at: [0.504, 0], rows: [[...DIGITS, 'Quote', 'Minus', 'Escape']] }, { at: [0, 1], rows: [['ArrowUp', ...Q, 'at', 'ArrowLeft', 'ArrowRight']] },
    { at: [0.247, 2], rows: [['ArrowDown', ...A, 'Semicolon', ['Enter', 2], 'clear'], [['ShiftLeft', 1.5], ...Z, 'Comma', 'Period', 'Slash', ['ShiftRight', 1.5]], [2.5, ['Space', 8]]] },
    { at: [15.31, 0], rows: [['Numpad7', 'Numpad8', 'Numpad9'], ['Numpad4', 'Numpad5', 'Numpad6'], ['Numpad1', 'Numpad2', 'Numpad3'], ['Numpad0', 'pad.point', 'pad.enter']] },
  ],
  main: typing('ShiftLeft', 'ArrowLeft', [['Escape', 1.5], ['Space', 4], 'Comma', 'Period', ['Enter', 3]]),
  more: [['Escape', 'clear', 'small', 'reset'], ['at', 'Quote', 'Semicolon', 'Minus', 'Slash', 'ArrowUp', 1], [half('ShiftLeft'), ['Space', 2.5], 'ArrowLeft', 'ArrowDown', 'ArrowRight']],
  pad: [['Numpad7', 'Numpad8', 'Numpad9'], ['Numpad4', 'Numpad5', 'Numpad6'], ['Numpad1', 'Numpad2', 'Numpad3'], ['Numpad0', 'pad.point', 'pad.enter']],
  middle: [0, 14.3],
});
