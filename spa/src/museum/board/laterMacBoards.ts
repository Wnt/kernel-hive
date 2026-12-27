// The keyboard of the Power Mac G5 (blender/hq/machines/g5_art.py). It has more function keys than a PC,
// whose keys the emulator takes them for: the sixteenth is not heard.
import { both, command, extended, SLANTED } from './macBoards';
import { F } from './pcBoard';

const OPTION = { AltLeft: both('option', 'alt', 10.5), AltRight: both('option', 'alt', 10.5), MetaLeft: command('appleOpen', 0.6), MetaRight: command('appleOpen', 0.6) };

/** The white one of 2003, with all its function keys in one row. */
export const APPLE_WHITE = extended({
  look: { shell: '#d9dcdd', well: '#a9acae', tones: { key: '#eeefed' }, ink: '#6d7076', slanted: true, font: SLANTED, weight: 500, slope: { side: 3, back: 2, front: 5 }, round: 5 },
  type: { one: 15.5, pair: 13, word: 10.5, low: true },
  keys: {
    ...OPTION, NumLock: both('clear', 'num\nlock', 10.5), F16: 'F16',
    'vol.down': { print: 'vol\n-', name: 'Volume down' }, 'vol.up': { print: 'vol\n+', name: 'Volume up' }, mute: 'mute', eject: 'eject',
  },
  gaps: [0, 0], figures: 1, nav: 15.565, pad: 19.13, caps: 1.75, above: ['vol.down', 'vol.up', 'mute', 'eject'],
  top: [[['Escape', 1.5], ...F(1, 12), ['PrintScreen', 1.5]], ['ScrollLock', 'Pause', 'F16']],
});
