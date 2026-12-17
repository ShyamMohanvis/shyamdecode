#!/usr/bin/env node

import fs from 'node:fs/promises';
import { execFileSync } from 'node:child_process';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import brandKit from '../brand/brand-kit.json' with { type: 'json' };
import { chromium } from 'playwright';
import { createServer } from 'vite';

const projectRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');

function parseArgs(argv) {
  const options = {
    scene: undefined,
    output: path.join(projectRoot, 'output', 'AI Reels Studio.mp4'),
    audio: undefined,
    width: 1080,
    height: 1920,
    fps: 30,
    startFrame: 0,
    endFrame: undefined,
    quality: 'production',
  };
  const valueOptions = new Set([
    '--scene',
    '--output',
    '--audio',
    '--storyboard',
    '--width',
    '--height',
    '--fps',
    '--start-frame',
    '--end-frame',
    '--quality',
  ]);

  for (let index = 0; index < argv.length; index += 1) {
    const arg = argv[index];
    if (arg === '--help' || arg === '-h') {
      printHelp();
      process.exit(0);
    }
    if (!valueOptions.has(arg)) {
      throw new Error(`Unknown option: ${arg}`);
    }

    const value = argv[index + 1];
    if (!value || value.startsWith('--')) {
      throw new Error(`Missing value for ${arg}`);
    }
    index += 1;

    switch (arg) {
      case '--scene':
        options.scene = value;
        break;
      case '--output':
        options.output = path.resolve(value);
        break;
      case '--audio':
        options.audio = path.resolve(value);
        break;
      case '--storyboard':
        options.storyboard = path.resolve(value);
        break;
      case '--width':
        options.width = parsePositiveInteger(arg, value);
        break;
      case '--height':
        options.height = parsePositiveInteger(arg, value);
        break;
      case '--fps':
        options.fps = parsePositiveInteger(arg, value);
        break;
      case '--start-frame':
        options.startFrame = parseNonNegativeInteger(arg, value);
        break;
      case '--end-frame':
        options.endFrame = parseNonNegativeInteger(arg, value);
        break;
      case '--quality':
        if (!['draft', 'preview', 'production'].includes(value)) {
          throw new Error(`Invalid quality "${value}". Choose draft, preview, or production.`);
        }
        options.quality = value;
        break;
    }
  }

  if (options.endFrame !== undefined && options.endFrame < options.startFrame) {
    throw new Error('--end-frame must be at least --start-frame.');
  }
  if (options.scene && !['template', 'reel', 'googleOrchestratorDemo'].includes(options.scene)) {
    throw new Error(`Unknown scene "${options.scene}". Choose template, reel, or googleOrchestratorDemo.`);
  }
  if (options.storyboard && options.scene !== 'reel') {
    throw new Error('--storyboard requires --scene reel.');
  }
  const designSize = brandKit.layout.canvas;
  if (options.width * designSize.height !== options.height * designSize.width) {
    throw new Error(`Output must preserve the project aspect ratio ${designSize.width}:${designSize.height}.`);
  }
  if (path.extname(options.output).toLowerCase() !== '.mp4') {
    throw new Error('The Motion Canvas FFmpeg exporter currently supports MP4 output only.');
  }

  return options;
}

function parsePositiveInteger(option, value) {
  const parsed = Number(value);
  if (!Number.isInteger(parsed) || parsed <= 0) {
    throw new Error(`${option} must be a positive integer.`);
  }
  return parsed;
}

function parseNonNegativeInteger(option, value) {
  const parsed = Number(value);
  if (!Number.isInteger(parsed) || parsed < 0) {
    throw new Error(`${option} must be a non-negative integer.`);
  }
  return parsed;
}

function printHelp() {
  console.log(`Render a Motion Canvas scene through the editor's FFmpeg exporter.

Usage:
  npm run render -- [options]

Options:
  --scene <name>       Render template, reel, or googleOrchestratorDemo
  --storyboard <path>  Use a storyboard JSON file with --scene reel
  --output <path>      MP4 output path
  --audio <path>       Mux an audio track into the exported MP4
  --width <pixels>     Output width (default: 1080)
  --height <pixels>    Output height (default: 1920)
  --fps <number>       Frame rate (default: 30)
  --start-frame <n>    First frame to render (default: 0)
  --end-frame <n>      Last frame to render (inclusive)
  --quality <level>    draft, preview, or production (default: production)
`);
}

