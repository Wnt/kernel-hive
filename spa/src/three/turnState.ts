// ============================================================================
//  turnState — what the server says about one's turn at a station, in words
//  ---------------------------------------------------------------------------
//  scripts/serve/turns.py decides; this only reads its answers. An answer that
//  cannot be read, or none at all, counts as "free": the server refuses the
//  stream itself, so a page that is wrong here shows a poorer message, no more.
// ============================================================================

export type TurnState =
  /** `others`: how many more are at the machine, which no turns keep them from. */
  | { state: 'free'; others?: number }
  | { state: 'playing'; secondsLeft: number; waiting: number }
  | { state: 'waiting'; place: number; waiting: number; atMostSeconds: number }
  | { state: 'ready'; secondsLeft: number }
  | { state: 'over'; reason: 'ended' | 'missed'; waiting: number; inUse: boolean }
  | { state: 'resting' }
  | { state: 'full'; waiting: number }
  /** An admin keeps the machine for the invited, or from everybody. */
  | { state: 'invited' }
  | { state: 'nobody' };

export const FREE: TurnState = { state: 'free' };

/** How often an open page says that it is still there. The server forgets it after 90 s. */
const BEAT_MS = 15000;
/** The clock on the page may run a little ahead of the server's. */
const LATE_MS = 700;

const NUMBERS = new Map<unknown, readonly string[]>(Object.entries({
  free: [], resting: [], invited: [], nobody: [], playing: ['secondsLeft', 'waiting'], waiting: ['place', 'waiting', 'atMostSeconds'],
  ready: ['secondsLeft'], over: ['waiting'], full: ['waiting'],
}));

export function readTurn(doc: unknown): TurnState {
  if (typeof doc !== 'object' || doc === null) return FREE;
  const row = doc as Record<string, unknown>;
  const numbers = NUMBERS.get(row.state);
  if (!numbers?.every((key) => Number.isFinite(row[key]))) return FREE;
  return row as TurnState;
}

/** The station whose turns count for this signal document. A visitor's own copy has none. */
export function turnStation(signal: string): string | null {
  return /^\/signal\/([^/?]+)\.json$/.exec(signal)?.[1] ?? null;
}

export function blocks(turn: TurnState): boolean {
  return turn.state !== 'free' && turn.state !== 'playing';
}

/** Whether what one does to the machine now is done to somebody else's work too. */
export const taken = (turn: TurnState): boolean => blocks(turn) || (turn.state === 'free' && (turn.others ?? 0) > 0);

/** When to ask again: at the latest a beat from now, and as soon as a time runs out. */
export function nextAskMs(turn: TurnState): number {
  const ends = turn.state === 'playing' || turn.state === 'ready' ? turn.secondsLeft * 1000 + LATE_MS : Infinity;
  return Math.min(BEAT_MS, ends);
}

const minutes = (seconds: number) => {
  const n = Math.max(1, Math.ceil(seconds / 60));
  return `${n} minute${n === 1 ? '' : 's'}`;
};
const seconds = (n: number) => `${n} more second${n === 1 ? '' : 's'}`;
const others = (n: number) => (n === 1 ? '1 person is waiting' : `${n} people are waiting`);

export interface TurnWords {
  title: string;
  text: string;
  /** The button that asks for a turn. */
  button?: string;
}

/** What stands in place of the picture, for a visitor who is kept from the machine. */
export function turnWords(turn: TurnState, name: string): TurnWords | null {
  switch (turn.state) {
    case 'waiting':
      return {
        title: turn.place === 1 ? 'You are next in line' : `You are number ${turn.place} in line`,
        text: `Somebody else is using ${name}. Your turn comes in ${minutes(turn.atMostSeconds)} at most. Keep this page open.`,
      };
    case 'ready':
      // The server's word on it has not come yet.
      if (turn.secondsLeft <= 0) return turnWords({ state: 'over', reason: 'missed', waiting: 0, inUse: false }, name);
      return { title: 'It is your turn', text: `${name} is free for you for ${seconds(turn.secondsLeft)}.`, button: 'Start' };
    case 'over':
      if (turn.reason === 'missed') {
        return { title: 'Your turn was not started in time', text: 'It went to the next in line, if there was one.', button: 'Wait in line again' };
      }
      return turn.inUse || turn.waiting
        ? { title: 'Your time is up', text: `${turn.waiting ? others(turn.waiting) : 'Somebody else is'} at ${name} now.`, button: 'Wait in line again' }
        : { title: 'Your time is up', text: `Nobody is waiting for ${name}, so you can go on.`, button: 'Go on' };
    case 'resting':
      return {
        title: `${name} is asleep`,
        text: 'The museum’s computer is at full load, so no more machines wake up right now. This page tries again by itself. A machine somebody is using may still be open.',
      };
    case 'full':
      return { title: 'The line is full', text: `${others(turn.waiting)} for ${name} already.`, button: 'Try again' };
    case 'invited':
      return { title: `${name} is for invited visitors`, text: 'An account you made yourself does not open it. You can still look at it in the museum and read about it.' };
    case 'nobody':
      return { title: `${name} is out of use for now`, text: 'You can still look at it in the museum and read about it.' };
    default:
      return null;
  }
}

/** The time left, told only when it matters: near the end, or when somebody waits. */
export function timeLeft(turn: TurnState): string | null {
  if (turn.state !== 'playing' || (turn.secondsLeft > 600 && !turn.waiting)) return null;
  const left = `${minutes(turn.secondsLeft)} left`;
  return turn.waiting ? `${left}, ${others(turn.waiting)}` : left;
}
