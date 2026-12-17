import {
  Node,
  signal,
  initial,
} from '@motion-canvas/2d';
import {
  SimpleSignal,
  waitFor,
} from '@motion-canvas/core';
import brandKit from '@brand/brand-kit.json';

const colors = brandKit.colors;
const animation = brandKit.animation;
const avatarConfig = brandKit.avatar;

type Expression = keyof typeof avatarConfig.expressions;
type Gesture = keyof typeof avatarConfig.gestures;
type MouthShape = keyof typeof avatarConfig.mouthShapes;

export class PresenterAvatar extends Node {
  @initial('idle') @signal() declare readonly expression: SimpleSignal<Expression, this>;
  @initial('idle') @signal() declare readonly gesture: SimpleSignal<Gesture, this>;
  @initial(1) @signal() declare readonly avatarScale: SimpleSignal<number, this>;
  @initial(0) @signal() declare readonly mouthPhase: SimpleSignal<number, this>;

  public constructor() {
    super({});
    // Don't call size() in constructor - let the parent handle it
  }

  public override draw(context: CanvasRenderingContext2D) {
    context.save();
    context.scale(this.avatarScale(), this.avatarScale());

    const expr = this.expression();
    const gest = this.gesture();
    const mouthShape = this.getMouthShape();

    this.drawHead(context);
    this.drawHair(context);
    this.drawEyes(context, expr);
    this.drawEyebrows(context, expr);
    this.drawMouth(context, expr, mouthShape);
    this.drawTorso(context, gest);
    this.drawArms(context, gest);
    this.drawHands(context, gest);

    context.restore();
  }

  private drawHead(context: CanvasRenderingContext2D) {
    context.beginPath();
    context.ellipse(0, 0, 100, 100, 0, 0, Math.PI * 2);
    context.fillStyle = colors.avatar.skin;
    context.fill();
    context.strokeStyle = colors.avatar.skinShadow;
    context.lineWidth = 2;
    context.stroke();
  }

  private drawHair(context: CanvasRenderingContext2D) {
    context.beginPath();
    context.moveTo(-100, -90);
    context.bezierCurveTo(-80, -120, -40, -130, 0, -140);
    context.bezierCurveTo(40, -130, 80, -120, 100, -90);
    context.bezierCurveTo(60, -70, 0, -50, -60, -70);
    context.closePath();
    context.fillStyle = colors.avatar.hair;
    context.fill();
  }

  private drawEyes(context: CanvasRenderingContext2D, expr: Expression) {
    const eyeData = avatarConfig.expressions[expr];
    const eyeWidth = 28;
    const eyeHeight = eyeData.eyes === 'closed' ? 4 : eyeData.eyes === 'wide' ? 36 : 30;

    // Left eye
    this.drawEye(context, -40, -20, eyeWidth, eyeHeight, eyeData.eyes !== 'closed');
    // Right eye
    this.drawEye(context, 40, -20, eyeWidth, eyeHeight, eyeData.eyes !== 'closed');
  }

  private drawEye(context: CanvasRenderingContext2D, x: number, y: number, width: number, height: number, open: boolean) {
    context.beginPath();
    context.ellipse(x, y, width / 2, height / 2, 0, 0, Math.PI * 2);
    if (open) {
      context.fillStyle = colors.avatar.eyesWhite;
      context.fill();

      // Pupil
      context.beginPath();
      context.ellipse(x, y, width * 0.22, height * 0.22, 0, 0, Math.PI * 2);
      context.fillStyle = colors.avatar.eyes;
      context.fill();

      // Highlight
      context.beginPath();
      context.ellipse(x - 5, y - 8, width * 0.09, height * 0.09, 0, 0, Math.PI * 2);
      context.fillStyle = colors.avatar.eyesWhite;
      context.fill();
    } else {
      context.fillStyle = colors.avatar.skin;
      context.fill();
    }
    context.strokeStyle = colors.avatar.skinShadow;
    context.lineWidth = 1;
    context.stroke();
  }

