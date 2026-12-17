import { Node, initial, signal } from '@motion-canvas/2d';
import type { NodeProps } from '@motion-canvas/2d';
import { SimpleSignal, easeOutCubic, easeOutExpo, easeOutBack } from '@motion-canvas/core';
import brandKit from '@brand/brand-kit.json';
import { canvasFont, canvasFontSize } from './canvasTypography';

const colors = brandKit.colors;
const typography = brandKit.typography;
const animation = brandKit.animation;

export interface KineticTextProps extends NodeProps {
  text: string;
  highlightWords?: string[];
}

export class KineticText extends Node {
  @initial('') @signal() declare readonly text: SimpleSignal<string, this>;
  @initial('') @signal() declare readonly displayText: SimpleSignal<string, this>;
  @initial(0) @signal() declare readonly progress: SimpleSignal<number, this>;

  private words: string[] = [];
  private highlightedIndices: Set<number> = new Set();

  public constructor(props: KineticTextProps) {
    const { highlightWords, ...nodeProps } = props;
    super(nodeProps);
    this.processText(props.text, highlightWords);
  }

  private processText(text: string, highlightWords?: string[]) {
    this.words = text.trim().split(/\s+/);
    if (highlightWords) {
      this.highlightedIndices = new Set(
        this.words
          .map((word, i) => highlightWords.some(h => word.toLowerCase().includes(h.toLowerCase())) ? i : -1)
          .filter(i => i >= 0)
      );
    }
  }

  /**
   * Vercel-style kinetic typography:
   * Smooth continuous stagger across all words using easeOutExpo.
   * Total entrance defaults to a punchy 0.45s - 0.65s (matching gold reference pacing).
   */
  public *animateIn(duration = 0.55, _stagger = 0.05) {
    yield* this.progress(1, duration, easeOutExpo);
  }

  public *animateOut(duration = animation.durations.exit / 1000) {
    yield* this.progress(0, duration, easeOutCubic);
  }

  public override draw(context: CanvasRenderingContext2D) {
    const progress = this.progress();
    if (progress <= 0) return;

    context.save();
    context.font = canvasFont('heading1', 'heading');
    context.textAlign = 'left';
    context.textBaseline = 'middle';

    const lineHeight = canvasFontSize('heading1') * typography.scale.heading1.lineHeight;
    const maxWidth = brandKit.layout.canvas.width * 0.85;
    const spacing = context.measureText(' ').width;
    const lines: { start: number; widths: number[]; width: number }[] = [];
    let line = { start: 0, widths: [] as number[], width: 0 };

    for (const [index, word] of this.words.entries()) {
      const width = Math.min(context.measureText(word).width, maxWidth);
      if (line.width && line.width + spacing + width > maxWidth) {
        lines.push(line);
        line = { start: index, widths: [], width: 0 };
      }
      line.width += line.width ? spacing + width : width;
      line.widths.push(width);
    }
    lines.push(line);

    const totalWords = this.words.length;

    for (const [row, { start, widths, width }] of lines.entries()) {
      let x = -width / 2;
      const baseY = (row - (lines.length - 1) / 2) * lineHeight;

      for (const [column, wordWidth] of widths.entries()) {
        const index = start + column;

        // Vercel-style continuous per-word stagger
        // wordNorm is normalized progress (0 to 1) for this individual word
        const wordOffset = index / Math.max(1, totalWords - 1 || 1);
        const windowSize = 0.35;
        const wordStart = wordOffset * (1 - windowSize);
        const wordProgress = Math.min(1, Math.max(0, (progress - wordStart) / windowSize));

        if (wordProgress <= 0) {
          x += wordWidth + spacing;
          continue;
        }

        // Fluid translateY: slides 18px upward into place
        const wordY = baseY + (1 - wordProgress) * 18;
        const isHighlight = this.highlightedIndices.has(index);

        context.save();
        context.globalAlpha = Math.min(1, Math.max(0, wordProgress * 1.3));

        // Subtle highlight glow backdrop for keyword emphasis
        if (isHighlight) {
          context.fillStyle = colors.text.accentLight ?? 'rgba(139, 21, 56, 0.12)';
          const padX = 6;
          context.beginPath();
          context.roundRect(x - padX, wordY - lineHeight * 0.42, wordWidth + padX * 2, lineHeight * 0.84, 6);
          context.fill();

          context.fillStyle = colors.text.accent;
        } else {
          context.fillStyle = colors.text.primary;
        }

        context.fillText(this.words[index], x, wordY, wordWidth);
        context.restore();

        x += wordWidth + spacing;
      }
    }
    context.restore();
  }
}

export function createKineticText(text: string, options: Omit<KineticTextProps, 'text'> = {}) {
  return new KineticText({ text, ...options });
}

export class HighlightText extends Node {
  @initial('') @signal() declare readonly text: SimpleSignal<string, this>;
  @initial('') @signal() declare readonly highlightText: SimpleSignal<string, this>;

  public *swapToHighlight(duration = animation.durations.normal / 1000) {
    yield* this.text(this.highlightText(), duration);
  }

  public override draw(context: CanvasRenderingContext2D) {
    const text = this.text();
    context.font = canvasFont('body', 'body');
    context.fillStyle = colors.text.primary;
    context.textAlign = 'center';
    context.textBaseline = 'middle';
    context.fillText(text, 0, 0);
  }
}

export interface NumberCounterProps extends NodeProps {
  value?: number;
  prefix?: string;
  suffix?: string;
  decimals?: number;
}

export class NumberCounter extends Node {
  @initial(0) @signal() declare readonly value: SimpleSignal<number, this>;
  @initial(0) @signal() declare readonly displayValue: SimpleSignal<number, this>;
  @initial('') @signal() declare readonly prefix: SimpleSignal<string, this>;
  @initial('') @signal() declare readonly suffix: SimpleSignal<string, this>;
  @initial(0) @signal() declare readonly decimals: SimpleSignal<number, this>;
  @initial(1) @signal() declare readonly scalePulse: SimpleSignal<number, this>;

  public constructor(props: NumberCounterProps = {}) {
    super(props);
  }

  /**
   * Stripe-style number counter:
   * Fast exponential count-up (easeOutExpo) + subtle dopamine scale pulse on finish.
   */
  public *countTo(target: number, duration = 1.2, decimals = 0) {
    this.decimals(decimals);
    this.displayValue(this.value());
    yield* this.displayValue(target, duration, easeOutExpo);
    // Completion pop (1.0 -> 1.08 -> 1.0)
    yield* this.scalePulse(1.08, 0.12, easeOutBack);
    yield* this.scalePulse(1.0, 0.14, easeOutCubic);
    this.value(target);
  }

  public override draw(context: CanvasRenderingContext2D) {
    const value = Math.round(this.displayValue());
    const prefix = this.prefix();
    const suffix = this.suffix();
    const decimals = this.decimals();
    const pulse = this.scalePulse();

    const formatted = value.toLocaleString(undefined, {
      minimumFractionDigits: decimals,
      maximumFractionDigits: decimals,
    });

    context.save();
    context.scale(pulse, pulse);
    context.font = `${brandKit.components.counter.weight} ${brandKit.components.counter.fontSize} ${brandKit.components.counter.fontFamily}`;
    context.fillStyle = brandKit.components.counter.color;
    context.textAlign = 'center';
    context.textBaseline = 'middle';
    context.fillText(`${prefix}${formatted}${suffix}`, 0, 0);
    context.restore();
  }
}
