import { version } from './hall/release.json';
import type { HallGone } from './patiently';

/** Which hall this tab has reloaded for already. */
const KEY = 'kernel-hive.hall.renewed';

/** The error log hears which file it was: a fetch that finds nothing is no error of the page's own. */
export function reportGone(gone: HallGone) {
  const page = window as { __kernelHiveReportError?: (input: { event: string; message: string; source: string }) => void };
  page.__kernelHiveReportError?.({ event: 'client-error', message: 'Did not load: hall', source: gone.message });
}

/** A page that stood open while the museum was published can ask for a hall that is gone from the server;
 *  a new page asks for the one that is there. Once for each hall: if the new page lacks it too, the
 *  hall really is missing and false says so, as it does where nothing can be remembered.
 *  `room`: the stop at which the visitor goes on, if not the one in the address. */
export function renewPage(gone: HallGone, room?: string, reload = () => window.location.reload()): boolean {
  reportGone(gone);
  try {
    if (sessionStorage.getItem(KEY) === version) return false;
    sessionStorage.setItem(KEY, version);
  } catch {
    return false;
  }
  if (room) {
    const here = new URL(window.location.href);
    here.searchParams.set('at', room);
    window.history.replaceState(window.history.state, '', here);
  }
  reload();
  return true;
}