  private drawEyebrows(context: CanvasRenderingContext2D, expr: Expression) {
    const eyeData = avatarConfig.expressions[expr];
    const browY = eyeData.brows === 'raised' ? -65 : eyeData.brows === 'furrowed' ? -45 : -55;
    const browAngle = eyeData.brows === 'furrowed' ? 0.15 : eyeData.brows === 'one_raised' ? -0.15 : 0;

    // Left brow
    context.beginPath();
    context.moveTo(-65, browY);
    context.quadraticCurveTo(-40, browY + browAngle * -15, -15, browY);
    context.strokeStyle = colors.avatar.hair;
    context.lineWidth = 4;
    context.lineCap = 'round';
    context.stroke();

    // Right brow
    context.beginPath();
    context.moveTo(15, browY);
    context.quadraticCurveTo(40, browY + browAngle * 15, 65, browY);
    context.strokeStyle = colors.avatar.hair;
    context.lineWidth = 4;
    context.lineCap = 'round';
    context.stroke();
  }

  private drawMouth(context: CanvasRenderingContext2D, expr: Expression, mouthShape: MouthShape) {
    const shape = avatarConfig.mouthShapes[mouthShape];
    const width = 40 * shape.width;
    const height = 20 * shape.height;
    const y = 45;

    context.beginPath();
    context.moveTo(-width / 2, y);
    context.quadraticCurveTo(0, y + height, width / 2, y);

    if (shape.teeth) {
      context.lineTo(width / 2, y + height);
      context.lineTo(-width / 2, y + height);
      context.closePath();
      context.fillStyle = colors.avatar.skinShadow;
      context.fill();

      // Teeth
      context.fillStyle = colors.avatar.eyesWhite;
      context.fillRect(-width * 0.4, y - height * 0.3, width * 0.8, height * 0.5);
    } else {
      context.strokeStyle = colors.avatar.hair;
      context.lineWidth = 3;
      context.lineCap = 'round';
      context.stroke();
    }
  }

  private drawTorso(context: CanvasRenderingContext2D, gest: Gesture) {
    const torsoY = 100;
    context.beginPath();
    context.moveTo(-80, torsoY);
    context.lineTo(-60, torsoY + 120);
    context.quadraticCurveTo(-40, torsoY + 140, 0, torsoY + 140);
    context.quadraticCurveTo(40, torsoY + 140, 60, torsoY + 120);
    context.lineTo(80, torsoY);
    context.closePath();
    context.fillStyle = colors.avatar.shirt;
    context.fill();

    // Accent stripe
    context.beginPath();
    context.moveTo(-40, torsoY + 20);
    context.quadraticCurveTo(0, torsoY + 40, 40, torsoY + 20);
    context.lineTo(40, torsoY + 120);
    context.quadraticCurveTo(0, torsoY + 140, -40, torsoY + 120);
    context.closePath();
    context.fillStyle = colors.avatar.shirtAccent;
    context.fill();
  }

  private drawArms(context: CanvasRenderingContext2D, gest: Gesture) {
    const gestureData = avatarConfig.gestures[gest];
    let leftArmPath: Path2D, rightArmPath: Path2D;

    if (gestureData.arms === 'forward') {
      leftArmPath = new Path2D('M -70 110 L -150 170');
      rightArmPath = new Path2D('M 70 110 L 150 170');
    } else if (gestureData.arms === 'extended') {
      leftArmPath = new Path2D('M -70 110 L -170 130');
      rightArmPath = new Path2D('M 70 110 L 170 130');
    } else if (gestureData.arms === 'wide') {
      leftArmPath = new Path2D('M -70 110 L -190 90');
      rightArmPath = new Path2D('M 70 110 L 190 90');
    } else if (gestureData.arms === 'chin') {
      leftArmPath = new Path2D('M -70 110 Q -100 130 -110 160');
      rightArmPath = new Path2D('M 70 110 Q 100 130 110 160');
    } else if (gestureData.arms === 'up') {
      leftArmPath = new Path2D('M -70 110 L -130 30');
      rightArmPath = new Path2D('M 70 110 L 130 30');
    } else {
      leftArmPath = new Path2D('M -70 110 L -120 180');
      rightArmPath = new Path2D('M 70 110 L 120 180');
    }

    context.strokeStyle = colors.avatar.skin;
    context.lineWidth = 16;
    context.lineCap = 'round';
    context.stroke(leftArmPath);
    context.stroke(rightArmPath);
  }

