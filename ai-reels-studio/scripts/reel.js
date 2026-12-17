#!/usr/bin/env node

import { execFileSync } from 'child_process';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const projectRoot = path.join(__dirname, '..');

function parseArgs() {
  const args = {};
  const argv = process.argv.slice(2);

  for (let i = 0; i < argv.length; i++) {
    const arg = argv[i];
    if (arg === '--topic' && argv[i + 1]?.trim() && !argv[i + 1].startsWith('--')) {
      args.topic = argv[++i];
    } else if (arg === '--slug' && argv[i + 1]?.trim() && !argv[i + 1].startsWith('--')) {
      args.slug = argv[++i];
    } else if (arg === '--render') {
      args.render = true;
    } else if (arg === '--validate') {
      args.validate = true;
    } else if (arg === '--help' || arg === '-h') {
      args.help = true;
    } else {
      throw new Error(`Unknown option or missing value: ${arg}`);
    }
  }

  return args;
}

function printHelp() {
  console.log(`
🎬 AI Reels Studio - Reel Production CLI

Usage:
  npm run reel -- --topic "AI Topic"        Create an editable script/storyboard draft
  npm run reel -- --slug "video-name"       Render existing storyboard
  npm run reel -- --slug "video-name" --render --validate  Full production

Options:
  --topic <string>    Create an editable script/storyboard draft
  --slug <string>     Video slug (folder name in output)
  --render            Render the video after creating storyboard
  --validate          Run quality control after rendering
  --help, -h          Show this help

Examples:
  npm run reel -- --topic "Best free AI coding agents 2026"
  npm run reel -- --slug "ai-coding-agents" --render
  npm run reel -- --slug "ai-coding-agents" --render --validate
`);
}

function researchTemplate(topic) {
  return {
    topic,
    date: new Date().toISOString().split('T')[0],
    status: 'unresearched',
    claims: [],
    sources: [],
    limitations: [],
    verifiedNumbers: {},
    unverifiedClaims: [],
  };
}

function generateScript(topic) {
  const hook = `Aaj ${topic} ko ek simple example se samajhte hain.`;
  const problem = 'Pehle dekho problem kya hai aur yeh kahan kaam aa sakta hai.';
  const solution = 'Ab dekho workflow kaise badalta hai.';
  const demo = 'Yahan ek real example ka input aur result dikhao.';
  const evidence = 'Example ke result aur limitations verify karo.';
  const cta = 'Aise aur AI explainers ke liye follow karo.';

  const script = {
    topic,
    language: 'Hinglish',
    estimatedDuration: 35,
    status: 'draft',
    segments: [
      { id: 'hook', time: '0-3s', text: hook, visual: 'avatar surprised' },
      { id: 'problem', time: '3-8s', text: problem, visual: 'card before' },
      { id: 'solution', time: '8-15s', text: solution, visual: 'card' },
      { id: 'demo', time: '15-27s', text: demo, visual: 'card' },
      { id: 'evidence', time: '27-32s', text: evidence, visual: 'card' },
      { id: 'cta', time: '32-35s', text: cta, visual: 'card cta' },
    ],
  };

  script.wordCount = script.segments.reduce((total, segment) => total + segment.text.split(/\s+/).length, 0);
  return script;
}

async function generateStoryboard(script) {
  console.log(`\n📋 Generating storyboard...`);

  const scenes = script.segments.map((seg, i) => {
    const timeMatch = seg.time.match(/(\d+)-(\d+)s/);
    if (!timeMatch) {
      throw new Error(`Invalid segment time range: ${seg.time}`);
    }
    const [start, end] = timeMatch.slice(1).map(Number);
    return {
      id: seg.id,
      startTime: start,
      endTime: end,
      narration: seg.text,
      heading: seg.id === 'hook' ? script.topic : seg.text.replace(/[.!?]$/, ''),
      visualType: seg.visual.includes('avatar') ? 'avatar' :
                  seg.visual.includes('card') ? 'card' :
                  seg.visual.includes('comparison') ? 'comparison' :
                  seg.visual.includes('code') ? 'code' :
                  seg.visual.includes('counter') ? 'counter' : 'card',
      visualData: seg.visual.includes('card') ? {title: seg.id, content: seg.text} : undefined,
      avatarExpression: seg.visual.includes('surprised') ? 'surprised' :
                        seg.visual.includes('thinking') ? 'thinking' :
                        seg.visual.includes('explaining') ? 'explaining' :
                        seg.visual.includes('pointing') ? 'pointing' :
                        seg.visual.includes('confident') ? 'confident' :
                        seg.visual.includes('excited') ? 'excited' : 'idle',
      avatarGesture: seg.visual.includes('welcome') ? 'welcome' :
                     seg.visual.includes('think') ? 'think' :
                     seg.visual.includes('explain') ? 'explain' :
                     seg.visual.includes('point') ? 'point' :
                     seg.visual.includes('emphasize') ? 'emphasize' :
                     seg.visual.includes('celebrate') ? 'celebrate' : 'idle',
      transition: i < script.segments.length - 1 ? 'fade' : 'end',
    };
  });

  return {
    title: script.topic,
    topic: script.topic,
    duration: script.estimatedDuration,
    scenes,
    narrationAudio: '',
    musicTrack: 'ambient-tech',
  };
}

