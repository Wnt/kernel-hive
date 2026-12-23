import { useEffect } from 'react';
import type { useLiveStream } from '../three/useLiveStream';
import type { Hall } from './hall/engine';

type Session = Pick<ReturnType<typeof useLiveStream>, 'stream' | 'registerPaintCanvas' | 'frameEpoch'>;

/** Runs a stream's picture on the glass of the machine in use. The session paints
 *  each decoded frame on the canvas, and the hall sends the newest one to the
 *  glass. A browser without WebCodecs gets a stream instead. */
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
    const look = () => {
      next = requestAnimationFrame(look);
      if (video && video.readyState >= 2 && video.videoWidth) {
        if (glass.width !== video.videoWidth || glass.height !== video.videoHeight) {
          [glass.width, glass.height] = [video.videoWidth, video.videoHeight];
        }
        glass.getContext('2d')!.drawImage(video, 0, 0);
        hall.repaint();
      } else if (frameEpoch && frameEpoch.current !== seen) {
        seen = frameEpoch.current;
        hall.repaint();
      }
    };
    look();
    return () => {
      cancelAnimationFrame(next);
      if (video) video.srcObject = null;
    };
  }, [frameEpoch, glass, hall, stream]);
}
