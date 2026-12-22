import { useEffect, useMemo, useRef } from 'react';
import { invalidate, useFrame, useThree } from '@react-three/fiber';
import { MathUtils, PerspectiveCamera } from 'three';
import type { Museum } from './plan';
import type { Point3 } from '../scene/exhibitVariation';
import { placePose, useVisit } from './visit';
import {
  pointAlong,
  routeLength,
  smoothPath,
  walkGraph,
  walkRoute,
  yawTowards,
  type Pose,
} from './walk';

// ============================================================================
//  MUSEUM — the visitor's eyes
//  ---------------------------------------------------------------------------
//  Whenever the visit's place changes, walk there: down the aisles, looking
//  where we are going, then turning to face the machine. A long way across the
//  building is a blink and a short approach instead of a long march. Standing
//  still, a drag looks around; the next walk straightens the gaze again.
// ============================================================================

const LONG_WALK = 18;
const APPROACH = 4;
const BLINK_MS = 240;
const LOOK_AHEAD = 0.9;
const LOOK_YAW = MathUtils.degToRad(75);
const LOOK_PITCH = MathUtils.degToRad(28);

interface Walk {
  from: Pose;
  to: Pose;
  path: Point3[];
  length: number;
  start: number;
  duration: number;
  elapsed: number;
}

const smooth = (t: number) => t * t * (3 - 2 * t);
const ramp = (from: number, to: number, value: number) =>
  smooth(MathUtils.clamp((value - from) / (to - from), 0, 1));

function turnTowards(from: number, to: number, amount: number) {
  const delta = MathUtils.euclideanModulo(to - from + Math.PI, Math.PI * 2) - Math.PI;
  return from + delta * amount;
}

const prefersStillness = () =>
  window.matchMedia?.('(prefers-reduced-motion: reduce)').matches ?? false;

export default function VisitorRig({ museum }: { museum: Museum }) {
  const { camera, gl, size } = useThree();
  const at = useVisit((state) => state.at);
  const aspect = size.width / size.height;
  const graph = useMemo(() => walkGraph(museum), [museum]);
  const eyes = useRef<Pose | null>(null);
  const walk = useRef<Walk | null>(null);
  const placed = useRef<string | null>(null);
  const look = useRef({ yaw: 0, pitch: 0 });

  useEffect(() => {
    const to = placePose(museum, at, aspect);
    const current = eyes.current;
    const arrive = () => {
      walk.current = null;
      eyes.current = to;
      look.current = { yaw: 0, pitch: 0 };
      useVisit.setState({ arrived: true, veiled: false });
      invalidate();
    };
    // First frame, or the same place in a resized window: simply be there.
    if (!current || placed.current === at) {
      placed.current = at;
      arrive();
      return undefined;
    }
    placed.current = at;
    const from: Pose = {
      ...current,
      yaw: current.yaw + look.current.yaw,
      pitch: current.pitch + look.current.pitch,
    };
    look.current = { yaw: 0, pitch: 0 };
    const path = smoothPath(walkRoute(museum, graph, from.position, to.position));
    const length = routeLength(path);
    const begin = (start: number) => {
      const distance = length - start;
      walk.current = {
        from: start > 0 ? { ...from, yaw: yawTowards(pointAlong(path, start), pointAlong(path, start + 0.5)) } : from,
        to,
        path,
        length,
        start,
        duration: MathUtils.clamp(0.75 + distance * 0.17, 0.95, 3.4),
        elapsed: 0,
      };
      useVisit.setState({ veiled: false });
      invalidate();
    };
    const still = prefersStillness();
    if (!still && length <= LONG_WALK) {
      begin(0);
      return undefined;
    }
    useVisit.setState({ veiled: true });
    const timer = window.setTimeout(
      () => (still ? arrive() : begin(length - APPROACH)),
      BLINK_MS,
    );
    return () => window.clearTimeout(timer);
  }, [aspect, at, graph, museum]);

  useEffect(() => {
    const element = gl.domElement;
    let pointer: number | null = null;
    let last = [0, 0];
    const down = (event: PointerEvent) => {
      if (event.button !== 0 || pointer !== null) return;
      pointer = event.pointerId;
      last = [event.clientX, event.clientY];
    };
    const move = (event: PointerEvent) => {
      if (event.pointerId !== pointer || walk.current) return;
      const scale = 0.0032;
      look.current.yaw = MathUtils.clamp(
        look.current.yaw + (event.clientX - last[0]) * scale, -LOOK_YAW, LOOK_YAW,
      );
      look.current.pitch = MathUtils.clamp(
        look.current.pitch + (event.clientY - last[1]) * scale, -LOOK_PITCH, LOOK_PITCH,
      );
      last = [event.clientX, event.clientY];
      invalidate();
    };
    const up = (event: PointerEvent) => {
      if (event.pointerId === pointer) pointer = null;
    };
    element.addEventListener('pointerdown', down);
    window.addEventListener('pointermove', move);
    window.addEventListener('pointerup', up);
    window.addEventListener('pointercancel', up);
    return () => {
      element.removeEventListener('pointerdown', down);
      window.removeEventListener('pointermove', move);
      window.removeEventListener('pointerup', up);
      window.removeEventListener('pointercancel', up);
    };
  }, [gl]);

  useFrame((_, delta) => {
    const step = walk.current;
    if (step) {
      step.elapsed += Math.min(delta, 0.05);
      const t = Math.min(1, step.elapsed / step.duration);
      const eased = smooth(t);
      const travelled = step.start + (step.length - step.start) * eased;
      const floor = pointAlong(step.path, travelled);
      const ahead = pointAlong(step.path, Math.min(step.length, travelled + LOOK_AHEAD));
      // Short sidesteps keep facing the desks; real walks look ahead.
      const stride = ramp(2.4, 5, step.length - step.start);
      const heading = stride * ramp(0, 0.22, t) * (1 - ramp(0.6, 0.98, t));
      const facing = turnTowards(step.from.yaw, step.to.yaw, eased);
      const moving = Math.hypot(ahead[0] - floor[0], ahead[2] - floor[2]) > 0.05;
      eyes.current = {
        position: [
          floor[0],
          MathUtils.lerp(step.from.position[1], step.to.position[1], eased),
          floor[2],
        ],
        yaw: moving ? turnTowards(facing, yawTowards(floor, ahead), heading) : facing,
        pitch: MathUtils.lerp(step.from.pitch, step.to.pitch, eased) * (1 - heading * 0.7),
        fov: MathUtils.lerp(step.from.fov, step.to.fov, eased),
      };
      if (t >= 1) {
        walk.current = null;
        eyes.current = step.to;
        useVisit.setState({ arrived: true });
      }
      invalidate();
    }
    const pose = eyes.current;
    if (!pose || !(camera instanceof PerspectiveCamera)) return;
    camera.position.set(...pose.position);
    camera.rotation.set(
      pose.pitch + look.current.pitch, pose.yaw + look.current.yaw, 0, 'YXZ',
    );
    if (camera.fov !== pose.fov) {
      camera.fov = pose.fov;
      camera.updateProjectionMatrix();
    }
  }, -1);

  return null;
}
