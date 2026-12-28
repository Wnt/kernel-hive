// Which lamps of the IBM 7094 are lit, by what its emulator holds in its registers. A lamp has the name of its node
// in the model (docs/lab/IBM7094.md). Real lamps showed a blur of all the states of a tenth of a second; here one of
// them stands for the others, as in a photo.

/** A register of more than 32 bits comes as its upper part and its 18 lower bits. */
const wide = (state: Uint32Array, at: number, bit: number) => (bit < 18 ? state[at + 1] >>> bit : state[at] >>> (bit - 18)) & 1;

/** Bits are counted from the sign on the left: 1 to 35 in a word, 3 to 17 in an index register, 21 to 35 in the counter. */
const WORD: Record<string, number> = { storage: 10, accumulator: 12, mq: 14 };
/** The accumulator has two more bits, and its sign before those. */
const EXTRA: Record<string, number> = { accumulator_s: 37, accumulator_q: 36, accumulator_p: 35 };
const [IC, OP, FLAG, ADDRESS, SENSE, INDEX, UNIT, SELECT] = [2, 3, 4, 5, 6, 18, 26, 30];

const FLAGS: Record<string, number> = {
  automatic: 0o1, program_stop: 0o2, trap: 0o4, multiple_tag_mode: 0o10, accumulator_overflow: 0o20, quotient_overflow: 0o40,
  divide_check: 0o100, io_check: 0o200, trap_control: 0o2000,
};
/** The tape units that stand here, by the number on their dial: the system, the jobs and the listing. The first two
 *  have reels that cannot be written on. */
export const UNITS = [1, 3, 4];
const PROTECTED = 2;
const CHANNELS = 4;

function register(name: string, bit: number, state: Uint32Array): boolean | null {
  if (name in WORD) return wide(state, WORD[name], 35 - bit) === 1;
  if (name === 'counter') return ((state[IC] >>> (35 - bit)) & 1) === 1;
  if (name === 'address') return ((state[ADDRESS] >>> (17 - bit)) & 1) === 1;
  if (name === 'sense') return ((state[SENSE] >>> (4 - bit)) & 1) === 1;
  if (name === 'instruction') return bit <= 11 ? ((state[OP] >>> (11 - bit)) & 1) === 1 : bit <= 13 && (state[FLAG] & 8) > 0;
  const index = /^index_([a-g])$/.exec(name);
  return index ? ((state[INDEX + index[1].charCodeAt(0) - 97] >>> (17 - bit)) & 1) === 1 : null;
}

/** The card reader and the printer on channel A, as the channel selects them. */
const [READER, PRINTER] = [0o321, 0o361];

const busy = (state: Uint32Array, channel: number) => channel < CHANNELS && state[SELECT + channel] > 0;

/** What the names of the lamps are, whatever the machine does. */
function tapeLamp(unit: number, lamp: string, state: Uint32Array) {
  if (lamp === 'density_high') return true;
  if (lamp === 'file_protect') return unit < PROTECTED;
  return lamp === 'selected' && busy(state, 0) && (state[UNIT] & 0o117) === UNITS[unit];
}

export function isLampLit(lamp: string, state: Uint32Array): boolean {
  if (lamp in FLAGS) return (state[1] & FLAGS[lamp]) > 0;
  if (lamp in EXTRA) return wide(state, WORD.accumulator, EXTRA[lamp]) === 1;
  if (lamp === 'storage_s' || lamp === 'mq_s') return wide(state, WORD[lamp.slice(0, -2)], 35) === 1;
  if (lamp === 'instruction_s') return (state[OP] & 0o100000) > 0;
  if (lamp === 'read_write_select') return Array.from({ length: CHANNELS }, (_, i) => i).some((i) => busy(state, i));
  const channel = /^channel_busy_([a-h])$/.exec(lamp);
  if (channel) return busy(state, channel[1].charCodeAt(0) - 97);
  const drive = /^drive_([1-3])_(.+)$/.exec(lamp);
  if (drive) return tapeLamp(Number(drive[1]) - 1, drive[2], state);
  const [, name, bit] = /^(.+)_(\d+)$/.exec(lamp) ?? [];
  return name !== undefined && register(name, Number(bit), state) === true;
}

const selected = (state: Uint32Array, device: number) => busy(state, 0) && state[UNIT] === device;
export const isReading = (state: Uint32Array) => selected(state, READER);
/** Both are the computer's from the START key on. Nothing jams, blows a fuse or runs out of paper here. */
const device = (unit: number) => (lamp: string, state: Uint32Array) => (
  lamp === 'power' || lamp === 'ready' || (lamp === 'selected' && selected(state, unit)));
export const isReaderLit = device(READER);
export const isPrinterLit = device(PRINTER);
