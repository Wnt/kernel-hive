/** Stations whose place another one took. Links to them were shared, printed and
 *  written into the release notes, so their addresses lead to the successor. */
const MOVED = new Map([
  ['irix', 'indyr4400'], // the same Indy and IRIX in a slower emulator
]);

/** The station that answers for this id now: mostly the station itself. */
export const nowAt = (id: string): string => MOVED.get(id) ?? id;
