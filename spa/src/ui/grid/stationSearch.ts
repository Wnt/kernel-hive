// ============================================================================
//  STATION SEARCH — one matcher for every "find a machine" field: the hall's
//  list, the 2D grid's filter and the admin's list of machines
//  ---------------------------------------------------------------------------
//  1. TERMS, not strings. Text becomes runs of letters and runs of digits, cut
//     also where a name changes case: "Windows 3.11" -> windows,3,11 and
//     "FreeBSD" -> free,bsd. A term is matched from its start, so `bsd` finds
//     FreeBSD, but `in` does not find Windows.
//  2. A TYPED WORD MAY COVER SEVERAL TERMS IN A ROW, a piece from the start of
//     each: `win2` is win|2 in "Windows 2000", `redhat` is red|hat, `win311`
//     is win|3|11. It has to be one run in ONE field. Taken apart and looked
//     up freely, `c64` would find anything with a c-word and 64 KB of memory.
//  3. AND across the typed words, OR inside one word's aliases. An alias
//     (searchAliases.ts) ADDS to what the word finds by itself, and it already
//     counts while it is being typed. Between them these make the list shrink
//     as one types: `win2k` finds nothing that `win2` did not.
//  4. EVERYTHING THAT MATCHES IS SHOWN, best first (rankOf). A good match never
//     hides the others: the hall used to stop at machines with the word in
//     their name, so `solaris` found one machine of seven.
//  5. A BARE NUMBER is a version or a year, so it is looked up only where those
//     live. Otherwise `3` also finds the 3.5 MHz Z80 in an `arch` string. From
//     four digits on it may also be a processor (`6502`, `68000`), in full.
//
//  The searchable text comes from the registry-derived manifest fields only.
//  Two free-prose fields are deliberately left out: `notes` is the operator's
//  technical note and made half the fleet answer to `linux`; `blurb` is curator
//  prose thick with cross-references, and made `windows 2000` match Windows XP.
// ============================================================================

import { SEARCH_ALIASES } from './searchAliases';

/** The manifest fields a station is searched by. Structural on purpose: the app
 *  passes EnrichedVM, the unit tests pass rendered manifest rows. */
export interface SearchableStation {
  id: string;
  displayName: string;
  year: number | string;
  lineage: string;
  arch: string;
  eraLabel?: string;
  periodBrowser?: string;
  eraSoftware?: readonly string[];
  iconicApps?: readonly string[];
  /** The computer it stands on in the hall, where that is known. */
  hardware?: string;
}

interface Term {
  readonly text: string;
  /** Joined to the one before by a point, as the 11 of 3.11 is. */
  readonly pointed: boolean;
}

/** One text of a station, and how much finding a word in it says. */
interface Field {
  readonly terms: readonly Term[];
  /** The station itself: its name, then what it runs. Then its family, then its insides. */
  readonly rank: number;
  readonly kind: 'title' | 'id' | 'name' | 'lineage' | 'inside';
}
export type StationTerms = readonly Field[];

/** What was typed between two punctuation marks. Each begins a term of its own. */
type Phrase = readonly string[];
/** `floor` is the best it can count for. What an alias stands for has to be there in whole words. */
interface Choice { readonly phrase: Phrase; readonly floor: number; readonly alias?: boolean }
/** Any choice may match — one typed word, or whatever it is an alias for. */
type Chunk = readonly Choice[];
/** Every chunk must match. An empty query is an empty list: everything matches. */
export type StationQuery = readonly Chunk[];

const TITLE = 0;
const NAME = 1;
const RUNS = 2;
const LINEAGE = 3;
const INSIDE = 4;

const DIGITS = /^\p{Nd}+$/u;
const plain = (text: string) => text.normalize('NFKD').replace(/[\u0300-\u036f]/g, '');

function termsOf(text: string): Term[] {
  const cut = plain(text).replace(/(\p{Ll})(?=\p{Lu})/gu, '$1 ');
  return [...cut.matchAll(/\p{L}+|\p{Nd}+/gu)].map((found) => ({
    text: found[0].toLowerCase(),
    pointed: /\p{Nd}\.$/u.test(cut.slice(0, found.index)),
  }));
}

/** Lowercase runs of letters / runs of digits. "Windows 3.11" -> windows,3,11. */
export const terms = (text: string): string[] => termsOf(text).map((term) => term.text);

/** How a typed word is looked up in SEARCH_ALIASES: folded, alphanumerics only. */
export function aliasKey(word: string): string {
  return plain(word).toLowerCase().replace(/[^\p{L}\p{Nd}]+/gu, '');
}

const ALIASES = Object.entries(SEARCH_ALIASES);

