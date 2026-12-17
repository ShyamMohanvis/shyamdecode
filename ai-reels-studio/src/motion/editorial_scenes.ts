/**
 * Editorial Scene Specifications v2.5 (Pure TypeScript)
 * Implements authoritative layout, mathematical curves, non-colliding spatial trajectories,
 * and unified terminology [PROOF] [MECHANICS] [CONTEXT] matching production/scene-manifest.json
 * and the Python renderer.
 */

export const EDITORIAL_TOKENS = {
  colors: {
    ink: '#0E1117',
    paper: '#F4EBD4',
    paperCard: '#FCF8EE',
    textIvory: '#F5F2EB',
    textInk: '#10141D',
    mutedLight: '#8A909D',
    mutedDark: '#606674',
    coral: '#FF5A36',       // Drop / Failure accent
    emerald: '#0B6E59',     // Proof / Solution accent
    slateLine: '#262C3A',
    ruleLight: '#DAD2C4',
  },
  typography: {
    heroSize: 50,
    h2Size: 39,
    blockSize: 20,
    takeawaySize: 24,
    monoFont: 'Consolas, monospace',
    sansFont: 'Segoe UI, Nirmala UI, sans-serif',
  },
  safeZone: {
    top: 180,
    bottom: 832,
    left: 48,
    right: 632,
    width: 584,
    height: 652,
  },
} as const;

export interface RetentionPathPoint {
  x: number;
  y: number;
}

export interface CardBoundingBox {
  x: number;
  y: number;
  width: number;
  height: number;
}

/**
 * Computes the mathematically exact 100% -> 18% (-82%) retention path.
 */
export function evaluateRetentionPath(
  progress: number,
  width: number = 572,
  originX: number = 54,
  originY: number = 405,
  dropY: number = 625
): RetentionPathPoint[] {
  const points: RetentionPathPoint[] = [];
  const n = 90;
  const maxIdx = Math.max(2, Math.floor(n * Math.min(1, Math.max(0, progress))));
  const totalHeight = dropY - originY;
  
  for (let i = 0; i <= maxIdx; i++) {
    const t = i / Number(n);
    const x = originX + t * width;
    let retention: number;
    
    if (t < 0.28) {
      retention = 1.0 - 0.04 * (t / 0.28);
    } else if (t < 0.44) {
      const dropT = (t - 0.28) / 0.16;
      retention = 0.96 - 0.78 * (1.0 - Math.cos(dropT * Math.PI)) / 2.0;
    } else {
      retention = 0.18;
    }
    
    const y = dropY - (retention - 0.18) / (1.0 - 0.18) * totalHeight;
    points.push({x, y});
  }
  return points;
}

/**
 * Computes verified non-colliding coordinates for Scene 2 narrative blocks:
 * [PROOF] [MECHANICS] [CONTEXT]
 * Zero spatial overlap guaranteed against moving & static elements across all 120 frames (F90 to F209).
 */
export function evaluateScene2Blocks(localFrame: number): {
  proof: CardBoundingBox;
  mechanics: CardBoundingBox;
  context: CardBoundingBox;
  takeawayVisible: boolean;
} {
  const bw = 176;
  const bh = 80;
  const yBase = 350;
  const yTransit = 455;
  const x1 = 54;
  const x2 = 252;
  const x3 = 450;

  let bProof: CardBoundingBox;
  let bMechanics: CardBoundingBox;
  let bContext: CardBoundingBox;

  if (localFrame < 25) {
    bProof = {x: x3, y: yBase, width: bw, height: bh};
    bMechanics = {x: x1, y: yBase, width: bw, height: bh};
    bContext = {x: x2, y: yBase, width: bw, height: bh};
  } else if (localFrame < 29) {
    const t = (localFrame - 25) / 4.0;
    bProof = {x: x3, y: yBase + (yTransit - yBase) * t, width: bw, height: bh};
    bMechanics = {x: x1, y: yBase, width: bw, height: bh};
    bContext = {x: x2, y: yBase, width: bw, height: bh};
  } else if (localFrame < 45) {
    const t = (localFrame - 29) / 16.0;
    bProof = {x: x3 + (x1 - x3) * t, y: yTransit, width: bw, height: bh};
    bMechanics = {x: x1 + (x2 - x1) * t, y: yBase, width: bw, height: bh};
    bContext = {x: x2 + (x3 - x2) * t, y: yBase, width: bw, height: bh};
  } else if (localFrame < 49) {
    const t = (localFrame - 45) / 4.0;
    bProof = {x: x1, y: yTransit + (yBase - yTransit) * t, width: bw, height: bh};
    bMechanics = {x: x2, y: yBase, width: bw, height: bh};
    bContext = {x: x3, y: yBase, width: bw, height: bh};
  } else {
    bProof = {x: x1, y: yBase, width: bw, height: bh};
    bMechanics = {x: x2, y: yBase, width: bw, height: bh};
    bContext = {x: x3, y: yBase, width: bw, height: bh};
  }

  return {
    proof: bProof,
    mechanics: bMechanics,
    context: bContext,
    takeawayVisible: localFrame >= 59,
  };
}
