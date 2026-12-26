import type { Steps } from './visitorsApi';

// What the server calls things (scripts/serve/deeds.py), in words.

export const STEPS: ReadonlyArray<{ key: keyof Steps; label: string; means: string }> = [
  { key: 'arrived', label: 'Arrived', means: 'opened any page of the museum' },
  { key: 'hall', label: 'Entered the hall', means: 'the 3D hall was drawn for them' },
  { key: 'explored', label: 'Explored it', means: 'stood at a machine, read a card or guide, took a machine apart, or sat down' },
  { key: 'opened', label: 'Opened a machine', means: 'in the hall or on its own page' },
  { key: 'used', label: 'Used it', means: 'at least one click or key press on it' },
  { key: 'beyond', label: 'Went further', means: 'printed, faxed, browsed the old web or chatted from a machine' },
];

/** [what a table calls it, what one line of a visit says, what is counted] */
const DEEDS: Record<string, [title: string, line: string, unit: string]> = {
  page: ['Opened a page', 'Opened the page', 'pages'],
  metres: ['Walked in the hall', 'Walked', 'm'],
  room: ['Entered a room', 'Entered the room', 'times'],
  look: ['Stood at a machine', 'Stood at', 'times'],
  card: ['Read a card', 'Read the card of', 'cards'],
  guide: ['Took a paper guide', 'Took the paper guide of', 'guides'],
  apart: ['Took a machine apart', 'Took apart', 'times'],
  part: ['Touched a part', 'Touched parts of', 'parts'],
  sit: ['Sat down in the hall', 'Sat down at', 'times'],
  find: ['Opened the list of machines', 'Opened the list of machines', 'times'],
  at: ['Opened a machine', 'Came to', 'times'],
  input: ['Used a machine', 'Used', 'clicks and keys'],
  reset: ['Reset a machine', 'Reset', 'times'],
  print: ['Printed', 'Printed from', 'prints'],
  sheet: ['Pages printed', 'Pages came out, sent from', 'pages'],
  fax: ['Dialled a fax', 'Dialled a fax from', 'calls'],
  faxed: ['Fax pages that arrived', 'A fax page arrived, sent from', 'pages'],
  web: ['Browsed the old web', 'Opened a page of the old web on', 'pages'],
  chat: ['Wrote to HiveBot', 'Wrote to HiveBot from', 'messages'],
};
export const deedTitle = (what: string) => DEEDS[what]?.[0] ?? what;
export const deedLine = (what: string) => DEEDS[what]?.[1] ?? what;
export const deedUnit = (what: string) => DEEDS[what]?.[2] ?? 'times';

const PLACES: Record<string, string> = {
  hall: '3D hall', grid: '2D grid', fleet: 'Fleet table', about: 'About', other: 'Another page', machine: 'A machine',
  look: 'Stood at a machine', card: 'Card', guide: 'Paper guide', apart: 'Took apart', find: 'List of machines',
  print: 'Print', fax: 'Fax', web: 'Old web', chat: 'HiveBot',
};
export const placeName = (place: string) => PLACES[place] ?? place;

/** The name of what a deed was done at: a machine's, a page's address, or a room. */
export function ofName(what: string, of: string, stationName: (id: string) => string): string {
  if (what === 'page') return of;
  if (what === 'room') {
    const words = of.replace(/(\d{4})-(\d{4})/, '$1–$2').replace(/-/g, ' ');
    return words.charAt(0).toUpperCase() + words.slice(1);
  }
  return stationName(of);
}
