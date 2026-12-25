// palmpilot/Outline — the case of the PalmPilot, its prints and its buttons.

import { ART, BUTTON_Z, GLASS, H, mm, W } from './geometry';

/** One of the four pictures in buttons.webp, 8.2 mm square, on its button. */
function ButtonArt({ at, x }: { at: number; x: number }) {
  const { x: left, y: top, w, h } = mm(x - 4.1, BUTTON_Z - 4.1, x + 4.1, BUTTON_Z + 4.1);
  return (
    <svg x={left} y={top} width={w} height={h} viewBox={`${at * 164} 0 164 164`}>
      <image href={`${ART}/buttons.webp`} width={656} height={164} />
    </svg>
  );
}

export function Outline() {
  const logo = mm(-29.4, 111, -13.4, 116.3);
  const maker = mm(23.2, 110.5, 32, 117.5);
  return (
    <g>
      <path
        d={`M30 4H770Q796 4 796 30V1118Q${W / 2} 1244 4 1118V30Q4 4 30 4Z`}
        fill="#6d7076" stroke="var(--dev-ink)" strokeWidth={3}
      />
      <rect x={GLASS.x - 8} y={GLASS.y - 8} width={GLASS.w + 16} height={GLASS.h + 16} rx={26} fill="#4a4d52" />
      <rect x={GLASS.x} y={GLASS.y} width={GLASS.w} height={GLASS.h} rx={18} fill="#9ea486" />
      <image href={`${ART}/logo.webp`} {...{ x: logo.x, y: logo.y, width: logo.w, height: logo.h }} />
      <image href={`${ART}/3com.webp`} {...{ x: maker.x, y: maker.y, width: maker.w, height: maker.h }} />
      {[-25.9, -12.1, 14, 27.9].map((x, at) => {
        const { x: left, y: top, w } = mm(x - 4.6, BUTTON_Z - 4.6, x + 4.6, BUTTON_Z + 4.6);
        return (
          <g key={x}>
            <circle cx={left + w / 2} cy={top + w / 2} r={62} fill="#5b5e64" />
            <circle cx={left + w / 2} cy={top + w / 2} r={w / 2} fill="#2c2d30" />
            <ButtonArt at={at} x={x} />
          </g>
        );
      })}
      {[mm(-3.75, 14.05, 5.55, 17.95), mm(-3.75, 6.35, 5.55, 10.25)].map((b) => (
        <rect key={b.y} x={b.x} y={b.y} width={b.w} height={b.h} rx={8} fill="#2c2d30" />
      ))}
      <rect {...{ x: 2, y: H - 178, width: 48, height: 71 }} rx={6} fill="#239f8d" />
    </g>
  );
}
