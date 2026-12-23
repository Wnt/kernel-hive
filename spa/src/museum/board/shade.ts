const mix = (color: string, other: number, share: number) => `#${[1, 3, 5].map((at) => (
  Math.round(parseInt(color.slice(at, at + 2), 16) * (1 - share) + other * share).toString(16).padStart(2, '0'))).join('')}`;

export const lighter = (color: string, share: number) => mix(color, 255, share);
export const darker = (color: string, share: number) => mix(color, 0, share);
