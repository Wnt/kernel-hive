import { useEffect, useRef } from 'react';
import { Environment, Lightformer } from '@react-three/drei';
import { invalidate, useThree } from '@react-three/fiber';
import type { DirectionalLight } from 'three';
import type { Point3 } from '../scene/exhibitVariation';

// The building's light is even and comes from the ceiling, so nearly all of it
// is one environment map: lamp rows overhead, window light from the sides, a
// little bounce off the floor. One soft directional light follows the visitor
// to put real contact shadows under the furniture around them. Its shadow map
// is only redrawn when they change room or when a machine has just loaded.

const REACH = 7;

export default function Lighting({ centre, redraw }: { centre: Point3; redraw: number }) {
  const light = useRef<DirectionalLight>(null);
  const gl = useThree((state) => state.gl);
  const [x, , z] = centre;
  useEffect(() => {
    gl.shadowMap.autoUpdate = false;
  }, [gl]);
  useEffect(() => {
    const current = light.current;
    if (!current) return;
    current.target.position.set(x, 0, z);
    current.target.updateMatrixWorld();
    gl.shadowMap.needsUpdate = true;
    invalidate();
  }, [gl, redraw, x, z]);
  return (
    <>
      <directionalLight
        ref={light}
        castShadow
        color="#fff6ea"
        intensity={1.15}
        position={[x + 1.4, 8, z + 1.9]}
        shadow-mapSize={[2048, 2048]}
        shadow-camera-left={-REACH}
        shadow-camera-right={REACH}
        shadow-camera-top={REACH}
        shadow-camera-bottom={-REACH}
        shadow-camera-near={1}
        shadow-camera-far={12}
        shadow-bias={-0.0004}
        shadow-normalBias={0.012}
        shadow-radius={5}
      />
      <Environment frames={1} resolution={128}>
        <color attach="background" args={['#8e8f92']} />
        {[-4, -2, 0, 2, 4].map((row) => (
          <Lightformer
            key={row}
            form="rect"
            intensity={3.6}
            color="#fff7ea"
            position={[row, 3, 0]}
            rotation={[Math.PI / 2, 0, 0]}
            scale={[0.6, 10, 1]}
          />
        ))}
        {[0, 1, 2, 3].map((side) => (
          <Lightformer
            key={side}
            form="rect"
            intensity={1.5}
            color="#dcebfa"
            position={[Math.sin(side * Math.PI / 2) * 6, 1.2, Math.cos(side * Math.PI / 2) * 6]}
            rotation={[0, side * Math.PI / 2 + Math.PI, 0]}
            scale={[4, 1.8, 1]}
          />
        ))}
        <Lightformer
          form="rect"
          intensity={0.32}
          color="#a9a39a"
          position={[0, -2, 0]}
          rotation={[-Math.PI / 2, 0, 0]}
          scale={[14, 14, 1]}
        />
      </Environment>
    </>
  );
}
