// The music of a machine, heard in the whole room: the MT-32's beside the Atari ST.
import { bindingFromManifest } from '../../three/archetypeRegistry';
import { StreamClient } from '../../three/streamClient';
import { onLamps } from '../../three/streamClient/lamps';
import { streamhostSignalFor } from '../../three/streamSignal';
import { usesWebRtcFallback } from '../../three/streamTransportSelect';
import type { RuntimeVMManifestEntry } from '../../types';
import { BLOCK } from './display';
import { closeFrame } from './liveStream';

/** Heard as loud as at the machine up to so many metres from it, and half as loud at twice that. */
const NEAR_M = 1.2;
/** Standing beside it is not sitting at it. */
const LOUDEST = 0.8;
const PLACE_MS = 100;
/** After a station was restarted, or when it could not be had. */
const [AGAIN_MS, SELDOM_MS] = [1000, 60_000];

/** How a sound is heard whose place is `far` away in metres, and `right` of where one looks (-1 to 1). */
export const heardFrom = ({ far, right }: { far: number; right: number }) => (
  { level: LOUDEST * Math.min(1, NEAR_M / Math.max(far, NEAR_M)), side: 0.8 * right });

type Whereabouts = () => { far: number; right: number } | null;

/**
 * The sound of a station from where `place` says it stands; null is silence. A session of its own beside the one for the picture, so that the music goes on when one gets
 * up. Its pictures are thrown away. Returns the function that ends it.
 */
export function listenToStation(vm: RuntimeVMManifestEntry, place: Whereabouts): () => void {
  const binding = bindingFromManifest(vm);
  if (binding?.transport !== 'streamhost') return () => {};
  let client: StreamClient | null = null;
  let again = 0;
  let wait = AGAIN_MS;
  let stopped = false;
  let gesture = navigator.userActivation?.hasBeenActive ?? false;
  const put = () => {
    const at = place();
    const { level, side } = at ? heardFrom(at) : { level: 0, side: 0 };
    client?.audioPlayer.place(level, side);
  };
  const open = () => {
    if (stopped || usesWebRtcFallback()) return;
    let over = false;
    const one = new StreamClient({
      signalEndpoint: `${streamhostSignalFor(binding)}?watch=1`,
      aside: true,
      onVideoFrame: closeFrame,
      onState: (connected) => {
        if (connected) wait = AGAIN_MS;
        else end();
      },
    });
    const end = () => {
      if (over) return;
      over = true;
      one.dispose();
      if (client === one) client = null;
      if (stopped) return;
      again = window.setTimeout(open, wait);
      wait = Math.min(SELDOM_MS, wait * 2);
    };
    client = one;
    put();
    if (gesture) one.setAudioEnabled(true);
    one.connect().catch(end);
  };
  // Browsers start sound only once something was pressed, and Safari only while it is.
  const pressed = () => {
    gesture = true;
    client?.setAudioEnabled(true);
  };
  const presses = ['pointerdown', 'pointerup', 'keydown'] as const;
  presses.forEach((press) => window.addEventListener(press, pressed, { capture: true, passive: true }));
  const placing = window.setInterval(put, PLACE_MS);
  const stop = () => {
    if (stopped) return;
    stopped = true;
    window.clearTimeout(again);
    window.clearInterval(placing);
    presses.forEach((press) => window.removeEventListener(press, pressed, { capture: true }));
    window.removeEventListener('pagehide', stop);
    client?.dispose();
    client = null;
  };
  window.addEventListener('pagehide', stop);
  open();
  return stop;
}

/** The server is asked so often whether there is music, and it is over once there was none for so long. */
const [ASK_MS, OVER_MS] = [4000, 20_000];
/** Answers that will not change while one is in the room. */
const NEVER = [401, 403, 404, 423];

/**
 * Listens to a station while its synthesizer plays, and only then: a session keeps the machine awake, and
 * that takes most of a processor core. The server knows it without waking anybody; and where the page has a
 * session with the station already, the synthesizer's display tells at once, so that whoever
 * plays has this one ready before they get up. Returns the function that ends it.
 */
export function hearMusic(vm: RuntimeVMManifestEntry, place: Whereabouts): () => void {
  let end: (() => void) | null = null;
  let last = 0;
  let timer = 0;
  const ending = new AbortController();
  const music = () => {
    if (ending.signal.aborted) return;
    last = performance.now();
    end ??= listenToStation(vm, place);
  };
  const deaf = onLamps(streamhostSignalFor(bindingFromManifest(vm)), ({ text }) => { if (text?.includes(BLOCK)) music(); });
  let asks = true;
  const ask = async () => {
    const answer = await fetch(`/sounding/${vm.id}`, { credentials: 'same-origin', cache: 'no-store', signal: ending.signal });
    if (NEVER.includes(answer.status)) asks = false;
    else if (answer.ok && (await answer.json() as { sounding: boolean }).sounding) music();
  };
  const round = async () => {
    if (asks) await ask().catch(() => { /* offline for a moment, or the room was left */ });
    if (ending.signal.aborted) return;
    if (end && performance.now() - last > OVER_MS) {
      end();
      end = null;
    }
    timer = window.setTimeout(() => void round(), ASK_MS);
  };
  void round();
  return () => {
    ending.abort();
    window.clearTimeout(timer);
    deaf();
    end?.();
    end = null;
  };
}
