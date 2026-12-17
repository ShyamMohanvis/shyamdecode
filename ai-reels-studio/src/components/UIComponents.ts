import { Node, initial, signal } from '@motion-canvas/2d';
import type { NodeProps } from '@motion-canvas/2d';
import { SimpleSignal, easeOutCubic, easeInOutCubic, createEaseOutBack } from '@motion-canvas/core';
import brandKit from '@brand/brand-kit.json';
import {canvasFont} from './canvasTypography';

const colors = brandKit.colors;
const typography = brandKit.typography;
const animation = brandKit.animation;
const components = brandKit.components;

export interface CardProps extends NodeProps {
  title?: string;
  subtitle?: string;
  content?: string;
  icon?: string;
  badge?: string;
  width?: number;
  height?: number;
  accentColor?: string;
}

export class InfoCard extends Node {
  @initial('') @signal() declare readonly title: SimpleSignal<string, this>;
  @initial('') @signal() declare readonly subtitle: SimpleSignal<string, this>;
  @initial('') @signal() declare readonly content: SimpleSignal<string, this>;
  @initial('') @signal() declare readonly badge: SimpleSignal<string, this>;
  @initial(400) @signal() declare readonly width: SimpleSignal<number, this>;
  @initial(280) @signal() declare readonly height: SimpleSignal<number, this>;
  @initial(0) @signal() declare readonly revealProgress: SimpleSignal<number, this>;

  public constructor(props: CardProps = {}) {
    super(props);
  }

  public *reveal(duration = animation.durations.normal / 1000) {
    yield* this.revealProgress(1, duration, createEaseOutBack(1.3));
  }

  public *hide(duration = animation.durations.exit / 1000) {
    yield* this.revealProgress(0, duration, easeOutCubic);
  }

  public override draw(context: CanvasRenderingContext2D) {
    const progress = this.revealProgress();
    if (progress <= 0) return;

    const w = this.width();
    const h = this.height();

    // Linear-style spring entrance: subtle scale + translateY slide-up + alpha ramp
    const translateY = (1 - progress) * 36;
    const scale = 0.94 + 0.06 * progress;

    context.save();
    context.globalAlpha = Math.min(1, Math.max(0, progress * 1.5));
    context.translate(-w / 2, -h / 2 + translateY);
    context.scale(scale, scale);

    // Card background
    context.fillStyle = colors.ui.cardBg;
    context.shadowColor = colors.ui.cardShadow;
    context.shadowBlur = 24 * progress;
    context.shadowOffsetY = 10 * progress;
    this.roundRect(context, 0, 0, w, h, components.card.radius);
    context.fill();
    context.shadowBlur = 0;
    context.shadowOffsetY = 0;

    // Linear-style top highlight rim
    const highlightGrad = context.createLinearGradient(0, 0, w, 0);
    highlightGrad.addColorStop(0, 'rgba(255, 255, 255, 0.05)');
    highlightGrad.addColorStop(0.5, 'rgba(255, 255, 255, 0.45)');
    highlightGrad.addColorStop(1, 'rgba(255, 255, 255, 0.05)');

    context.strokeStyle = colors.ui.cardBorder;
    context.lineWidth = 1;
    this.roundRect(context, 0, 0, w, h, components.card.radius);
    context.stroke();

    context.strokeStyle = highlightGrad;
    context.lineWidth = 1.5;
    context.beginPath();
    context.moveTo(components.card.radius, 0);
    context.lineTo(w - components.card.radius, 0);
    context.stroke();

    // Badge
    if (this.badge()) {
      const badgeText = this.badge();
      context.font = `${components.badge.weight} ${components.badge.fontSize} ${typography.fonts.accent.family}`;
      const badgeMetrics = context.measureText(badgeText);
      const badgePadding = 12;
      const badgeWidth = badgeMetrics.width + badgePadding * 2;
      const badgeHeight = 28;

      context.fillStyle = colors.text.accent;
      this.roundRect(context, (w - badgeWidth) / 2, 20, badgeWidth, badgeHeight, components.badge.radius);
      context.fill();

      context.fillStyle = '#FFFFFF';
      context.textAlign = 'center';
      context.textBaseline = 'middle';
      context.fillText(badgeText, w / 2, 20 + badgeHeight / 2);
    }

    // Title
    if (this.title()) {
      context.font = canvasFont('heading3', 'heading');
      context.fillStyle = colors.text.primary;
      context.textAlign = 'center';
      context.textBaseline = 'top';
      context.fillText(this.title(), w / 2, this.badge() ? 60 : 30);
    }

    // Subtitle
    if (this.subtitle()) {
      context.font = canvasFont('body', 'body');
      context.fillStyle = colors.text.secondary;
      context.textAlign = 'center';
      context.textBaseline = 'top';
      context.fillText(this.subtitle(), w / 2, this.title() ? 110 : 50);
    }

    // Content
    if (this.content()) {
      context.font = canvasFont('bodySmall', 'body');
      context.fillStyle = colors.text.tertiary;
      context.textAlign = 'center';
      context.textBaseline = 'top';
      this.wrapText(context, this.content(), w / 2, this.subtitle() ? 150 : this.title() ? 130 : 70, w - 48, 24);
    }

    context.restore();
  }