async function main() {
  const options = parseArgs(process.argv.slice(2));
  const qualityScale = { draft: 0.5, preview: 0.75, production: 1 }[options.quality];
  const designSize = brandKit.layout.canvas;
  const units = Math.max(1, Math.round(options.width * qualityScale / 18));
  const width = units * 18;
  const height = units * 32;
  const output = path.resolve(options.output);
  await fs.mkdir(path.dirname(output), { recursive: true });
  if (options.audio) {
    await fs.access(options.audio);
  }
  if (options.storyboard) {
    const storyboard = JSON.parse(await fs.readFile(options.storyboard, 'utf8'));
    if (!Array.isArray(storyboard.scenes) || !storyboard.scenes.length ||
        storyboard.scenes.some((scene, index, scenes) =>
          !scene || !Number.isFinite(scene.startTime) || !Number.isFinite(scene.endTime) ||
          scene.startTime < (scenes[index - 1]?.endTime ?? 0) ||
          scene.endTime <= scene.startTime || typeof scene.heading !== 'string')) {
      throw new Error('Storyboard requires at least one scene with a heading and ordered, non-overlapping times.');
    }
    process.env.VITE_RENDER_STORYBOARD = JSON.stringify(storyboard);
  }
  const temporary = await fs.mkdtemp(path.join(path.dirname(output), '.motion-render-'));
  const exportedOutput = path.join(temporary, 'render-raw.mp4');
  const muxedOutput = path.join(temporary, 'render.mp4');

  process.env.MOTION_CANVAS_OUTPUT_DIR = path.dirname(exportedOutput);
  process.env.VITE_RENDER_NAME = path.basename(exportedOutput, path.extname(exportedOutput));
  process.env.VITE_RENDER_SCENE = options.scene ?? '';

  let vite;
  let browser;
  const pageErrors = [];

  try {
    vite = await createServer({
      configFile: path.join(projectRoot, 'vite.config.ts'),
      root: projectRoot,
      plugins: [{
        name: 'render-settings',
        enforce: 'pre',
        transform(code, id) {
          if (!id.replaceAll('\\', '/').endsWith('/src/project.meta')) return;
          const meta = JSON.parse(code);
          const seconds = frame => Math.max(0, frame / options.fps - 0.000001);
          meta.shared.range = [
            seconds(options.startFrame),
            options.endFrame === undefined ? null : seconds(options.endFrame),
          ];
          meta.shared.size = {x: designSize.width, y: designSize.height};
          meta.rendering.fps = options.fps;
          meta.rendering.resolutionScale = 1;
          return JSON.stringify(meta);
        },
      }],
      server: {
        host: '127.0.0.1',
        port: 0,
        strictPort: false,
        open: false,
        watch: null,
      },
    });
    await vite.listen();

    const localUrl = vite.resolvedUrls?.local[0];
    if (!localUrl) {
      throw new Error('Vite started without a local URL.');
    }

    browser = await chromium.launch({
      headless: true,
      ...(process.env.CHROME_PATH
        ? { executablePath: process.env.CHROME_PATH }
        : { channel: 'chrome' }),
    });
    const page = await browser.newPage();
    page.on('pageerror', error => pageErrors.push(error.message));

    console.log(`Opening Motion Canvas editor at ${localUrl}`);
    await page.goto(localUrl, { waitUntil: 'domcontentloaded', timeout: 60_000 });
    await page.locator('#rendering-tab').waitFor({ state: 'visible', timeout: 60_000 });

    const exporterSelect = page.locator('select').filter({
      has: page.locator('option', { hasText: 'Video (FFmpeg)' }),
    });
    await exporterSelect.waitFor({ state: 'visible', timeout: 30_000 });
    await exporterSelect.selectOption({ label: 'Video (FFmpeg)' });

    const renderButton = page.locator('#render');
    await renderButton.waitFor({ state: 'visible', timeout: 30_000 });
    console.log(`Rendering${options.scene ? ` scene "${options.scene}"` : ''} at ${width}x${height}, ${options.fps} FPS...`);
    await renderButton.click();

    await page.waitForFunction(
      () => /abort|cancel/i.test(document.querySelector('#render')?.textContent ?? ''),
      undefined,
      { timeout: 60_000 },
    );
    await page.waitForFunction(
      () => /render/i.test(document.querySelector('#render')?.textContent ?? '') &&
        !/abort|cancel/i.test(document.querySelector('#render')?.textContent ?? ''),
      undefined,
      { timeout: 30 * 60_000 },
    );

    const result = await fs.stat(exportedOutput).catch(() => undefined);
    if (!result || result.size === 0) {
      throw new Error(`Render completed, but no MP4 was created at ${exportedOutput}.`);
    }

    const ffmpegArgs = ['-hide_banner', '-loglevel', 'error', '-i', exportedOutput];
    if (options.audio) {
      ffmpegArgs.push('-ss', String(options.startFrame / options.fps), '-i', options.audio);
    }
    ffmpegArgs.push(
      '-map', '0:v:0',
      ...(options.audio ? ['-map', '1:a:0'] : []),
    );
    if (width !== designSize.width || height !== designSize.height) {
      ffmpegArgs.push('-vf', `scale=${width}:${height}:flags=lanczos`);
    }
    ffmpegArgs.push(
      '-c:v', 'libx264',
      '-crf', ({ draft: '28', preview: '23', production: '20' })[options.quality],
      '-preset', ({ draft: 'ultrafast', preview: 'fast', production: 'medium' })[options.quality],
      '-pix_fmt', 'yuv420p',
      ...(options.endFrame !== undefined ? [
        '-t', String((options.endFrame - options.startFrame + 1) / options.fps),
      ] : []),
      ...(options.audio ? [
        '-c:a', 'aac',
        '-b:a', '128k',
        '-ar', '48000',
        '-ac', '2',
        '-af', 'apad',
        '-shortest',
      ] : []),
      '-movflags', '+faststart',
      '-y', muxedOutput,
    );
    execFileSync('ffmpeg', ffmpegArgs, { stdio: 'pipe' });
    await fs.rename(muxedOutput, output);
    const finalResult = await fs.stat(output);

    console.log(`Render complete: ${output} (${(finalResult.size / 1024 / 1024).toFixed(2)} MB)`);
  } catch (error) {
    const pageError = pageErrors.length ? `\nEditor error: ${pageErrors.join('\n')}` : '';
    throw new Error(`${error instanceof Error ? error.message : String(error)}${pageError}`, { cause: error });
  } finally {
    await browser?.close();
    await vite?.close();
    await Promise.all([muxedOutput, exportedOutput].map(file => fs.rm(file, {force: true})));
    await fs.rmdir(temporary);
  }
}

main().catch(error => {
  console.error(`Render failed: ${error.message}`);
  process.exitCode = 1;
});
