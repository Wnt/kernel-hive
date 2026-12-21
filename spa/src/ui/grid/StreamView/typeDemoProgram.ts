import type { DemoProgram, GuestKeyboard, KeyChord, Launcher } from '../../../types';

// ---------------------------------------------------------------------------
//  typeDemoProgram — key a registry type-in listing into the live guest.
//
//  Delivery reuses the SAME path as the on-screen keyboard's paste:
//  StreamControlHandle.typeText(), i.e. per-character set1 scancodes (ASCII
//  only, which is all a BASIC listing needs — see three/guestQuirks.ts).
//
//  Two deliberate properties:
//   - ONE LINE PER CALL, with a pause between them, so the guest's editor gets
//     the listing a line at a time and it reads as a person typing — which is
//     the point of the exhibit. This is a PRESENTATION pace only: per-KEY timing
//     (minimum hold/gap so an emulator sampling its input ports once per emulated
//     frame actually observes each press) is streamhost's responsibility, in
//     streamhost/src/input.rs — never something to compensate for here.
//   - THE RUN COMMAND IS TYPED WITHOUT ITS NEWLINE. Starting the program is the
//     visitor's act, not ours; they press ENTER themselves.
//
//  Pure and injectable (handle/sleep/cancel) so it is unit-testable without a
//  live stream.
// ---------------------------------------------------------------------------

/** Pause between typed lines. Slow enough for an 8-bit editor, brisk enough to
 *  watch. */
export const DEMO_LINE_DELAY_MS = 260;

/**
 * Milliseconds a single character takes to REACH the guest.
 *
 * streamhost paces keys per station (SH_KEY_MIN_HOLD_MS + SH_KEY_MIN_GAP_MS) so an
 * emulator sampling its input ports once per emulated frame actually observes
 * every press -- on mpf2 that is 32 + 32, i.e. ~64 ms per character. typeText()
 * returns immediately and the station drains the burst at that rate, so a line
 * of 25 characters is still arriving ~1.6 s later. Waiting a FIXED time between
 * lines therefore submits faster than the guest can consume. That used to LOSE
 * characters (the daemon dropped a deep backlog -- seen as the first digit of a
 * line number going missing partway down a listing); since 2026-10-04 the
 * daemon delivers a burst of any length whole, so under-waiting only bunches
 * the lines up and lands DEMO_ENTER_DELAY_MS in the middle of a line still
 * arriving. Scale the wait by line length.
 *
 * This is only the DEFAULT. A station whose drain rate exceeds it declares its own
 * `demoProgram.perCharMs` in the registry (vic20 paces 80+80, so 170), and
 * `validate_demo_pacing` in scripts/stations-registry.py fails the build if the
 * value that applies is below that station's hold+gap.
 */
export const DEMO_PER_CHAR_MS = 70;

/** Extra settle after the ENTER that commits a line. An 8-bit BASIC tokenises
 *  the line it just received, and while it does its keyboard buffer can miss
 *  the next character — observed as the first digit of the following line
 *  number going missing. Longer than DEMO_LINE_DELAY_MS on purpose. */
export const DEMO_ENTER_DELAY_MS = 600;

/**
 * Rewrite a listing into the host keystrokes that produce it on this machine.
 *
 * typeText() maps ASCII to US set1 scancodes, so a character only survives where
 * the guest's matrix agrees with a US keyboard. The MPF-II puts '=' on Shift+O
 * and '-' on Shift+I -- a PC's own '=' and '-' keys are absent from its matrix,
 * so untranslated those characters simply VANISH -- and its shifted number row
 * is offset by one, landing every bracket a key over. The corruption reads like
 * dropped keystrokes, which sends you hunting a timing bug that is not there.
 *
 * `letterCase: 'upper-only'` is the other half: on such a machine the shifted
 * letter row is punctuation, so an upper-case letter must be sent UNSHIFTED.
 * Expressed as a flag rather than 26 charMap entries.
 *
 * Declared per station in the registry `keyboard` block; derive one with
 * scripts/dev/mame-keymap.py.
 */
export function applyKeyboard(text: string, kb?: GuestKeyboard): string {
  if (!kb) return text;
  let out = '';
  for (const ch of text) {
    const c = kb.letterCase === 'upper-only' && ch >= 'A' && ch <= 'Z' ? ch.toLowerCase() : ch;
    out += kb.charMap?.[c] ?? c;
  }
  return out;
}

export interface DemoTypist {
  typeText(text: string): void;
  /** One chord of set1 scancodes: pressed in order, released in reverse, back to
   *  back. The keyword transcoder's path (RShift, E-mode prefixes), which
   *  typeText's ASCII + Left Shift cannot express. */
  typeChord?(chord: KeyChord): void;
}

const wait = (ms: number) => new Promise<void>((r) => setTimeout(r, ms));