  private roundRect(ctx: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, r: number) {
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.lineTo(x + w - r, y);
    ctx.quadraticCurveTo(x + w, y, x + w, y + r);
    ctx.lineTo(x + w, y + h - r);
    ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
    ctx.lineTo(x + r, y + h);
    ctx.quadraticCurveTo(x, y + h, x, y + h - r);
    ctx.lineTo(x, y + r);
    ctx.quadraticCurveTo(x, y, x + r, y);
    ctx.closePath();
  }

  private wrapText(ctx: CanvasRenderingContext2D, text: string, x: number, y: number, maxWidth: number, lineHeight: number) {
    const words = text.split(' ');
    let line = '';
    let currentY = y;

    for (const word of words) {
      const testLine = line + word + ' ';
      const metrics = ctx.measureText(testLine);
      if (metrics.width > maxWidth && line !== '') {
        ctx.fillText(line, x, currentY);
        line = word + ' ';
        currentY += lineHeight;
      } else {
        line = testLine;
      }
    }
    ctx.fillText(line, x, currentY);
  }
}

export interface ComparisonCardProps extends NodeProps {
  leftLabel?: string;
  rightLabel?: string;
  leftValue?: string;
  rightValue?: string;
  leftDetail?: string;
  rightDetail?: string;
  winner?: 'left' | 'right';
  width?: number;
  height?: number;
}

export class ComparisonCard extends Node {
  @initial('') @signal() declare readonly leftLabel: SimpleSignal<string, this>;
  @initial('') @signal() declare readonly rightLabel: SimpleSignal<string, this>;
  @initial('') @signal() declare readonly leftValue: SimpleSignal<string, this>;
  @initial('') @signal() declare readonly rightValue: SimpleSignal<string, this>;
  @initial('') @signal() declare readonly leftDetail: SimpleSignal<string, this>;
  @initial('') @signal() declare readonly rightDetail: SimpleSignal<string, this>;
  @initial('none') @signal() declare readonly winner: SimpleSignal<'left' | 'right' | 'none', this>;
  @initial(500) @signal() declare readonly width: SimpleSignal<number, this>;
  @initial(300) @signal() declare readonly height: SimpleSignal<number, this>;
  @initial(0) @signal() declare readonly revealProgress: SimpleSignal<number, this>;

  public constructor(props: ComparisonCardProps) {
    super(props);
  }

  public *reveal(duration = animation.durations.normal / 1000) {
    yield* this.revealProgress(1, duration, createEaseOutBack(1.3));
  }

