import { useLayoutEffect, useMemo, useRef, type ReactNode } from 'react';
import { useGLTF } from '@react-three/drei';
import { invalidate } from '@react-three/fiber';
import {
  Color,
  Euler,
  Matrix4,
  Mesh,
  Quaternion,
  Vector3,
  type BufferGeometry,
  type InstancedMesh,
  type Material,
} from 'three';
import type { Point3 } from '../scene/exhibitVariation';
import type { MachineModel } from '../scene/machines';
import { prepareModelScene } from '../scene/modelNormalization';

export interface Placement {
  position: Point3;
  rotation?: Point3;
  scale?: Point3 | number;
  color?: string;
}

function placementMatrix({ position, rotation = [0, 0, 0], scale = 1 }: Placement) {
  return new Matrix4().compose(
    new Vector3(...position),
    new Quaternion().setFromEuler(new Euler(...rotation)),
    typeof scale === 'number' ? new Vector3(scale, scale, scale) : new Vector3(...scale),
  );
}

/** Many copies of one mesh. Children are the geometry and material, unless
 *  both are handed in ready-made. */
export function Instances({
  placements,
  geometry,
  material,
  base,
  shadows = true,
  children,
}: {
  placements: readonly Placement[];
  geometry?: BufferGeometry;
  material?: Material;
  /** Transform inside each placement, for a mesh nested in a model. */
  base?: Matrix4;
  shadows?: boolean;
  children?: ReactNode;
}) {
  const ref = useRef<InstancedMesh>(null);
  useLayoutEffect(() => {
    const mesh = ref.current;
    if (!mesh) return;
    placements.forEach((placement, index) => {
      const matrix = placementMatrix(placement);
      if (base) matrix.multiply(base);
      mesh.setMatrixAt(index, matrix);
      if (placement.color) mesh.setColorAt(index, new Color(placement.color));
    });
    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    mesh.computeBoundingSphere();
    invalidate();
  }, [base, placements]);
  if (placements.length === 0) return null;
  return (
    <instancedMesh
      key={placements.length}
      ref={ref}
      args={[geometry, material, placements.length]}
      castShadow={shadows}
      receiveShadow
    >
      {children}
    </instancedMesh>
  );
}

/** Many copies of one GLB, normalised to the size `model` declares. */
export function InstancedModel({
  model,
  placements,
}: {
  model: MachineModel;
  placements: readonly Placement[];
}) {
  const { scene } = useGLTF(model.url);
  const parts = useMemo(() => {
    const prepared = prepareModelScene(scene, model);
    prepared.updateMatrixWorld(true);
    const found: Array<{ geometry: BufferGeometry; material: Material; base: Matrix4 }> = [];
    prepared.traverse((object) => {
      if (!(object instanceof Mesh)) return;
      found.push({
        geometry: object.geometry,
        material: Array.isArray(object.material) ? object.material[0] : object.material,
        base: object.matrixWorld.clone(),
      });
    });
    return found;
  }, [model, scene]);
  return parts.map((part, index) => (
    <Instances key={index} placements={placements} {...part} />
  ));
}
