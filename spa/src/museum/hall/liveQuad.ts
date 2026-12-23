import { BufferGeometry, Float32BufferAttribute, Mesh, MeshBasicMaterial, type Texture } from 'three';

/** Whether an old model has triangles marked as a screen. */
export function hasScreen(body: Mesh): boolean {
  const { albedo } = body.geometry.attributes;
  for (let i = 0; i < albedo.count; i += 1) if (albedo.getW(i) > 0.5) return true;
  return false;
}

/**
 * The screen of a machine that has no exact model yet, as a mesh of its own: the
 * triangles whose colour is marked as a screen, with the picture spread over all
 * of them. They keep the shape of the old model's screen.
 */
export function liveQuad(body: Mesh, picture: Texture): Mesh | null {
  const { position, uv, albedo } = body.geometry.attributes;
  const index = body.geometry.index!;
  const corners: number[] = [];
  for (let i = 0; i < index.count; i += 3) {
    if (albedo.getW(index.getX(i)) > 0.5) corners.push(index.getX(i), index.getX(i + 1), index.getX(i + 2));
  }
  if (!corners.length) return null;
  const us = corners.map((corner) => uv.getX(corner));
  const vs = corners.map((corner) => uv.getY(corner));
  const [u0, v0] = [Math.min(...us), Math.min(...vs)];
  const [width, height] = [Math.max(...us) - u0, Math.max(...vs) - v0];
  if (!width || !height) return null;
  const geometry = new BufferGeometry();
  geometry.setAttribute('position', new Float32BufferAttribute(
    corners.flatMap((corner) => [position.getX(corner), position.getY(corner), position.getZ(corner)]), 3,
  ));
  geometry.setAttribute('uv', new Float32BufferAttribute(
    corners.flatMap((_, i) => [(us[i] - u0) / width, (vs[i] - v0) / height]), 2,
  ));
  const quad = new Mesh(geometry, new MeshBasicMaterial({
    map: picture, side: 2, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2,
  }));
  quad.name = 'screen';
  return quad;
}