  public override draw(context: CanvasRenderingContext2D) {
    const progress = this.revealProgress();
    if (progress <= 0) return;

    const w = this.width();
    const h = this.height();

    const translateY = (1 - progress) * 36;
    const scale = 0.94 + 0.06 * progress;

    context.save();
    context.globalAlpha = Math.min(1, Math.max(0, progress * 1.5));
    context.translate(-w / 2, -h / 2 + translateY);
    context.scale(scale, scale);

    // Background
    context.fillStyle = colors.ui.cardBg;
    context.shadowColor = colors.ui.cardShadow;
    context.shadowBlur = 24 * progress;
    context.shadowOffsetY = 10 * progress;
    this.roundRect(context, 0, 0, w, h, components.card.radius);
    context.fill();
    context.shadowBlur = 0;
    context.shadowOffsetY = 0;

    // Border
    context.strokeStyle = colors.ui.cardBorder;
    context.lineWidth = 1;
    this.roundRect(context, 0, 0, w, h, components.card.radius);
    context.stroke();

    // Top highlight rim
    const highlightGrad = context.createLinearGradient(0, 0, w, 0);
    highlightGrad.addColorStop(0, 'rgba(255, 255, 255, 0.05)');
    highlightGrad.addColorStop(0.5, 'rgba(255, 255, 255, 0.45)');
    highlightGrad.addColorStop(1, 'rgba(255, 255, 255, 0.05)');
    context.strokeStyle = highlightGrad;
    context.lineWidth = 1.5;
    context.beginPath();
    context.moveTo(components.card.radius, 0);
    context.lineTo(w - components.card.radius, 0);
    context.stroke();
    context.strokeStyle = colors.ui.cardBorder;
    context.lineWidth = 1;
    context.beginPath();
    context.moveTo(w / 2, 20);
    context.lineTo(w / 2, h - 20);
    context.stroke();

    const winner = this.winner();

    // Left side
    this.drawSide(context, 0, w / 2, h, 'left', winner === 'left');
    // Right side
    this.drawSide(context, w / 2, w / 2, h, 'right', winner === 'right');

    context.restore();
  }

  private drawSide(ctx: CanvasRenderingContext2D, x: number, w: number, h: number, side: 'left' | 'right', isWinner: boolean) {
    const label = side === 'left' ? this.leftLabel() : this.rightLabel();
    const value = side === 'left' ? this.leftValue() : this.rightValue();
    const detail = side === 'left' ? this.leftDetail() : this.rightDetail();

    // Winner highlight
    if (isWinner) {
      ctx.fillStyle = colors.status.successBg;
      this.roundRect(ctx, x + 8, 8, w - 16, h - 16, components.card.radius - 4);
      ctx.fill();
    }

    // Label
    ctx.font = canvasFont('caption', 'body');
    ctx.fillStyle = colors.text.tertiary;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'top';
    ctx.fillText(label.toUpperCase(), x + w / 2, 24);

    // Value
    ctx.font = `${components.counter.weight} clamp(32px, 4vw, 48px) ${components.counter.fontFamily}`;
    ctx.fillStyle = isWinner ? colors.status.success : colors.text.primary;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(value, x + w / 2, h / 2 - 20);

    // Detail
    if (detail) {
      ctx.font = canvasFont('technical', 'mono');
      ctx.fillStyle = colors.text.tertiary;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'top';
      ctx.fillText(detail, x + w / 2, h / 2 + 30);
    }

    // Winner badge
    if (isWinner) {
      ctx.font = `${components.badge.weight} ${components.badge.fontSize} ${typography.fonts.accent.family}`;
      ctx.fillStyle = colors.status.success;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'bottom';
      ctx.fillText('✓ BETTER', x + w / 2, h - 20);
    }
  }

  private roundRect(ctx: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, r: number) {
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.lineTo(x + w - r, y);
    ctx.quadraticCurveTo(x + w, y, x + w, y + r);
    ctx.lineTo(x + w, y + h - r);
    ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
    ctx.lineTo(x + r, y + h);
    ctx.quadraticCurveTo(x, y + h, x, y + h - r);
    ctx.lineTo(x, y + r);
    ctx.quadraticCurveTo(x, y, x + r, y);
    ctx.closePath();
  }
}

export interface ProgressBarProps extends NodeProps {
  value: number;
  max?: number;
  label?: string;
  width?: number;
  animated?: boolean;
}

export class ProgressBar extends Node {
  @initial(0) @signal() declare readonly value: SimpleSignal<number, this>;
  @initial(100) @signal() declare readonly max: SimpleSignal<number, this>;
  @initial('') @signal() declare readonly label: SimpleSignal<string, this>;
  @initial(400) @signal() declare readonly width: SimpleSignal<number, this>;
  @initial(0) @signal() declare readonly animatedProgress: SimpleSignal<number, this>;

