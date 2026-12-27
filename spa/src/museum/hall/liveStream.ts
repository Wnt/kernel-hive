import { LinearFilter, SRGBColorSpace, VideoFrameTexture } from 'three';
import { bindingFromManifest } from '../../three/archetypeRegistry';
import { StreamClient } from '../../three/streamClient';
import { NO_DECODE } from '../../three/streamClient/closeReason';
import { onLamps, type LampWords } from '../../three/streamClient/lamps';
import { streamhostSignalFor } from '../../three/streamSignal';
import { usesWebRtcFallback } from '../../three/streamTransportSelect';
import { transportRoute } from '../../three/transportRoute';
import type { RuntimeVMManifestEntry } from '../../types';

const FIRST_FRAME_MS = 15000;

function closeFrame(frame: VideoFrame | null) {
  try {
    frame?.close();
  } catch {
    // Already closed by a racing decoder teardown.
  }
}

/** Heard as loud as at the machine up to so many metres from it, and half as loud at twice that. */
const NEAR_M = 1.2;
/** Standing beside it is not sitting at it. */
const LOUDEST = 0.8;
const PLACE_MS = 100;
/** After a station was restarted, or when it could not be had. */
const [AGAIN_MS, SELDOM_MS] = [4000, 60_000];

/** How a sound is heard whose place is `far` away in metres, and `right` of where one looks (-1 to 1). */
export const heardFrom = ({ far, right }: { far: number; right: number }) => (
  { level: LOUDEST * Math.min(1, NEAR_M / Math.max(far, NEAR_M)), side: 0.8 * right });

/**
 * The sound of a station, for as long as one is in its room, from where `place` says it stands; null
 * is silence. A session of its own beside the one for the picture, so that the music goes on when one gets
 * up. Its pictures are thrown away. Returns the function that ends it.
 */
export function listenToStation(vm: RuntimeVMManifestEntry, place: () => { far: number; right: number } | null): () => void {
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

/** On some stations QEMU runs the Linux that runs the machine's emulator: its drives are not the machine's. */
export const heard = ({ emulatorFamily }: Pick<RuntimeVMManifestEntry, 'emulatorFamily'>, words: LampWords) => (
  words.by === 'qemu' && emulatorFamily !== 'QEMU' ? null : words);

/**
 * A view-only, single-attempt stream of one station onto a texture. StreamClient
 * keeps signaling, WebTransport, WebCodecs and ABR; this only hands its newest
 * frame on. Returns the function that ends it.
 */
export function watchStation(
  vm: RuntimeVMManifestEntry,
  { onPicture, onFrame, onWords }: {
    onPicture: (texture: VideoFrameTexture | null) => void;
    onFrame: () => void;
    /** The lamps of the machine; null when nobody tells of them any more. */
    onWords: (words: LampWords | null) => void;
  },
): () => void {
  const binding = bindingFromManifest(vm);
  // Decoded frames need the primary path; a fallback-only browser keeps the poster.
  if (binding?.transport !== 'streamhost' || usesWebRtcFallback()) return () => {};
  const texture = new VideoFrameTexture();
  texture.colorSpace = SRGBColorSpace;
  texture.minFilter = LinearFilter;
  texture.magFilter = LinearFilter;
  texture.generateMipmaps = false;
  texture.flipY = false; // the models' uvs start at the top left
  let shown: VideoFrame | null = null;
  let stopped = false;
  const stop = () => {
    if (stopped) return;
    stopped = true;
    window.clearTimeout(timer);
    window.removeEventListener('pagehide', stop);
    document.removeEventListener('visibilitychange', hide);
    onPicture(null);
    deaf();
    onWords(null);
    client.dispose();
    closeFrame(shown);
    texture.dispose();
  };
  const deaf = onLamps(streamhostSignalFor(binding), (words) => onWords(heard(vm, words)));
  const hide = () => { if (document.visibilityState === 'hidden') stop(); };
  const client = new StreamClient({
    // Only looks: takes nobody's turn, and wakes nothing when the host is full.
    signalEndpoint: `${streamhostSignalFor(binding)}?watch=1`,
    onVideoFrame: (frame) => {
      if (stopped) { closeFrame(frame); return; }
      const first = !shown;
      const last = shown;
      shown = frame;
      texture.setFrame(frame);
      closeFrame(last);
      if (first) { window.clearTimeout(timer); onPicture(texture); }
      onFrame();
    },
    onState: (connected, why) => {
      if (connected || stopped) return;
      // A decoder that refuses this video refuses every one: sitting down then starts on the other path.
      if (why.startsWith(NO_DECODE)) transportRoute.lost({ why, restore: false, visible: true, online: true });
      stop();
    },
  });
  const timer = window.setTimeout(stop, FIRST_FRAME_MS);
  window.addEventListener('pagehide', stop);
  document.addEventListener('visibilitychange', hide);
  client.connect().catch(stop);
  return stop;
}