async function saveOutputs(slug, research, script, storyboard) {
  const outputDir = path.join(projectRoot, 'output', 'drafts', slug);
  fs.mkdirSync(path.dirname(outputDir), {recursive: true});
  if (fs.existsSync(outputDir)) {
    throw new Error(`Draft already exists at ${outputDir}. Use --slug without --topic to render it.`);
  }
  fs.mkdirSync(outputDir);

  fs.writeFileSync(
    path.join(outputDir, 'research.json'),
    JSON.stringify(research, null, 2)
  );
  fs.writeFileSync(
    path.join(outputDir, 'script.json'),
    JSON.stringify(script, null, 2)
  );
  fs.writeFileSync(
    path.join(outputDir, 'storyboard.json'),
    JSON.stringify(storyboard, null, 2)
  );

  console.log(`\n💾 Saved outputs to: output/drafts/${slug}/`);
  console.log('   - research.json');
  console.log('   - script.json');
  console.log('   - storyboard.json');
}

async function renderVideo(slug) {
  console.log(`\n🎬 Rendering video for: ${slug}`);

  const storyboardPath = path.join(projectRoot, 'output', 'drafts', slug, 'storyboard.json');
  if (!fs.existsSync(storyboardPath)) {
    throw new Error(`Storyboard not found: ${storyboardPath}`);
  }

  const storyboard = JSON.parse(fs.readFileSync(storyboardPath, 'utf8'));
  const outputDir = path.join(projectRoot, 'output', 'renders', slug);
  const outputPath = path.join(outputDir, `${slug}.mp4`);
  const audioArgs = storyboard.narrationAudio
    ? ['--audio', path.resolve(path.dirname(storyboardPath), storyboard.narrationAudio)]
    : [];
  execFileSync(process.execPath, [
    path.join(projectRoot, 'scripts', 'render.js'),
    '--scene', 'reel', '--storyboard', storyboardPath,
    '--output', outputPath, ...audioArgs,
  ], {stdio: 'inherit', cwd: projectRoot});
  return outputPath;
}

function validateVideo(slug, videoPath) {
  const storyboardPath = path.join(projectRoot, 'output', 'drafts', slug, 'storyboard.json');
  const storyboard = JSON.parse(fs.readFileSync(storyboardPath, 'utf8'));
  const outputDir = path.dirname(videoPath);
  const {streams, format} = JSON.parse(execFileSync('ffprobe', [
    '-v', 'error', '-show_streams', '-show_format', '-of', 'json', videoPath,
  ], {encoding: 'utf8'}));
  const video = streams.find(stream => stream.codec_type === 'video');
  const audio = streams.find(stream => stream.codec_type === 'audio');
  const expectedDuration = storyboard.scenes.at(-1).endTime;
  const checks = {
    dimensions: video?.width === 1080 && video.height === 1920,
    videoEncoding: video?.codec_name === 'h264' && video.pix_fmt === 'yuv420p',
    frameRate: video?.avg_frame_rate === '30/1',
    duration: Math.abs(Number(format.duration) - expectedDuration) <= 2 / 30,
    audioEncoding: storyboard.narrationAudio
      ? audio?.codec_name === 'aac' && audio.sample_rate === '48000' && audio.channels === 2
      : null,
  };
  try {
    execFileSync('ffmpeg', ['-v', 'error', '-xerror', '-i', videoPath,
      '-map', '0:v:0', '-map', '0:a:0?', '-f', 'null', '-'], {stdio: 'pipe'});
    checks.fullDecode = true;
  } catch {
    checks.fullDecode = false;
  }

  const contactSheet = path.join(outputDir, `${slug}_contact_sheet.png`);
  let preview = 'Contact sheet unavailable.';
  try {
    execFileSync('ffmpeg', [
      '-i', videoPath, '-vf', `fps=${12 / Number(format.duration)},scale=180:320,tile=4x3`,
      '-frames:v', '1', '-update', '1', '-y', contactSheet,
    ], {stdio: 'pipe'});
    preview = `Contact sheet ${contactSheet}`;
  } catch {
    // Keep the technical report available even when preview generation fails.
  }

  const results = Object.entries(checks).map(([name, passed]) =>
    `- ${name} — ${passed === null ? 'No narration requested' : passed ? 'PASS' : 'FAIL'}`);
  const reportPath = path.join(outputDir, 'quality_report.md');
  fs.writeFileSync(reportPath, [
    `# Quality report for ${slug}`, '', ...results, '', preview,
    '', 'Visual review, claim verification, and audio audition require manual review.', '',
  ].join('\n'));
  console.log(`Quality report ${reportPath}`);
  if (Object.values(checks).includes(false)) {
    throw new Error('Video failed technical validation. See the quality report.');
  }
}

async function main() {
  const args = parseArgs();

  if (args.help) {
    printHelp();
    return;
  }

  console.log('🎬 AI Reels Studio - Reel Production\n');

  const slug = args.slug ?? args.topic?.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/(^-|-$)/g, '');
  if (!slug || !/^[a-z0-9][a-z0-9_-]*$/i.test(slug) ||
      /^(con|prn|aux|nul|com[0-9]|lpt[0-9])$/i.test(slug)) {
    throw new Error('Provide a slug with letters, numbers, hyphens, or underscores.');
  }
  if (args.topic && args.validate && !args.render) {
    throw new Error('--validate requires --render when generating a topic draft.');
  }

  if (args.topic) {
    // Phase 1: Research & Script
    const research = researchTemplate(args.topic);
    const script = generateScript(args.topic);
    const storyboard = await generateStoryboard(script);

    await saveOutputs(slug, research, script, storyboard);

    if (args.render) {
      const videoPath = await renderVideo(slug);
      if (args.validate) {
        await validateVideo(slug, videoPath);
      }
    }
  } else {
    // Phase 2: Render existing storyboard
    const videoPath = await renderVideo(slug);
    if (args.validate) {
      await validateVideo(slug, videoPath);
    }
  }

  console.log('\n✨ Done!');
}

main().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