  public constructor(props: ProgressBarProps) {
    super(props);
  }

  public *animateTo(target: number, duration = animation.durations.slow / 1000) {
    yield* this.animatedProgress(target, duration, easeOutCubic);
    this.value(target);
  }

  public override draw(context: CanvasRenderingContext2D) {
    const w = this.width();
    const h = components.progressBar.height;
    const progress = this.animatedProgress() || this.value() / this.max();
    const label = this.label();

    context.save();
    context.translate(-w / 2, -h / 2);

    // Label
    if (label) {
      context.font = canvasFont('caption', 'body');
      context.fillStyle = colors.text.secondary;
      context.textAlign = 'left';
      context.textBaseline = 'bottom';
      context.fillText(label, 0, -8);
    }

    // Background
    context.fillStyle = components.progressBar.bgColor;
    this.roundRect(context, 0, 0, w, h, components.progressBar.radius);
    context.fill();

    // Fill
    const fillWidth = w * Math.min(1, Math.max(0, progress));
    context.fillStyle = components.progressBar.fillColor;
    this.roundRect(context, 0, 0, fillWidth, h, components.progressBar.radius);
    context.fill();

    // Percentage text
    context.font = canvasFont('technical', 'mono');
    context.fillStyle = colors.text.onDark;
    context.textAlign = 'right';
    context.textBaseline = 'middle';
    context.fillText(`${Math.round(progress * 100)}%`, w - 8, h / 2);

    context.restore();
  }

  private roundRect(ctx: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, r: number) {
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.lineTo(x + w - r, y);
    ctx.quadraticCurveTo(x + w, y, x + w, y + r);
    ctx.lineTo(x + w, y + h - r);
    ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
    ctx.lineTo(x + r, y + h);
    ctx.quadraticCurveTo(x, y + h, x, y + h - r);
    ctx.lineTo(x, y + r);
    ctx.quadraticCurveTo(x, y, x + r, y);
    ctx.closePath();
  }
}

export interface CodeBlockProps extends NodeProps {
  code: string;
  language?: string;
  width?: number;
  height?: number;
  highlightLines?: number[];
}

export class CodeBlock extends Node {
  @initial('') @signal() declare readonly code: SimpleSignal<string, this>;
  @initial('typescript') @signal() declare readonly language: SimpleSignal<string, this>;
  @initial(500) @signal() declare readonly width: SimpleSignal<number, this>;
  @initial(300) @signal() declare readonly height: SimpleSignal<number, this>;
  @initial([]) @signal() declare readonly highlightLines: SimpleSignal<number[], this>;
  @initial(0) @signal() declare readonly revealProgress: SimpleSignal<number, this>;

  public constructor(props: CodeBlockProps) {
    super(props);
  }

  public *reveal(duration = animation.durations.normal / 1000) {
    yield* this.revealProgress(1, duration, createEaseOutBack(1.3));
  }

  public override draw(context: CanvasRenderingContext2D) {
    const progress = this.revealProgress();
    if (progress <= 0) return;

    const w = this.width();
    const h = this.height();
    const code = this.code();
    const lines = code.split('\n');
    const highlightLines = new Set(this.highlightLines());

    const translateY = (1 - progress) * 36;
    const scale = 0.94 + 0.06 * progress;

    context.save();
    context.globalAlpha = Math.min(1, Math.max(0, progress * 1.5));
    context.translate(-w / 2, -h / 2 + translateY);
    context.scale(scale, scale);

    // Background
    context.fillStyle = '#1A1A2E';
    context.shadowColor = 'rgba(0, 0, 0, 0.25)';
    context.shadowBlur = 28 * progress;
    context.shadowOffsetY = 12 * progress;
    this.roundRect(context, 0, 0, w, h, 12);
    context.fill();
    context.shadowBlur = 0;
    context.shadowOffsetY = 0;

    // Line numbers area
    context.fillStyle = '#141428';
    this.roundRectCorner(context, 0, 0, 60, h, 12, true, false);
    context.fill();

    // Line numbers
    context.font = canvasFont('technical', 'mono');
    context.textAlign = 'right';
    context.textBaseline = 'top';
    context.fillStyle = '#6B6B8A';

    const lineHeight = 22;
    const startY = 16;

    lines.forEach((line, i) => {
      const y = startY + i * lineHeight;
      if (y > h - 20) return;

      // Line number
      context.fillStyle = highlightLines.has(i + 1) ? colors.text.accent : '#6B6B8A';
      context.fillText(String(i + 1).padStart(3, ' '), 50, y);

      // Code line
      context.fillStyle = highlightLines.has(i + 1) ? '#FFF5E6' : '#E8E8F0';
      context.textAlign = 'left';
      context.fillText(line, 70, y);
    });

    context.restore();
  }

