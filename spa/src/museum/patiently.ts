// Without three.js, as a worker asks for files too (ibm7094/batch.worker.ts).

/** What the hall is made of is not on this server: no time mends that. */
export class HallMissing extends Error {}
/** The server does not have the hall this page was made for. */
export class HallGone extends HallMissing {}

/** One line that drops among some hundred files is no reason to close the museum. */
export async function patiently<T>(fetchIt: () => Promise<T>, waits = [400, 1500, 4000]): Promise<T> {
  try {
    return await fetchIt();
  } catch (error) {
    const [wait, ...rest] = waits;
    if (wait === undefined || error instanceof HallMissing || (error as Error).name === 'AbortError') throw error;
    await new Promise((resolve) => { setTimeout(resolve, wait); });
    return patiently(fetchIt, rest);
  }
}
