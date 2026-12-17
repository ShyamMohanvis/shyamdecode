import { Gradient, makeScene2D, Rect } from '@motion-canvas/2d';
import { cancel, createRef, spawn, Vector2, waitFor } from '@motion-canvas/core';
import brandKit from '@brand/brand-kit.json';
import { PresenterAvatar } from '@avatar/PresenterAvatar';

const colors = brandKit.colors;
const layoutConfig = brandKit.layout;

function createBackground() {
  const { width, height } = layoutConfig.canvas;
  return new Rect({
    width,
    height,
    fill: new Gradient({
      from: [0, 0],
      to: [width, height],
      stops: [
        { offset: 0, color: colors.background.primary },
        { offset: 0.5, color: colors.background.secondary },
        { offset: 1, color: colors.background.tertiary },
      ],
    }),
  });
}

function createSafeAreaGuides() {
  const safe = layoutConfig.safeArea;
  return new Rect({
    x: (safe.left - safe.right) / 2,
    y: (safe.top - safe.bottom) / 2,
    width: layoutConfig.canvas.width - safe.left - safe.right,
    height: layoutConfig.canvas.height - safe.top - safe.bottom,
    stroke: colors.ui.focusRing,
    lineWidth: 1,
    lineDash: [10, 10],
    fill: null,
  });
}

export default makeScene2D(function* (view) {
  const avatar = createRef<PresenterAvatar>();
  const avatarNode = new PresenterAvatar();
  avatarNode.position(new Vector2(
    layoutConfig.canvas.width * 0.1,
    layoutConfig.canvas.height * 0.22,
  ));
  avatarNode.avatarScale(0.38);
  avatar(avatarNode);

  view.add(createBackground());
  view.add(avatarNode);
  view.add(createSafeAreaGuides());

  yield* avatar().setExpression('idle');
  yield* avatar().setGesture('idle');

  const blinkTask = spawn(function* () {
    yield* waitFor(2);
    yield* avatar().blink();
  });
  const breathTask = spawn(function* () {
    yield* avatar().avatarScale(0.38 * 1.008, 2);
    yield* avatar().avatarScale(0.38, 2);
  });

  yield* waitFor(5);
  cancel(blinkTask);
  cancel(breathTask);
});
