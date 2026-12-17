# Motion Canvas Short-Form Reel Recipes (9:16 Vertical)

This reference contains production-ready, high-retention animation patterns built specifically for vertical video (1080×1920) reels, shorts, and tech explainers in Motion Canvas.

---

## 1. Vertical Reel Canvas Setup (Safe Zones & Layout)

```tsx
import {makeScene2D, Rect, Node, Txt} from '@motion-canvas/2d';
import {all, createRef, easeOutCubic} from '@motion-canvas/core';

export default makeScene2D(function* (view) {
  // Mobile 9:16 Root Container
  const root = createRef<Rect>();
  
  view.add(
    <Rect
      ref={root}
      width={1080}
      height={1920}
      fill={'#0a0b10'} // Dark brand canvas
      clip
    >
      {/* Safe Area Container: Top 180px, Bottom 360px clearance */}
      <Rect
        y={-90} // Shift slightly upward to account for bottom dock
        width={920}
        height={1380}
        direction={'column'}
        alignItems={'center'}
        justifyContent={'space-between'}
      >
        {/* Children go here */}
      </Rect>
    </Rect>
  );
});
```

---

## 2. Kinetic Headline with Staggered Word Reveal & Highlight Box

Reveals words in rapid sequence with an expanding accent backdrop pill on the power keyword.

```tsx
import {makeScene2D, Node, Rect, Txt} from '@motion-canvas/2d';
import {all, sequence, createRef, createRefArray, easeOutBack, easeOutCubic, map} from '@motion-canvas/core';

export default makeScene2D(function* (view) {
  const words = ['Stop', 'Writing', 'Slow', 'SQL'];
  const textRefs = createRefArray<Txt>();
  const highlightBox = createRef<Rect>();

  view.add(
    <Node y={-400}>
      {/* Background highlight pill for the 4th word ("SQL") */}
      <Rect
        ref={highlightBox}
        fill={'#f59e0b'} // Amber accent
        radius={12}
        opacity={0}
        scale={0.8}
        zIndex={0}
      />
      {/* Word Layout */}
      <Node direction={'row'} gap={24} alignItems={'center'} zIndex={1}>
        {words.map((word, index) => (
          <Txt
            key={index}
            ref={textRefs}
            text={word}
            fontSize={68}
            fontFamily={'JetBrains Mono, monospace'}
            fontWeight={800}
            fill={index === 3 ? '#0f172a' : '#f8fafc'}
            opacity={0}
            y={30}
          />
        ))}
      </Node>
    </Node>
  );

  // Animate words in with 50ms stagger
  yield* sequence(
    0.05,
    ...textRefs.map((txt, i) =>
      all(
        txt.opacity(1, 0.25, easeOutCubic),
        txt.y(0, 0.25, easeOutBack)
      )
    )
  );

  // Pop highlight box behind target word
  const targetWord = textRefs[3];
  highlightBox().position(targetWord.position);
  highlightBox().size(() => [targetWord.size.x() + 32, targetWord.size.y() + 16]);

  yield* all(
    highlightBox().opacity(1, 0.2, easeOutCubic),
    highlightBox().scale(1, 0.25, easeOutBack)
  );
});
```

---

## 3. High-Impact Tech Metric Ticker (Number Counter)

Animates a count-up with dynamic formatting, comma separators, and a positive status color shift.

```tsx
import {makeScene2D, Txt, Rect, Node} from '@motion-canvas/2d';
import {createRef, createSignal, easeOutExpo, map} from '@motion-canvas/core';

export default makeScene2D(function* (view) {
  const counterVal = createSignal(0);
  const card = createRef<Rect>();

  view.add(
    <Rect
      ref={card}
      width={600}
      height={260}
      fill={'#1e293b'}
      radius={24}
      stroke={'#334155'}
      lineWidth={3}
      direction={'column'}
      alignItems={'center'}
      justifyContent={'center'}
      gap={12}
    >
      <Txt
        text={'SPEED INCREASE'}
        fontSize={24}
        fontWeight={700}
        fill={'#94a3b8'}
        letterSpacing={2}
      />
      <Txt
        text={() => `+${Math.round(counterVal()).toLocaleString()}%`}
        fontSize={84}
        fontWeight={900}
        fill={() => (counterVal() > 500 ? '#10b981' : '#38bdf8')} // Shifts blue to green
      />
    </Rect>
  );

  // Count from 0% to 840% over 1.2s using exponential ease-out
  yield* counterVal(840, 1.2, easeOutExpo);
});
```

