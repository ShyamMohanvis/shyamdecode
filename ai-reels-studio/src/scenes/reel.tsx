import { Gradient, makeScene2D, Rect, Txt } from '@motion-canvas/2d';
import { cancel, createRef, all, waitFor, spawn, useScene, useTime, Vector2 } from '@motion-canvas/core';
import brandKit from '@brand/brand-kit.json';
import { PresenterAvatar } from '@avatar/PresenterAvatar';
import { KineticText, NumberCounter } from '@components/KineticText';
import { InfoCard, ComparisonCard, ProgressBar, CodeBlock } from '@components/UIComponents';
import {canvasFontFamily, canvasFontSize} from '@components/canvasTypography';

const colors = brandKit.colors;
const typography = brandKit.typography;
const animation = brandKit.animation;
const layoutConfig = brandKit.layout;
const avatarConfig = brandKit.avatar;
const safeAreaWidth = layoutConfig.canvas.width - layoutConfig.safeArea.left - layoutConfig.safeArea.right;

interface SceneData {
  id: string;
  startTime: number;
  endTime: number;
  narration: string;
  heading: string;
  subtext?: string;
  visualType: 'avatar' | 'card' | 'comparison' | 'counter' | 'progress' | 'code' | 'demo';
  visualData?: any;
  avatarExpression?: keyof typeof avatarConfig.expressions;
  avatarGesture?: keyof typeof avatarConfig.gestures;
  transition?: string;
}

interface ReelStoryboard {
  title: string;
  topic: string;
  duration: number;
  scenes: SceneData[];
  narrationAudio: string;
  musicTrack?: string;
}

const DEFAULT_STORYBOARD: ReelStoryboard = {
  title: 'AI Tool Discovery - Template',
  topic: 'Sample AI Tool',
  duration: 35,
  narrationAudio: '',
  musicTrack: '',
  scenes: [
    {
      id: 'hook',
      startTime: 0,
      endTime: 3,
      narration: 'Bhai, ye AI tool tumhara kaam aadhe time mein kar sakta hai.',
      heading: 'AI Tool\nJo Time Bachata Hai',
      visualType: 'avatar',
      avatarExpression: 'surprised',
      avatarGesture: 'welcome',
      transition: 'slide',
    },
    {
      id: 'problem',
      startTime: 3,
      endTime: 8,
      narration: 'Abhi tak developers ghantein laga dete the boilerplate code likhne mein.',
      heading: 'Problem: Hours\nWasted on Boilerplate',
      subtext: 'Repetitive setup, config files, basic structure',
      visualType: 'card',
      visualData: {
        title: 'Before AI',
        badge: '2-4 Hours',
        content: 'Manual project setup, config files, boilerplate code, dependency hell',
      },
      avatarExpression: 'thinking',
      avatarGesture: 'think',
      transition: 'fade',
    },
    {
      id: 'reveal',
      startTime: 8,
      endTime: 15,
      narration: 'Lekin ab ye tool 5 minute mein pura project ready kar deta hai.',
      heading: '5 Minutes ->\nProduction Ready',
      subtext: 'AI generates complete project structure',
      visualType: 'comparison',
      visualData: {
        leftLabel: 'Manual Setup',
        rightLabel: 'With AI Tool',
        leftValue: '2-4 hrs',
        rightValue: '5 min',
        leftDetail: 'Repetitive & error-prone',
        rightDetail: 'Consistent & optimized',
        winner: 'right',
      },
      avatarExpression: 'explaining',
      avatarGesture: 'explain',
      transition: 'zoom',
    },
    {
      id: 'demo',
      startTime: 15,
      endTime: 27,
      narration: 'Dekho kaise ye automatically components, API routes, aur tests generate karta hai.',
      heading: 'Live Demo:\nAuto-Generation',
      visualType: 'code',
      visualData: {
        code: '// AI generates this in seconds\nconst project = await ai.generate({\n  type: \'fullstack\',\n  framework: \'Next.js\',\n  database: \'PostgreSQL\',\n  auth: \'NextAuth\',\n  testing: \'Vitest\',\n});\n\nproject.install().run();',
        language: 'typescript',
        highlightLines: [3, 4, 5, 6, 7, 8],
      },
      avatarExpression: 'pointing',
      avatarGesture: 'point',
      transition: 'slide',
    },
    {
      id: 'stats',
      startTime: 27,
      endTime: 32,
      narration: '10,000+ developers already use this. 95% time reduction verified.',
      heading: '10,000+ Developers\nTrust This Tool',
      visualType: 'counter',
      visualData: {
        value: 10000,
        suffix: '+',
        label: 'Active Developers',
      },
      avatarExpression: 'confident',
      avatarGesture: 'emphasize',
      transition: 'fade',
    },
    {
      id: 'cta',
      startTime: 32,
      endTime: 35,
      narration: 'Link in bio se try karo, free tier me unlimited projects milenge.',
      heading: 'Try Free Today\nLink in Bio',
      visualType: 'card',
      visualData: {
        title: 'Get Started Free',
        badge: 'Unlimited Projects',
        content: 'No credit card - Cancel anytime - Full features',
      },
      avatarExpression: 'excited',
      avatarGesture: 'celebrate',
      transition: 'end',
    },
  ],
};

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

