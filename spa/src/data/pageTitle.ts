import { MUSEUM_NAME } from '../config';

/** The same titles as scripts/serve/search_pages.py gives a page when it is opened. */
const TITLES = new Map([
  ['/', `${MUSEUM_NAME}, a computer museum in your browser`],
  ['/grid', `All machines · ${MUSEUM_NAME}`],
  ['/about', `About the museum · ${MUSEUM_NAME}`],
]);

export function pageTitle(pathname: string, machines: readonly { id: string; displayName: string; year: number | string }[]): string {
  const machine = machines.find(({ id }) => pathname === `/os/${id}`);
  if (!machine) return TITLES.get(pathname) ?? MUSEUM_NAME;
  return `${machine.displayName}${machine.year ? ` (${machine.year})` : ''} · ${MUSEUM_NAME}`;
}