  private roundRect(ctx: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, r: number) {
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.lineTo(x + w - r, y);
    ctx.quadraticCurveTo(x + w, y, x + w, y + r);
    ctx.lineTo(x + w, y + h - r);
    ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
    ctx.lineTo(x + r, y + h);
    ctx.quadraticCurveTo(x, y + h, x, y + h - r);
    ctx.lineTo(x, y + r);
    ctx.quadraticCurveTo(x, y, x + r, y);
    ctx.closePath();
  }

  private roundRectCorner(ctx: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, r: number, topLeft: boolean, topRight: boolean) {
    ctx.beginPath();
    ctx.moveTo(x + (topLeft ? r : 0), y);
    ctx.lineTo(x + w - (topRight ? r : 0), y);
    if (topRight) ctx.quadraticCurveTo(x + w, y, x + w, y + r);
    else ctx.lineTo(x + w, y);
    ctx.lineTo(x + w, y + h);
    ctx.lineTo(x, y + h);
    if (topLeft) ctx.quadraticCurveTo(x, y + h, x + r, y + h);
    else ctx.lineTo(x, y + h);
    ctx.lineTo(x, y + (topLeft ? r : 0));
    if (topLeft) ctx.quadraticCurveTo(x, y, x + r, y);
    ctx.closePath();
  }
}

export interface FloatingIconProps extends NodeProps {
  icon: string;
  size?: number;
  color?: string;
  animation?: 'float' | 'pulse' | 'rotate' | 'none';
}

export class FloatingIcon extends Node {
  @initial('') @signal() declare readonly icon: SimpleSignal<string, this>;
  @initial(24) @signal() declare readonly size: SimpleSignal<number, this>;
  @initial(colors.text.tertiary) @signal() declare readonly color: SimpleSignal<string, this>;
  @initial('float') @signal() declare readonly animation: SimpleSignal<'float' | 'pulse' | 'rotate' | 'none', this>;
  @initial(0) @signal() declare readonly phase: SimpleSignal<number, this>;

  public constructor(props: FloatingIconProps) {
    super(props);
  }

  public *animate(duration: number) {
    const anim = this.animation();
    if (anim === 'float') {
      for (let i = 0; i < duration * 30; i++) {
        yield* this.phase((i + 1) / (duration * 30), 1 / 30);
      }
    } else if (anim === 'pulse') {
      yield* this.phase(1, duration, easeInOutCubic);
    } else if (anim === 'rotate') {
      for (let i = 0; i < duration * 30; i++) {
        yield* this.phase((i + 1) / (duration * 30), 1 / 30);
      }
    }
  }

  public override draw(context: CanvasRenderingContext2D) {
    const phase = this.phase();
    const anim = this.animation();
    const size = this.size();

    context.save();
    context.translate(this.x(), this.y());

    if (anim === 'float') {
      context.translate(0, Math.sin(phase * Math.PI * 2) * 8);
    } else if (anim === 'pulse') {
      const scale = 1 + Math.sin(phase * Math.PI * 2) * 0.1;
      context.scale(scale, scale);
    } else if (anim === 'rotate') {
      context.rotate(phase * Math.PI * 2);
    }

    // Draw icon (simplified - in production use actual SVG)
    context.fillStyle = this.color();
    context.font = `${size}px system-ui`;
    context.textAlign = 'center';
    context.textBaseline = 'middle';
    context.fillText(this.icon(), 0, 0);

    context.restore();
  }
}
