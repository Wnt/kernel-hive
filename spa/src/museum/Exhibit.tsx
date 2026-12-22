import { useCallback } from 'react';
import type { ThreeEvent } from '@react-three/fiber';
import type { Point3 } from '../scene/exhibitVariation';
import MachineAssembly from '../scene/MachineAssembly';
import { assemblyForTile } from '../scene/machines';
import type { Stop } from './plan';
import { DESK } from './plan';
import { paintTexture, usePainted } from './surfaces';

// One machine on its desk or plinth, with the standing white label sheet the
// reference museum puts beside every machine.

function wrapText(context: CanvasRenderingContext2D, text: string, width: number) {
  const lines: string[] = [];
  let line = '';
  for (const word of text.split(' ')) {
    const candidate = line ? `${line} ${word}` : word;
    if (line && context.measureText(candidate).width > width) {
      lines.push(line);
      line = word;
    } else {
      line = candidate;
    }
  }
  return [...lines, line];
}

function Placard({ stop }: { stop: Stop }) {
  const { displayName, era_year: year } = stop.entry;
  const paint = useCallback(() => paintTexture(384, 544, (context, width, height) => {
    context.fillStyle = '#fbfaf6';
    context.fillRect(0, 0, width, height);
    context.fillStyle = '#9c4f35';
    context.fillRect(0, 0, width, 14);
    context.font = '700 84px Georgia, serif';
    context.fillText(String(year), 30, 116);
    context.fillStyle = '#201d17';
    context.font = `700 ${displayName.length > 18 ? 42 : 52}px Inter, system-ui, sans-serif`;
    const lines = wrapText(context, displayName, width - 56).slice(0, 4);
    lines.forEach((line, index) => context.fillText(line, 30, 192 + index * 56));
    // Body copy too small to read at this distance, as on the real sheets.
    context.fillStyle = '#b9b4a8';
    const from = 192 + lines.length * 56;
    for (let y = from; y < height - 60; y += 20) {
      context.fillRect(30, y, (y / 20) % 4 < 1 ? 180 : 324, 7);
    }
  }), [displayName, year]);
  const texture = usePainted(paint);
  return (
    <group rotation={[-0.14, 0, 0]}>
      <mesh position={[0, 0.1065, 0]} castShadow>
        <boxGeometry args={[0.152, 0.213, 0.003]} />
        <meshStandardMaterial color="#e9ecec" roughness={0.3} />
      </mesh>
      <mesh position={[0, 0.1065, 0.002]}>
        <planeGeometry args={[0.146, 0.207]} />
        <meshStandardMaterial map={texture} roughness={0.55} />
      </mesh>
    </group>
  );
}

export default function Exhibit({
  stop,
  position,
  rotY,
  loaded,
  onSettled,
  onSelect,
  onHover,
}: {
  stop: Stop;
  position: Point3;
  rotY: number;
  loaded: boolean;
  onSettled: (key: string) => void;
  onSelect: (key: string) => void;
  onHover: (key: string | null) => void;
}) {
  const { key, entry, variation } = stop;
  const assembly = assemblyForTile(entry.id);
  const settled = useCallback(() => onSettled(key), [key, onSettled]);
  const select = useCallback(() => onSelect(key), [key, onSelect]);
  const onClick = (event: ThreeEvent<MouseEvent>) => {
    event.stopPropagation();
    if (event.delta <= 6) select();
  };
  const { offset, yaw } = variation.placard;
  return (
    <group
      name={`exhibit:${key}`}
      position={position}
      rotation={[0, rotY, 0]}
      onClick={onClick}
      onPointerOver={(event) => {
        event.stopPropagation();
        onHover(key);
      }}
      onPointerOut={() => onHover(null)}
    >
      <group position={[0, DESK.height, 0]}>
        {loaded && (
          <MachineAssembly
            assembly={assembly}
            tileId={entry.id}
            bootVideo={entry.bootVideo?.mp4}
            variation={variation}
            onSettled={settled}
            onOpenInfo={select}
          />
        )}
        <group
          position={[0.54 + offset[0], 0, -0.1 + offset[2]]}
          rotation={[0, yaw - 0.22, 0]}
        >
          <Placard stop={stop} />
        </group>
      </group>
      {/* The whole desk is the target, not only its thin parts. */}
      <mesh position={[0, 0.72, 0]} visible={false}>
        <boxGeometry args={[DESK.width - 0.05, 1.1, DESK.depth]} />
      </mesh>
    </group>
  );
}
