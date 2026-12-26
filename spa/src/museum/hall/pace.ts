// How finely the hall is drawn while something moves. A picture that stands still is as
// sharp as the screen; a moving one only as sharp as the computer draws in time.

/** `ratio`: pixels drawn for each of the page's, at most. `bare`: without floor mirror, sunbeams and glow. */
export interface Fineness { ratio: number; bare: boolean }
const LADDER: Fineness[] = [
  { ratio: 2, bare: false }, { ratio: 1.5, bare: false }, { ratio: 1.25, bare: false }, { ratio: 1, bare: false },
  { ratio: 1, bare: true }, { ratio: 0.75, bare: true },
];
/** What one that has to go without the extras draws of a picture that stands still. */
const PLAIN_REST = 1.5;

/** The steps that differ on a screen with so many pixels for each of the page's. */
export function ladderFor(screen: number): Fineness[] {
  const steps = LADDER.map(({ ratio, bare }) => ({ ratio: Math.min(ratio, screen), bare }));
  return steps.filter(({ ratio, bare }, i) => !i || ratio !== steps[i - 1].ratio || bare !== steps[i - 1].bare);
}

/** Longer than this a picture came late, and longer than that something else held it up. */
const [LATE_S, HELD_UP_S] = [1 / 45, 0.1];
/** The card's own time for a picture, of the 16.7 ms it has. */
const CARD_MS = 15;
const LOOKS = 24;
/** The share of late pictures that is too many, and of those the card took too long for. */
const TOO_MANY = { late: 0.25, card: 0.5 };
/** The first pictures after a change wait for what they are drawn on. */
const SETTLES = 6;
const START = 1;
/** Seconds of smooth motion after which a finer step is tried again. */
const TRIES_S = 10;

/** Watches how long pictures take while something moves, and picks the step. */
export class Pace {
  /** Not the finest: a slow computer would begin with a stutter, a fast one gets there by itself. */
  private step = START;
  private late: boolean[] = [];
  private skip = SETTLES;
  private smooth = 0;
  /** The finest step that has not proved too slow, and how often each did: once may have been a room on its way. */
  private finest = 0;
  private failed: number[] = [];
  private steps: Fineness[] = LADDER;

  on(screen: number) { this.steps = ladderFor(screen); }

  private get at() { return Math.min(this.step, this.steps.length - 1); }

  get moving(): Fineness { return this.steps[this.at]; }

  get resting(): Fineness {
    return this.moving.bare ? { ratio: Math.min(PLAIN_REST, this.steps[0].ratio), bare: true } : this.steps[0];
  }

  /** dt: seconds between two pictures, both drawn as `moving` says. `card`: how long the graphics card took,
   *  where that is known. Pictures also come late because a room is on its way (`loading`), and
   *  a coarser picture would not help that. */
  saw(dt: number, card: number | null = null, loading = false) {
    if (dt >= HELD_UP_S || (card === null && loading)) return;
    if (this.skip) { this.skip -= 1; return; }
    this.late.push(card === null ? dt > LATE_S : card > CARD_MS);
    if (this.late.length > LOOKS) this.late.shift();
    if (this.late.length < LOOKS) return;
    const share = this.late.filter(Boolean).length / LOOKS;
    if (share >= (card === null ? TOO_MANY.late : TOO_MANY.card) && this.at < this.steps.length - 1) {
      this.failed[this.at] = (this.failed[this.at] ?? 0) + 1;
      if (this.failed[this.at] > 1) this.finest = Math.max(this.finest, this.at + 1);
      this.go(this.at + 1);
      return;
    }
    this.smooth = share > 0.05 ? 0 : this.smooth + dt;
    if (this.smooth > TRIES_S && this.at > this.finest) this.go(this.at - 1);
  }

  private go(step: number) {
    [this.step, this.late, this.skip, this.smooth] = [step, [], SETTLES, 0];
  }
}