/** The texts a station is found by. */
export function stationTerms(vm: SearchableStation): StationTerms {
  const field = (rank: number, kind: Field['kind']) => (text: string): Field => ({ terms: termsOf(text), rank, kind });
  return [
    field(TITLE, 'title')(vm.displayName),
    // Nobody sees the id, so a piece of it must not lift a station over the names.
    field(RUNS, 'id')(vm.id),
    field(NAME, 'name')(vm.hardware ?? ''),
    ...[String(vm.year), vm.eraLabel ?? ''].map(field(RUNS, 'name')),
    field(LINEAGE, 'lineage')(vm.lineage),
    ...[vm.arch, vm.periodBrowser ?? '', ...vm.eraSoftware ?? [], ...vm.iconicApps ?? []].map(field(INSIDE, 'inside')),
  ].filter((one) => one.terms.length);
}

const phraseOf = (text: string): Phrase => plain(text).toLowerCase().match(/[\p{L}\p{Nd}]+/gu) ?? [];

/** Parse what was typed into chunks of alternative phrases. */
export function parseQuery(query: string): StationQuery {
  return query.split(/\s+/).map((word) => {
    const key = aliasKey(word);
    // One letter begins too many of them.
    const meant = ALIASES.filter(([alias]) => alias === key || (key.length > 1 && alias.startsWith(key)));
    return [
      { phrase: phraseOf(word), floor: 0 },
      ...meant.flatMap(([alias, phrases]) => phrases.map((text) => (
        // One that is still being typed is a guess.
        { phrase: phraseOf(text), floor: alias === key ? NAME : LINEAGE, alias: true }))),
    ].filter(({ phrase }) => phrase.length);
  }).filter((chunk) => chunk.length);
}

/** A run of terms the phrase lies in. */
interface Run { readonly at: number; readonly end: number; /** Every term is there to its end. */ readonly whole: boolean }

function runFrom({ terms: all, kind }: Field, at: number, phrase: Phrase): Run | null {
  const named = kind !== 'lineage' && kind !== 'inside';
  const step = (term: number, part: number, from: number, whole: boolean): Run | null => {
    const typed = phrase[part].slice(from);
    const { text = '', pointed = false } = all[term] ?? {};
    // Digits typed straight after digits are one version, "311" for 3.11, or nothing.
    if (from && DIGITS.test(phrase[part][from - 1]) && DIGITS.test(text) && !pointed) return null;
    let same = 0;
    while (same < typed.length && typed[same] === text[same]) same += 1;
    // Half the texts have a "machine" in them, which is not what "mac" is typed for.
    if (same < 4 && /^machines?$/.test(text)) return null;
    // The longest piece first, then shorter ones: "macos" is mac|os in "Mac OS".
    for (let taken = same; taken > 0; taken -= 1) {
      const full = taken === text.length;
      if (taken === typed.length) {
        if (part + 1 === phrase.length) return { at, end: term + 1, whole: whole && full };
        const rest = step(term + 1, part + 1, 0, whole && full);
        if (rest) return rest;
      } else if (full || (!DIGITS.test(text) && (taken > 2 || (named && DIGITS.test(typed[taken]))))) {
        // A word may be cut short before the next: "win" of Windows, or the "c" of "c64".
        const rest = step(term + 1, part, from + taken, whole && full);
        if (rest) return rest;
      }
    }
    return null;
  };
  return step(at, 0, 0, true);
}

function rankIn(field: Field, { phrase, alias }: Choice): number | null {
  const number = phrase.length === 1 && DIGITS.test(phrase[0]);
  if (number && field.kind === 'inside') {
    return phrase[0].length > 3 && field.terms.some(({ text }) => text === phrase[0]) ? field.rank : null;
  }
  const last = field.terms.length;
  const runs = field.terms.flatMap((_, at) => runFrom(field, at, phrase) ?? []).filter(({ whole }) => whole || !alias);
  if (!runs.length) return null;
  // The start of a name before its middle, then whole words before their beginnings, and
  // last a match that reaches the end: "Windows 2000" before "Windows 2000 for Alpha".
  if (field.kind === 'title') {
    return Math.min(...runs.map(({ at, end, whole }) => (at ? 0.5 : 0) + (whole ? 0 : 0.25) + (end === last ? 0 : 0.1)));
  }
  if (field.kind === 'id' && runs.some(({ at, end, whole }) => !at && whole && end === last)) return TITLE;
  return field.rank;
}

function best(station: StationTerms, choice: Choice): number {
  const rank = Math.min(...station.map((field) => rankIn(field, choice) ?? Infinity));
  return rank < NAME ? choice.floor + rank : Math.max(choice.floor, rank);
}

/** How well a station answers the query, 0 the best, or null when it does not. */
export function rankOf(station: StationTerms, query: StationQuery): number | null {
  const each = query.map((chunk) => Math.min(...chunk.map((choice) => best(station, choice))));
  const worst = Math.max(0, ...each);
  if (worst === Infinity) return null;
  if (query.length < 2) return worst;
  // Words that stand together in the name, "os 2" in "OS/2", before the same words apart.
  const together = best(station, { phrase: query.flatMap(([typed]) => typed.phrase), floor: 0 });
  return Math.min(together, Math.max(worst, NAME));
}

/** Does this station answer the query? */
export const matchesQuery = (station: StationTerms, query: StationQuery): boolean => rankOf(station, query) !== null;
