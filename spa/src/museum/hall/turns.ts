// Work that can wait a little, such as sending pictures to the graphics card, done in
// small steps between the frames. All of it shares one line: several models that come
// at the same time must not each take their part of the same frame.

const AT_ONCE_MS = 4;
const REST_MS = 12;
/** Steps in one turn that keep the graphics card busy, while nobody waits for them and somebody walks, and else. */
const HEAVY = { calm: 1, rush: 3 };
let heavy = HEAVY.rush;

/** Whether what is in the line is waited for, or nothing moves that it could hold up. */
export function rush(on: boolean) {
  heavy = on ? HEAVY.rush : HEAVY.calm;
  return on;
}

const line: { step: () => void; busy: boolean; done: () => void; failed: (error: unknown) => void }[] = [];
let going = false;

/** Whether anything waits for its turn. */
export const atWork = () => going;

async function go() {
  going = true;
  while (line.length) {
    // Not in an animation frame: this goes on in a hidden tab too.
    await new Promise((resolve) => { setTimeout(resolve, REST_MS); });
    const began = performance.now();
    for (let heavies = 0; heavies < heavy && line.length && performance.now() - began < AT_ONCE_MS;) {
      const { step, busy, done, failed } = line.shift()!;
      if (busy) heavies += 1;
      try {
        step();
        done();
      } catch (error) {
        failed(error);
      }
      // Whoever waited for this step puts the next one in the line first.
      await Promise.resolve().then(() => {}).then(() => {});
    }
  }
  going = false;
}

/** Does a step when it is its turn. `busy`: it is over at once here, but the graphics card is busy with it
 *  for longer, and too many of them in a turn stop the page. */
export const inLine = (step: () => void, busy = false) => new Promise<void>((done, failed) => {
  line.push({ step, busy, done, failed });
  if (!going) void go();
});
