/**
 * Deterministic editorial motion primitives for Remotion.
 * Uses frame-derived interpolation ONLY. Does not animate autonomously.
 * Copy into an existing Remotion codebase after checking its installed API version.
 */
import {Easing, interpolate} from 'remotion';

export const MOTION = {
  enter: Easing.bezier(0, 0, 0.3, 1),
  move: Easing.bezier(0.2, 0, 0.38, 0.9),
  exit: Easing.bezier(0.2, 0, 1, 0.9),
  linear: Easing.linear,
  ms: {
    micro: 120,
    short: 220,
    standard: 320,
    major: 500,
  },
} as const;

type EasingName = 'enter' | 'move' | 'exit' | 'linear';

export const framesFromMs = (ms: number, fps: number): number => {
  if (!Number.isFinite(ms) || ms < 0 || !Number.isFinite(fps) || fps <= 0) {
    throw new Error('Invalid animation time or fps');
  }
  return Math.round((ms / 1000) * fps);
};

/** Bounded progress in [0,1]; start=first affected frame, no runtime clock. */
export const progressAtFrame = ({
  frame,
  startFrame,
  durationFrames,
  ease = 'enter',
}: {
  frame: number;
  startFrame: number;
  durationFrames: number;
  ease?: EasingName;
}): number => {
  if (![frame, startFrame, durationFrames].every(Number.isFinite) || durationFrames < 0) {
    throw new Error('Frame values must be finite and duration must not be negative');
  }
  if (durationFrames === 0) return frame >= startFrame ? 1 : 0;
  return interpolate(frame, [startFrame, startFrame + durationFrames], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: MOTION[ease],
  });
};

/** A line-reveal is a highlight, not a flying/bouncing headline. */
export const lineHighlightStyle = (p: number) => ({
  transform: `scaleX(${Math.max(0, Math.min(1, p))})`,
  transformOrigin: 'left center' as const,
  opacity: Math.min(1, p * 3),
});
