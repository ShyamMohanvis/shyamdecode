import { Circle, Gradient, makeScene2D, Node, Rect, Txt } from '@motion-canvas/2d';
import { all, cancel, createRef, easeOutCubic, spawn, Vector2, waitFor } from '@motion-canvas/core';
import brandKit from '@brand/brand-kit.json';
import { PresenterAvatar } from '@avatar/PresenterAvatar';

const { width, height } = brandKit.layout.canvas;
const colors = brandKit.colors;
const fontHeading = 'Arial';
const fontBody = 'Arial';

const beats = [
  {
    duration: 3.984,
    title: 'AI CAN SWITCH MODELS',
    caption: 'AI coding mein har task ke liye same model use karna zaroori nahi!',
    kicker: 'A SMARTER WAY TO CODE',
    rows: [
      { text: 'ONE TASK. THE RIGHT MODEL.', color: colors.text.accent },
      { text: 'Choose by what the work needs', color: colors.text.secondary },
    ],
  },
  {
    duration: 4.488,
    title: 'MEET THE ORCHESTRATOR',
    caption: 'Google ne Antigravity mein ek naya Orchestrator introduce kiya hai.',
    kicker: 'GOOGLE ANTIGRAVITY',
    rows: [
      { text: 'ONE SESSION', color: colors.text.accent },
      { text: 'Two models. Dynamically coordinated.', color: colors.text.secondary },
    ],
  },
  {
    duration: 6.984,
    title: 'ONE SESSION. TWO MODELS.',
    caption: 'Ye ek hi session mein Gemini 4 Carbon aur fast Gemini 4 Hydrogen ke beech dynamically switch kar sakta hai.',
    kicker: 'DYNAMIC MODEL ROUTING',
    rows: [
      { text: 'GEMINI 4 CARBON', color: colors.text.accent },
      { text: '↕  ORCHESTRATOR  ↕', color: colors.text.tertiary },
      { text: 'GEMINI 4 HYDROGEN', color: colors.status.info },
    ],
  },
  {
    duration: 5.184,
    title: 'PLAN DEEP. EXECUTE FAST.',
    caption: 'Matlab, complex planning ek model kare, aur fast coding, tests aur execution doosra.',
    kicker: 'THE WORK SPLIT',
    rows: [
      { text: 'CARBON  ·  COMPLEX PLANNING', color: colors.text.accent },
      { text: 'HYDROGEN  ·  CODE, TESTS, EXECUTION', color: colors.status.info },
    ],
  },
  {
    duration: 10.104,
    title: 'BENCHMARK RESULTS',
    caption: 'Google ke Terminal-Bench 4.0 results mein, is setup ne near-Carbon task success ke saath average 24% kam quota aur 19% faster completion report ki.',
    kicker: 'GOOGLE · TERMINAL-BENCH 4.0',
    rows: [
      { text: '24% LESS QUOTA', color: colors.status.success },
      { text: '19% FASTER COMPLETION', color: colors.status.info },
      { text: 'Near-Carbon task success', color: colors.text.secondary },
    ],
  },
  {
    duration: 4.920,
    title: 'BENCHMARKS, NOT PROMISES',
    caption: 'Lekin dhyaan rahe, ye Google ke benchmark results hain, universal guarantee nahi.',
    kicker: 'IMPORTANT CONTEXT',
    rows: [
      { text: 'RESULTS MAY VARY', color: colors.status.warning },
      { text: 'Benchmarks are not universal guarantees', color: colors.text.secondary },
    ],
  },
  {
    duration: 4.776,
    title: 'SMARTER COORDINATION',
    caption: 'AI ka future sirf smarter models nahi, smarter coordination bhi hai!',
    kicker: 'THE NEXT CHAPTER OF AI',
    rows: [
      { text: 'SMARTER COORDINATION', color: colors.text.accent },
      { text: '@AIREELSSTUDIO  ·  AI MADE PRACTICAL', color: colors.text.secondary },
    ],
  },
];

function createBackdrop() {
  return new Rect({
    zIndex: -100,
    width,
    height,
    fill: new Gradient({
      from: [-width / 2, -height / 2],
      to: [width / 2, height / 2],
      stops: [
        { offset: 0, color: colors.background.primary },
        { offset: 0.52, color: colors.background.secondary },
        { offset: 1, color: colors.background.tertiary },
      ],
    }),
  });
}

function createPanel(beat: (typeof beats)[number]) {
  const panel = new Node({});
  panel.add(new Rect({
    zIndex: -1,
    width: 770,
    height: 390,
    radius: 34,
    fill: colors.ui.cardBg,
    stroke: colors.ui.cardBorder,
    lineWidth: 2,
    shadowColor: colors.ui.cardShadow,
    shadowBlur: 24,
    shadowOffsetY: 10,
  }));

  const rowPositions = beat.rows.length === 3 ? [-75, 15, 105] : [-45, 70];
  for (const [index, row] of beat.rows.entries()) {
    const text = new Txt({
      text: row.text,
      fontFamily: index === 0 && beat.rows.length > 2 ? fontHeading : fontBody,
      fontSize: index === 0 && beat.rows.length > 2 ? 40 : 31,
      fontWeight: 700,
      fill: row.color,
      textAlign: 'center',
      textWrap: true,
      width: 680,
      lineHeight: '115%',
      zIndex: index + 1,
    });
    text.position(new Vector2(0, rowPositions[index]));
    panel.add(text);
  }

  return panel;
}

