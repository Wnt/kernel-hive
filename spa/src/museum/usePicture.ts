import { useEffect } from 'react';
import type { useLiveStream } from '../three/useLiveStream';
import type { Hall } from './hall/engine';

type Session = Pick<ReturnType<typeof useLiveStream>, 'stream' | 'registerPaintCanvas' | 'frameEpoch'>;

/** Runs a stream's picture on the glass of the machine in use. The session paints
 *  each decoded frame on the canvas, and the hall sends the newest one to the
 *  glass. A browser without WebCodecs or WebTransport gets a stream instead, whose
 *  video lies on the glass itself. */
export function usePicture(hall: Hall, glass: HTMLCanvasElement, { stream, registerPaintCanvas, frameEpoch }: Session) {
  useEffect(() => {
    registerPaintCanvas?.(glass);
    return () => registerPaintCanvas?.(null);
  }, [glass, registerPaintCanvas]);
  useEffect(() => {
    let video: HTMLVideoElement | null = null;
    if (stream) {
      video = document.createElement('video');
      Object.assign(video, { muted: true, playsInline: true, srcObject: stream });
      video.play().catch((error: unknown) => console.warn('[museum]', error));
    }
    let seen = -1;
    let next = 0;
    let laid = false;
    let time = -1;
    const look = () => {
      next = requestAnimationFrame(look);
      if (video) {
        // Until its first frame the glass keeps what it showed.
        if (video.readyState < 2 || !video.videoWidth || (laid && video.currentTime === time)) return;
        time = video.currentTime;
        if (!laid) hall.play(video);
        laid = true;
        hall.repaint();
      } else if (frameEpoch && frameEpoch.current !== seen) {
        seen = frameEpoch.current;
        hall.repaint();
      }
    };
    look();
    return () => {
      cancelAnimationFrame(next);
      // Its last picture stays on the glass, as a canvas does.
      video?.pause();
    };
  }, [frameEpoch, hall, stream]);
}
