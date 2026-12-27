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

export function closeFrame(frame: VideoFrame | null) {
  try {
    frame?.close();
  } catch {
    // Already closed by a racing decoder teardown.
  }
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
