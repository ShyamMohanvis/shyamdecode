import brandKit from '@brand/brand-kit.json';

const typography = brandKit.typography;
type Size = keyof typeof typography.scale;
type Family = keyof typeof typography.fonts;

export function canvasFontSize(size: Size): number {
  const pixels = typography.scale[size].size.match(/\d+(?:\.\d+)?(?=px)/g);
  return Number(pixels?.at(-1) ?? 24);
}

export function canvasFontFamily(family: Family): string {
  const font = typography.fonts[family];
  return `"${font.family}", ${font.fallback}`;
}

export function canvasFont(size: Size, family: Family): string {
  return `${typography.scale[size].weight} ${canvasFontSize(size)}px ${canvasFontFamily(family)}`;
}
