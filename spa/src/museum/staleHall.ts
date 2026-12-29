import { version } from './hall/release.json';

/** Which hall this tab has reloaded for already. */
const KEY = 'kernel-hive.hall.renewed';

/** A page that stood open while the museum was published can ask for a hall that is gone from the server;
 *  a new page asks for the one that is there. Once for each hall: if the new page lacks it too, the
 *  hall really is missing and false says so, as it does where nothing can be remembered. */
export function renewPage(reload = () => window.location.reload()): boolean {
  try {
    if (sessionStorage.getItem(KEY) === version) return false;
    sessionStorage.setItem(KEY, version);
  } catch {
    return false;
  }
  reload();
  return true;
}