function createHeading(text: string, highlightWords?: string[]) {
  return new KineticText({
    text,
    highlightWords,
  });
}

function createSubtext(text: string) {
  return new Txt({
    text,
    fontSize: canvasFontSize('body'),
    fontFamily: canvasFontFamily('body'),
    fill: colors.text.secondary,
    lineHeight: typography.scale.body.lineHeight,
    textAlign: 'center',
    width: safeAreaWidth * 0.85,
  });
}

function createSubtitle(text: string) {
  return new Txt({
    text,
    fontSize: canvasFontSize('subtitle'),
    fontFamily: canvasFontFamily('body'),
    fill: colors.text.primary,
    fontWeight: typography.scale.subtitle.weight,
    lineHeight: typography.scale.subtitle.lineHeight,
    textAlign: 'center',
    width: safeAreaWidth * 0.85,
  });
}

export default makeScene2D(function* (view) {
  const storyboard = useScene().variables.get('storyboard', DEFAULT_STORYBOARD)();
  const avatar = createRef<PresenterAvatar>();
  const background = createBackground();

  const avatarNode = new PresenterAvatar();
  avatarNode.position(new Vector2(
    layoutConfig.canvas.width * 0.1,
    layoutConfig.canvas.height * 0.22
  ));
  avatarNode.avatarScale(avatarConfig.scale.default);
  avatar(avatarNode);

  view.add(background);
  view.add(avatarNode);

  // Start background tasks
  const blinkTask = spawn(function* () {
    for (let i = 0; i < 6; i++) {
      yield* waitFor(5);
      yield* avatar().blink();
    }
  });
  const breathTask = spawn(function* () {
    for (let i = 0; i < 8; i++) {
      yield* avatar().avatarScale(avatarConfig.scale.default * 1.008, 2);
      yield* avatar().avatarScale(avatarConfig.scale.default, 2);
    }
  });

  let currentHeading: any = null;
  let currentSubtext: any = null;
  let currentVisual: any = null;
  let currentSubtitle: any = null;

  const startedAt = useTime();
  const transitionDurations: Record<string, number> = {slide: 0.3, fade: 0.2, zoom: 0.3};
  for (let i = 0; i < storyboard.scenes.length; i++) {
    const scene = storyboard.scenes[i];
    const elapsed = useTime() - startedAt;
    if (elapsed < scene.startTime) yield* waitFor(scene.startTime - elapsed);

    // Set avatar expression and gesture
    if (scene.avatarExpression) {
      yield* avatar().setExpression(scene.avatarExpression);
    }
    if (scene.avatarGesture) {
      yield* avatar().setGesture(scene.avatarGesture);
    }

    // Create heading
    if (scene.heading) {
      if (currentHeading) {
        yield* currentHeading.animateOut();
        currentHeading.remove();
      }
      currentHeading = createHeading(scene.heading, ['AI', 'Free', '5', '10,000', '95%', 'Unlimited', 'Free']);
      view.add(currentHeading);
      currentHeading.position(new Vector2(
        0,
        layoutConfig.canvas.height * -0.28
      ));
      yield* currentHeading.animateIn();
    }

    // Create subtext
    currentSubtext?.remove();
    currentSubtext = null;
    if (scene.subtext) {
      currentSubtext = createSubtext(scene.subtext);
      view.add(currentSubtext);
      currentSubtext.position(new Vector2(
        0,
        layoutConfig.canvas.height * -0.18
      ));
      yield* all(
        currentSubtext.opacity(1, animation.durations.fast / 1000),
        currentSubtext.position.y(layoutConfig.canvas.height * -0.2, animation.durations.fast / 1000)
      );
    }

    // Create visual based on type
    if (currentVisual) {
      if (typeof currentVisual.hide === 'function') {
        yield* currentVisual.hide(animation.durations.exit / 1000);
      }
      currentVisual.remove();
      currentVisual = null;
    }

    switch (scene.visualType) {
      case 'card': {
        currentVisual = new InfoCard({
          title: scene.visualData?.title,
          subtitle: scene.visualData?.subtitle,
          content: scene.visualData?.content,
          badge: scene.visualData?.badge,
          width: safeAreaWidth * 0.8,
          height: 280,
        });
        view.add(currentVisual);
        currentVisual.position(new Vector2(
          0,
          layoutConfig.canvas.height * 0.03
        ));
        yield* currentVisual.reveal();
        break;
      }
      case 'comparison': {
        currentVisual = new ComparisonCard({
          leftLabel: scene.visualData?.leftLabel,
          rightLabel: scene.visualData?.rightLabel,
          leftValue: scene.visualData?.leftValue,
          rightValue: scene.visualData?.rightValue,
          leftDetail: scene.visualData?.leftDetail,
          rightDetail: scene.visualData?.rightDetail,
          winner: scene.visualData?.winner,
          width: safeAreaWidth * 0.85,
          height: 300,
        });
        view.add(currentVisual);
        currentVisual.position(new Vector2(
          0,
          layoutConfig.canvas.height * 0.03
        ));
        yield* currentVisual.reveal();
        break;
      }
      case 'counter': {
        currentVisual = new NumberCounter({
          value: 0,
          prefix: '',
          suffix: scene.visualData?.suffix || '',
          decimals: 0,
        });
        view.add(currentVisual);
        currentVisual.position(new Vector2(
          0,
          0
        ));
        yield* currentVisual.countTo(scene.visualData?.value ?? 0, 1.5);
        break;
      }
      case 'progress': {
        currentVisual = new ProgressBar({
          value: 0,
          max: 100,
          label: scene.visualData?.label,
          width: safeAreaWidth * 0.7,
        });
        view.add(currentVisual);
        currentVisual.position(new Vector2(
          0,
          layoutConfig.canvas.height * 0.03
        ));
        yield* currentVisual.animateTo(scene.visualData?.value ?? 0, 1.5);
        break;
      }
      case 'code': {
        currentVisual = new CodeBlock({
          code: scene.visualData?.code,
          language: scene.visualData?.language,
          width: safeAreaWidth * 0.85,
          height: 380,
          highlightLines: scene.visualData?.highlightLines,
        });
        view.add(currentVisual);
        currentVisual.position(new Vector2(
          0,
          layoutConfig.canvas.height * 0.03
        ));
        yield* currentVisual.reveal();
        break;
      }
      case 'demo': {
        currentVisual = new InfoCard({
          title: 'Live Demo Playing...',
          content: scene.visualData?.description || 'Screen recording demonstration',
          width: safeAreaWidth * 0.8,
          height: 250,
        });
        view.add(currentVisual);
        currentVisual.position(new Vector2(
          0,
          layoutConfig.canvas.height * 0.03
        ));
        yield* currentVisual.reveal();
        break;
      }
    }

    // Create subtitle
    if (i === storyboard.scenes.length - 1) {
      if (currentSubtitle) currentSubtitle.remove();
      currentSubtitle = createSubtitle(scene.heading?.split('\n')[0] || 'Follow for more AI tips!');
      view.add(currentSubtitle);
      currentSubtitle.position(new Vector2(
        0,
        layoutConfig.canvas.height * 0.32
      ));
      yield* all(
        currentSubtitle.opacity(1, animation.durations.fast / 1000),
        currentSubtitle.position.y(layoutConfig.canvas.height * 0.31, animation.durations.fast / 1000)
      );
    }

    // Wait for scene duration (minus animation time)
    const transitionTime = i === storyboard.scenes.length - 1 ? 0 :
      transitionDurations[scene.transition ?? ''] ?? 0;
    const waitTime = Math.max(0, scene.endTime - (useTime() - startedAt) - transitionTime);
    yield* waitFor(waitTime);

    // Handle transition
    if (scene.transition && i < storyboard.scenes.length - 1) {
      switch (scene.transition) {
        case 'slide':
          yield* all(...[currentHeading, currentSubtext, currentVisual]
            .filter(Boolean).map(node => node.position.x(-layoutConfig.canvas.width / 2, 0.3)));
          break;
        case 'fade':
          yield* all(...[currentHeading, currentSubtext, currentVisual]
            .filter(Boolean).map(node => node.opacity(0, 0.2)));
          break;
        case 'zoom':
          if (currentVisual) yield* all(currentVisual.scale(1.2, 0.3), currentVisual.opacity(0, 0.3));
          break;
      }
    }
  }

  // Cleanup
  cancel(blinkTask);
  cancel(breathTask);
});