---

## 4. Floating Tech UI Card with Spring Reveal & Ambient Hover

Presents software results inside a sleek glassmorphic container with spring physics and an ambient breathing thread.

```tsx
import {makeScene2D, Rect, Txt, Node, Icon} from '@motion-canvas/2d';
import {all, createRef, easeOutBack, easeOutCubic, spawn, loop, cancel} from '@motion-canvas/core';

export default makeScene2D(function* (view) {
  const card = createRef<Rect>();

  view.add(
    <Rect
      ref={card}
      width={720}
      height={480}
      fill={'#111827'}
      radius={28}
      stroke={'#1e293b'}
      lineWidth={2}
      shadowColor={'rgba(0,0,0,0.45)'}
      shadowBlur={40}
      shadowOffset={[0, 20]}
      scale={0.85}
      opacity={0}
      y={60}
    >
      {/* Top Header Bar */}
      <Rect
        width={'100%'}
        height={64}
        fill={'#1f2937'}
        radius={[28, 28, 0, 0]}
        padding={[0, 24]}
        direction={'row'}
        alignItems={'center'}
        gap={12}
      >
        <Rect width={14} height={14} radius={7} fill={'#ef4444'} />
        <Rect width={14} height={14} radius={7} fill={'#f59e0b'} />
        <Rect width={14} height={14} radius={7} fill={'#10b981'} />
        <Txt text="query_optimizer.py" fontSize={20} fill={'#64748b'} marginLeft={12} />
      </Rect>
    </Rect>
  );

  // 1. Entrance with snappy spring/back curve
  yield* all(
    card().opacity(1, 0.35, easeOutCubic),
    card().scale(1.0, 0.45, easeOutBack),
    card().y(0, 0.45, easeOutCubic)
  );

  // 2. Start subtle ambient hover loop (spawns non-blocking thread)
  const hoverThread = spawn(function* () {
    yield* loop(Infinity, function* () {
      yield* card().y(-8, 1.8, easeOutCubic);
      yield* card().y(0, 1.8, easeOutCubic);
    });
  });

  // Hold for readability (2 seconds)
  yield* card().wait(2.0);

  // Cancel ambient thread before transitioning
  cancel(hoverThread);
});
```

---

## 5. Dynamic Path/Chart Draw Animation

Animates a continuous retention or performance chart using `Line` or `Spline` with growth interpolation.

```tsx
import {makeScene2D, Spline, Circle, Node, Txt} from '@motion-canvas/2d';
import {all, createRef, easeInOutCubic, easeOutExpo} from '@motion-canvas/core';

export default makeScene2D(function* (view) {
  const points: [number, number][] = [
    [-350, 100],
    [-200, 40],
    [-50, 70],
    [100, -80],
    [250, -140],
    [350, -220],
  ];

  const curve = createRef<Spline>();
  const headPoint = createRef<Circle>();

  view.add(
    <Node>
      {/* Background Axis Line */}
      <Spline
        ref={curve}
        points={points}
        stroke={'#38bdf8'}
        lineWidth={6}
        smoothness={0.4}
        start={0}
        end={0} // Animate end 0 -> 1
      />
      {/* Pulsing focal point at line terminus */}
      <Circle
        ref={headPoint}
        size={24}
        fill={'#38bdf8'}
        stroke={'#ffffff'}
        lineWidth={4}
        opacity={0}
      />
    </Node>
  );

  // Draw curve from left to right over 0.9s
  yield* all(
    curve().end(1, 0.9, easeOutExpo),
    headPoint().opacity(1, 0.2)
  );

  // Position indicator at final point and pulse
  headPoint().position(points[points.length - 1]);
  yield* all(
    headPoint().scale(1.4, 0.2, easeInOutCubic),
    headPoint().scale(1.0, 0.2, easeInOutCubic)
  );
});
```