/** How fast a listing goes in. Every number is per-station data (registry
 *  `demoProgram` / `typeIn`), validated against the daemon's drain rate by
 *  scripts/stations_registry/validate_typein.py — never a constant buried in a
 *  component. */
export interface TypingPace {
  /** Wait after each character (one character per typeText call), or after
   *  each chord on the chord path. */
  readonly perCharMs: number;
  /** Pause after a line's last character, before its ENTER. */
  readonly lineDelayMs: number;
  /** Settle after the ENTER of line `index` while BASIC tokenises it. */
  readonly enterDelayMs: (index: number) => number;
  /** A machine that drops keys while its screen scrolls: after every
   *  `cols`-th typed character of a line (the screen width), wait `ms` more
   *  before the next one. Not after a line's last character (the line delay
   *  and ENTER settle follow). Absent = no pause. */
  readonly wrapPause?: WrapPause;
}

/** Registry `typeIn.wrapPause`: the screen width and the extra wait per wrap. */
interface WrapPause {
  readonly cols: number;
  readonly ms: number;
  /** Columns the prompt takes on a line's first row (Applesoft's `>` is 1), so
   *  the first wrap comes `promptCols` characters sooner. Default 0. */
  readonly promptCols?: number;
}

/** Where a run stands: line k of N (1-based once started), characters keyed. */
export interface TypingProgress {
  readonly line: number;
  readonly lines: number;
  readonly chars: number;
  readonly totalChars: number;
}

/**
 * Key `lines` into the guest, one character per call, each line committed by
 * its own ENTER. The engine under both the demo listing and the type-in editor.
 *
 * `prepare` rewrites a line into the keystrokes that produce it on this machine
 * (the case rule, then the station keyboard) — the progress counts the
 * VISITOR's characters, so it never disagrees with what the editor shows.
 * `chords`, when given, replaces `prepare`: the line becomes key chords (the
 * keyword transcoder) sent one per typeChord call, the per-character wait after
 * each, so every edge of a chord -- its modifier releases included -- is
 * applied before the next chord's first press.
 * `cancelled` is polled before every key: once it is true no further key edge
 * leaves this function, which is what makes a Stop button honest.
 */
export async function typeLines({
  lines, handle, pace, prepare = (line) => line, chords, sleep = wait, cancelled = () => false, onProgress,
}: {
  lines: readonly string[];
  handle: DemoTypist;
  pace: TypingPace;
  prepare?: (line: string) => string;
  chords?: (line: string) => readonly KeyChord[];
  sleep?: (ms: number) => Promise<void>;
  cancelled?: () => boolean;
  onProgress?: (progress: TypingProgress) => void;
}): Promise<boolean> {
  const totalChars = lines.reduce((n, line) => n + line.length, 0);
  let chars = 0;
  for (const [index, line] of lines.entries()) {
    if (cancelled()) return false;
    const report = () => onProgress?.({ line: index + 1, lines: lines.length, chars, totalChars });
    report();
    // An EMPTY line is a bare ENTER: nothing to type, so no per-line pace
    // either -- the ENTER below is the whole line. bootOS's `enter` command
    // reads hex lines until it gets one, and the registry validator admits
    // exactly '' for it (never whitespace, which would type as nothing but
    // read as content).
    if (line.length > 0) {
      const start = chars;
      const typed = chords
        ? await typeChords(chords(line), handle, pace.perCharMs, sleep, cancelled, (done, of) => {
          // Progress stays in the VISITOR's characters: a share of this line.
          chars = start + Math.round((line.length * done) / Math.max(1, of));
          report();
        })
        : await typePaced(prepare(line), handle, pace.perCharMs, sleep, cancelled, (n) => {
          chars += n;
          report();
        }, pace.wrapPause);
      if (!typed) return false;
      chars = start + line.length;
      // The line has reached the guest chunk by chunk; the inter-line pace is
      // what is left.
      await sleep(pace.lineDelayMs);
      if (cancelled()) return false;
    }
    // ENTER commits the line; give the guest time to tokenise it before the
    // next character arrives.
    handle.typeText('\n');
    await sleep(pace.enterDelayMs(index));
  }
  return !cancelled();
}

/** `chords`: a keyword-entry machine's transcoder (ui/typein/keywordEntry.ts).
 *  The listing is then plain ASCII BASIC and goes in as key chords, the run
 *  command too. */