  private drawHands(context: CanvasRenderingContext2D, gest: Gesture) {
    const gestureData = avatarConfig.gestures[gest];

    if (gestureData.hands === 'open') {
      this.drawHand(context, -150, 170, 28);
      this.drawHand(context, 150, 170, 28);
    } else if (gestureData.hands === 'point_index') {
      this.drawHand(context, -170, 130, 24);
      context.beginPath();
      context.moveTo(150, 130);
      context.lineTo(175, 110);
      context.strokeStyle = colors.avatar.skin;
      context.lineWidth = 12;
      context.lineCap = 'round';
      context.stroke();
    } else if (gestureData.hands === 'emphasis') {
      this.drawHand(context, -170, 90, 28);
      this.drawHand(context, 170, 90, 28);
    } else if (gestureData.hands === 'count_fingers') {
      for (let i = 0; i < 4; i++) {
        context.fillStyle = colors.avatar.skin;
        context.fillRect(-150 + i * 18 - 36, 170 - 15, 12, 30);
      }
      this.drawHand(context, 150, 170, 28);
    } else if (gestureData.hands === 'wave') {
      this.drawHand(context, -170, 90, 28);
      this.drawHand(context, 170, 90, 28);
    } else if (gestureData.hands === 'fist_chin') {
      this.drawHand(context, -110, 160, 30);
      this.drawHand(context, 110, 160, 30);
    } else if (gestureData.hands === 'fists') {
      this.drawHand(context, -130, 30, 30);
      this.drawHand(context, 130, 30, 30);
    } else {
      this.drawHand(context, -120, 180, 28);
      this.drawHand(context, 120, 180, 28);
    }
  }

  private drawHand(context: CanvasRenderingContext2D, x: number, y: number, size: number) {
    context.beginPath();
    context.ellipse(x, y, size / 2, size / 2, 0, 0, Math.PI * 2);
    context.fillStyle = colors.avatar.skin;
    context.fill();
  }

  private getMouthShape(): MouthShape {
    const expr = this.expression();
    if (expr === 'speak') {
      const phase = this.mouthPhase();
      const shapes: MouthShape[] = ['slight', 'open', 'wide', 'open', 'rounded', 'slight'];
      return shapes[Math.floor(phase * shapes.length) % shapes.length];
    }
    const exprMouth = avatarConfig.expressions[expr].mouth;
    return exprMouth === 'animated' ? 'neutral' : exprMouth as MouthShape;
  }

  public *setExpression(expr: Expression, duration = animation.durations.fast / 1000) {
    yield* this.expression(expr, duration);
  }

  public *setGesture(gest: Gesture, duration = animation.durations.normal / 1000) {
    yield* this.gesture(gest, duration);
  }

  public *speak(duration: number, wordCount = 10) {
    const phases = wordCount * 2;
    for (let i = 0; i < phases; i++) {
      yield* this.mouthPhase((i + 1) / phases, duration / phases);
    }
    yield* this.mouthPhase(0, animation.durations.fast / 1000);
  }

  public *blink() {
    yield* this.expression('blink', animation.durations.instant / 1000);
    yield* this.expression('idle', animation.durations.instant / 1000);
  }

  private blinkSeed = 42;
  private deterministicRandom(): number {
    let t = (this.blinkSeed += 0x6d2b79f5);
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  }

  public *autoBlink() {
    while (true) {
      const rand = this.deterministicRandom();
      const interval = avatarConfig.blink.interval.min / 1000 + rand * (avatarConfig.blink.interval.max - avatarConfig.blink.interval.min) / 1000;
      yield* waitFor(interval);
      yield* this.blink();
    }
  }

  }