function createAvatar() {
  const avatar = new PresenterAvatar();
  avatar.position(new Vector2(-380, 410));
  avatar.avatarScale(0.52);
  avatar.zIndex(2);
  return avatar;
}

export default makeScene2D(function* (view) {
  const heading = createRef<Txt>();
  const kicker = createRef<Txt>();
  const caption = createRef<Txt>();
  const avatar = createAvatar();

  view.add(createBackdrop());
  view.add(new Circle({
    x: 365,
    y: -650,
    size: 130,
    fill: colors.status.infoBg,
    opacity: 0.8,
    zIndex: -1,
  }));
  view.add(new Txt({
    text: 'AI REELS STUDIO  /  TECH EXPLAINED',
    x: 0,
    y: -835,
    fontFamily: fontBody,
    fontSize: 22,
    fontWeight: 700,
    letterSpacing: 3,
    fill: colors.text.tertiary,
    zIndex: 1,
  }));
  view.add(new Txt({
    text: 'GOOGLE  ×  ANTIGRAVITY',
    x: 0,
    y: -775,
    fontFamily: fontBody,
    fontSize: 22,
    fontWeight: 700,
    fill: colors.text.accent,
    zIndex: 1,
  }));

  const title = new Txt({
    text: '',
    x: 0,
    y: -565,
    width: 980,
    fontFamily: 'Arial',
    fontSize: 66,
    fontWeight: 700,
    lineHeight: 1.05,
    textAlign: 'center',
    fill: colors.text.primary,
    opacity: 0,
    zIndex: 3,
  });
  heading(title);
  view.add(title);

  const eyebrow = new Txt({
    text: '',
    x: 0,
    y: -290,
    fontFamily: 'Arial',
    fontSize: 22,
    fontWeight: 700,
    letterSpacing: 2,
    fill: colors.text.accent,
    opacity: 0,
    zIndex: 3,
  });
  kicker(eyebrow);
  view.add(eyebrow);

  view.add(avatar);
  const blinkTask = spawn(function* () {
    for (let i = 0; i < 10; i++) {
      yield* waitFor(4);
      yield* avatar.blink();
    }
  });
  const breathTask = spawn(function* () {
    for (let i = 0; i < 14; i++) {
      yield* avatar.avatarScale(0.526, 1.5);
      yield* avatar.avatarScale(0.52, 1.5);
    }
  });

  const subtitlePlate = new Rect({
    x: 0,
    y: 765,
    width: 1030,
    height: 210,
    radius: 28,
    fill: colors.text.primary,
    opacity: 0.94,
    zIndex: 10,
  });
  view.add(subtitlePlate);
  const subtitle = new Txt({
    text: '',
    x: 0,
    y: 765,
    width: 930,
    fontFamily: 'Arial',
    fontSize: 30,
    fontWeight: 600,
    lineHeight: '120%',
    textAlign: 'center',
    textWrap: true,
    fill: colors.text.onDark,
    opacity: 0,
    zIndex: 11,
  });
  caption(subtitle);
  view.add(subtitle);

  let panel: Node | undefined;
  for (const [index, beat] of beats.entries()) {
    const introDuration = index === 0 ? 0.35 : 0.3;
    const outroDuration = 0.16;

    if (panel) {
      yield* all(
        panel.opacity(0, outroDuration, easeOutCubic),
        heading().opacity(0, outroDuration, easeOutCubic),
        kicker().opacity(0, outroDuration, easeOutCubic),
        caption().opacity(0, outroDuration, easeOutCubic),
      );
      panel.remove();
    }

    heading().text(beat.title);
    kicker().text(beat.kicker);
    caption().text(beat.caption);
    const nextPanel = createPanel(beat);
    nextPanel.position(new Vector2(70, 80));
    nextPanel.scale(0.92);
    nextPanel.opacity(0);
    nextPanel.zIndex(5);
    panel = nextPanel;
    view.add(panel);

    avatar.expression(
      index === 2 ? 'pointing' :
      index === 4 ? 'confident' :
      index === 5 ? 'thinking' :
      index === 6 ? 'excited' : 'explaining',
    );
    avatar.gesture(
      index === 2 ? 'point' :
      index === 4 ? 'emphasize' :
      index === 5 ? 'think' :
      index === 6 ? 'welcome' : 'explain',
    );

    yield* all(
      panel.opacity(1, introDuration, easeOutCubic),
      panel.scale(1, introDuration, easeOutCubic),
      heading().opacity(1, introDuration, easeOutCubic),
      kicker().opacity(1, introDuration, easeOutCubic),
      caption().opacity(1, introDuration, easeOutCubic),
    );

    yield* waitFor(Math.max(0, beat.duration - introDuration - outroDuration));
  }

  yield* waitFor(0.16);
  cancel(blinkTask);
  cancel(breathTask);
});