export async function typeDemoProgram({
  program,
  handle,
  keyboard,
  chords,
  delayMs = DEMO_LINE_DELAY_MS,
  perCharMs = DEMO_PER_CHAR_MS,
  enterDelayMs,
  sleep = wait,
  cancelled = () => false,
}: {
  program: DemoProgram;
  handle: DemoTypist;
  keyboard?: GuestKeyboard;
  chords?: (line: string) => readonly KeyChord[];
  delayMs?: number;
  perCharMs?: number;
  enterDelayMs?: number;
  sleep?: (ms: number) => Promise<void>;
  cancelled?: () => boolean;
}): Promise<boolean> {
  // The station's own drain rate wins over the fleet default; an explicit caller
  // argument (tests) still wins over both.
  const charMs = perCharMs === DEMO_PER_CHAR_MS ? (program.perCharMs ?? perCharMs) : perCharMs;
  const configured = program.enterDelayMs;
  const pace: TypingPace = {
    perCharMs: charMs,
    lineDelayMs: delayMs,
    enterDelayMs: (index) =>
      enterDelayMs ?? (typeof configured === 'number' ? configured : configured?.[index]) ?? DEMO_ENTER_DELAY_MS,
  };
  const prepare = (line: string) => applyKeyboard(line, keyboard);
  if (!(await typeLines({ lines: program.lines, handle, pace, prepare, chords, sleep, cancelled }))) return false;
  // No newline: the visitor supplies it.
  if (chords) return typeChords(chords(program.runCommand), handle, charMs, sleep, cancelled, () => {});
  return typePaced(prepare(program.runCommand), handle, charMs, sleep, cancelled);
}

/** Wait after each of a launcher's opening chords: a Start menu, then a Run
 *  dialog, has to be on screen and focused before the next key means anything. */
export const LAUNCHER_KEY_DELAY_MS = 900;

/**
 * Start a program in the guest the way a visitor at its keyboard would: the
 * chords that open the guest's own command box, the command one character at a
 * time, then ENTER. Unlike a listing's run command the ENTER is ours: the row
 * says what it starts, and a Run dialog left waiting explains nothing.
 */
export async function typeLauncher({
  launcher, handle, sleep = wait, cancelled = () => false,
}: {
  launcher: Launcher;
  handle: DemoTypist;
  sleep?: (ms: number) => Promise<void>;
  cancelled?: () => boolean;
}): Promise<boolean> {
  const keyMs = launcher.keyDelayMs ?? LAUNCHER_KEY_DELAY_MS;
  if (!(await typeChords(launcher.chords, handle, keyMs, sleep, cancelled, () => {}))) return false;
  const charMs = launcher.perCharMs ?? DEMO_PER_CHAR_MS;
  if (!(await typePaced(launcher.command, handle, charMs, sleep, cancelled))) return false;
  await sleep(DEMO_LINE_DELAY_MS);
  if (cancelled()) return false;
  handle.typeText('\n');
  return true;
}

/**
 * Characters a single typeText() call may carry: ONE.
 *
 * Measured on samcoupe with the daemon's mamesock wire trace (2026-09-08): an
 * 8-character call reaches the MAME ctlsock module as sixteen-plus edges
 * written back to back, and the module's hold/gap pacing is per FIELD, so
 * different keys go down in the same emulated frame -- up to an 8-key chord --
 * and a ROM that scans its own matrix keeps one of them. Exclusive-scan mode
 * (MAME_CTL_KEY_EXCL) serialises ordinary keys but exempts Shift, so a shifted
 * character can still overlap the unshifted one before it. One character per
 * call, with the station's per-character wait between calls, leaves every
 * edge -- Shift's release included -- applied before the next press.
 */
export const DEMO_CHUNK_CHARS = 1;

async function typePaced(
  text: string,
  handle: DemoTypist,
  charMs: number,
  sleep: (ms: number) => Promise<void>,
  cancelled: () => boolean,
  onTyped?: (n: number) => void,
  wrapPause?: WrapPause,
): Promise<boolean> {
  for (let i = 0; i < text.length; i += DEMO_CHUNK_CHARS) {
    if (cancelled()) return false;
    const chunk = text.slice(i, i + DEMO_CHUNK_CHARS);
    handle.typeText(chunk);
    onTyped?.(chunk.length);
    const end = i + chunk.length;
    // The cursor has just wrapped onto the next row: the machine scrolls and
    // drops keys that arrive meanwhile.
    const wraps = wrapPause && end < text.length && (end + (wrapPause.promptCols ?? 0)) % wrapPause.cols === 0;
    await sleep(chunk.length * charMs + (wraps ? wrapPause.ms : 0));
  }
  return true;
}

async function typeChords(
  chords: readonly KeyChord[],
  handle: DemoTypist,
  chordMs: number,
  sleep: (ms: number) => Promise<void>,
  cancelled: () => boolean,
  onTyped: (done: number, of: number) => void,
): Promise<boolean> {
  if (!handle.typeChord) throw new Error('this stream cannot send key chords');
  for (const [index, chord] of chords.entries()) {
    if (cancelled()) return false;
    handle.typeChord(chord);
    onTyped(index + 1, chords.length);
    await sleep(chordMs);
  }
  return true;
}
